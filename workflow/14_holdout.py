#!/usr/bin/env python3
"""Valida el panel en genomas que no participaron en el diseño.

El problema que resuelve. Las cifras de cobertura del informe se miden sobre
los mismos 329 ensamblados con los que se diseñó el panel. Eso no es un error
—la conservación se mide donde se mide—, pero deja una pregunta abierta: si
las ventanas se eligieron por estar conservadas en ese conjunto, ¿seguirán
estándolo en aislados que el diseño no vio? Medir el acierto sobre los mismos
datos con los que se ajustó algo sobreestima siempre.

Qué hace. El módulo 01 se queda con los ensamblados de nivel «Complete Genome»
y «Chromosome», que es lo correcto para extraer genes completos: en un
ensamblado fragmentado un gen de 8 kb puede estar partido entre contigs y dar
un CDS truncado que contaminaría el alineamiento. Pero esos miles de
ensamblados descartados sirven perfectamente para lo contrario: comprobar si
una ventana de 28 nt está presente. Para eso no hace falta que el gen esté
completo, solo que el trozo caiga dentro de un contig.

Así que aquí se toma una muestra de los ensamblados que el diseño NO usó y se
busca en ellos, sin alinear nada, cada spacer del panel y cada huella de
partidor. El resultado es una estimación honesta: cuántos aislados nuevos
llevan cada blanco.

Lo que esta comprobación no puede decir. Un spacer ausente en un ensamblado
fragmentado puede faltar de verdad o caer en un hueco del ensamblado, así que
la cifra es un suelo, no una medida exacta. Por eso se informa también cuántos
de esos aislados llevan el gen completo: si un spacer aparece en casi todos los
que tienen el gen, la ausencia en el resto es del ensamblado, no del diseño.
"""
import argparse
import csv
import json
import random
from typing import Dict, List
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

from common import die, load_config, log, read_fasta, revcomp, stage_dir

API = "https://api.ncbi.nlm.nih.gov/datasets/v2alpha"


def catalogo(taxon, excluidos, n, semilla):
    """Accesiones de nivel scaffold o contig que el diseño no usó."""
    url = (f"{API}/genome/taxon/{urllib.parse.quote(taxon)}/dataset_report"
           f"?filters.assembly_level=scaffold&filters.assembly_level=contig"
           f"&page_size=1000")
    accs, token = [], None
    while True:
        u = url + (f"&page_token={token}" if token else "")
        try:
            with urllib.request.urlopen(u, timeout=120) as fh:
                d = json.load(fh)
        except Exception as e:
            die(f"no se pudo consultar el catálogo de NCBI: {e}")
        for r in d.get("reports", []):
            a = r.get("accession")
            if a and a not in excluidos:
                accs.append(a)
        token = d.get("next_page_token")
        if not token or len(accs) >= 4000:
            break
    log(f"ensamblados fragmentados disponibles y no usados: {len(accs)}")
    random.Random(semilla).shuffle(accs)
    return accs[:n]


def descarga(accs, destino):
    """Baja los ensamblados con la herramienta datasets, en un solo lote."""
    destino.mkdir(parents=True, exist_ok=True)
    z = destino / "holdout.zip"
    if not z.exists():
        cmd = ["datasets", "download", "genome", "accession", *accs,
               "--include", "genome", "--filename", str(z)]
        pr = subprocess.run(cmd, capture_output=True, text=True, timeout=5400)
        if pr.returncode != 0 or not z.exists():
            die(f"la descarga falló: {pr.stderr.strip()[:300]}")
    x = destino / "x"
    if not x.exists():
        subprocess.run(["unzip", "-qo", str(z), "-d", str(x)],
                       capture_output=True, timeout=1800)
    return sorted(x.rglob("*.fna"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config")
    ap.add_argument("-n", type=int, default=150,
                    help="cuántos ensamblados tomar (por defecto 150)")
    ap.add_argument("--semilla", type=int, default=0)
    args = ap.parse_args()
    cfg = load_config(args.config) if args.config else load_config()
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "14_holdout")

    f_ol = data / "07_oligos" / "oligos.tsv"
    f_sel = data / "09_report" / "sintesis.tsv"
    if not f_ol.exists() or not f_sel.exists():
        die("faltan las salidas de 07 y 09: ejecútalos antes")

    # el panel elegido
    panel = {}
    ol = list(csv.DictReader(open(f_ol), delimiter="\t"))
    for r in csv.DictReader(open(f_sel), delimiter="\t"):
        if r["tipo"] != "crRNA":
            continue
        cr = r["secuencia"].upper().replace("U", "T")
        d = next((x for x in ol if x["gene"] == r["gen"]
                  and x["spacer_dna"].upper() in cr), None)
        if d:
            panel[r["gen"]] = d
    # Sitios del segundo crRNA, si el panel lleva cóctel. Sin esto la medida
    # subestima el panel que de verdad se va a sintetizar: el cóctel existe
    # justo para alcanzar los aislados que el primer crRNA no toca, y el módulo
    # los contaba como fallos porque solo miraba las filas de tipo crRNA (D48).
    # Incluye tanto el segundo crRNA del cóctel como el del segundo canal: los
    # dos son parte del panel que se sintetiza, y lo que se quiere medir es lo
    # que el panel detecta en conjunto (D48, D50).
    coctel_sitios: Dict[str, List[str]] = {}
    for r in csv.DictReader(open(f_sel), delimiter="\t"):
        if r["tipo"] in ("crrna_coctel", "crRNA_canal2"):
            cr = r["secuencia"].upper().replace("U", "T")
            dr = cfg["oligos"]["direct_repeat"].replace("U", "T").upper()
            spacer = cr[len(dr):] if cr.startswith(dr) else cr[-28:]
            coctel_sitios.setdefault(r["gen"], []).append(revcomp(spacer))
    if coctel_sitios:
        log("cóctel en el panel: "
            + ", ".join(f"{g} (+{len(v)} crRNA)"
                        for g, v in sorted(coctel_sitios.items())))

    if not panel:
        die("no se pudo emparejar el panel con sus diseños")
    log(f"panel a validar: {', '.join(sorted(panel))}")

    # los que el diseño sí usó, para excluirlos
    usados = set()
    man = data / "01_download" / "manifest.tsv"
    if man.exists():
        for r in csv.DictReader(open(man), delimiter="\t"):
            a = r["accession"]
            usados.add(a)
            usados.add(a.replace("GCF_", "GCA_"))
            usados.add(a.replace("GCA_", "GCF_"))
    log(f"ensamblados usados en el diseño: {len(usados) // 3 or len(usados)}")

    accs = catalogo(cfg["organism"]["taxon_id"], usados, args.n, args.semilla)
    if not accs:
        die("el catálogo no devolvió ensamblados nuevos")
    log(f"muestra tomada: {len(accs)} ensamblados (semilla {args.semilla})")
    fnas = descarga(accs, out / "genomas")
    log(f"descargados: {len(fnas)} ficheros de secuencia\n")

    # Anclas por gen: tramos de 30 nt de la referencia, repartidos a lo largo
    # del CDS y lejos del sitio del crRNA. Sirven para decir si el gen está en
    # el ensamblado con independencia de que el sitio esté o no.
    anclas = {}
    for gene, d in panel.items():
        f = data / "03_cds" / f"{gene}.fasta"
        if not f.exists():
            anclas[gene] = []
            continue
        ss = {n.split("|")[0]: v for n, v in read_fasta(f).items()}
        ref = (ss.get(cfg["align"]["reference"]) or next(iter(ss.values()))).upper()
        sitio_ini = int(d["pos_ref_inicio"]) if d["pos_ref_inicio"] else 0
        cands = []
        for frac in (0.15, 0.35, 0.55, 0.75, 0.9):
            i = int(len(ref) * frac)
            if abs(i - sitio_ini) < 120 or i + 30 > len(ref):
                continue
            cands.append(ref[i:i + 30])
        anclas[gene] = cands
        log(f"  {gene}: {len(cands)} anclas fuera del sitio")

    filas = []
    for gene, d in sorted(panel.items()):
        spacer = d["spacer_dna"].upper()
        sitio = revcomp(spacer)
        fws = [x.replace(cfg["oligos"]["t7_promoter"].upper(), "")
               for x in d["primer_fw_T7"].upper().split() if x]
        rvs = [x for x in d["primer_rv"].upper().split() if x]
        n_sitio = n_amp = n_gen = n_coctel = 0
        for f in fnas:
            seqs = read_fasta(f)
            todo = "".join(seqs.values()).upper()
            rc = revcomp(todo)
            hay_sitio = sitio in todo or sitio in rc
            hay_coctel = hay_sitio or any(
                x in todo or x in rc for x in coctel_sitios.get(gene, []))
            # Si el gen está presente se decide con anclas tomadas de OTRAS
            # partes del gen, nunca del propio sitio: usar un tramo del spacer
            # haría la medida circular, porque un sitio ausente arrastraría al
            # ancla y el gen parecería faltar siempre que falta el sitio.
            # «Lleva el gen» pide dos evidencias, no una. Las huellas de
            # partidor no cuentan —un oligo de 32 nt puede aparecer fuera de su
            # gen— y una sola ancla tampoco basta: una de las cuatro de cdtA
            # aparece en 111 de los 150 ensamblados cuando el gen solo está en
            # 40, de modo que por sí sola metía en el denominador 71 genomas
            # sin el gen y hundía la cifra de 1,000 a 0,36. Con el sitio
            # presente el gen está; si no, hacen falta dos anclas (D38).
            n_anclas = sum(1 for a in anclas[gene] if a in todo or a in rc)
            hay_gen = hay_sitio or n_anclas >= 2
            hay_amp = hay_sitio and any(
                (fw in todo or fw in rc) and (rv in todo or rv in rc)
                for fw in fws for rv in rvs)
            n_sitio += hay_sitio
            n_amp += hay_amp
            n_gen += hay_gen
            n_coctel += hay_coctel
        filas.append({
            "gene": gene, "ensamblados": len(fnas),
            "con_el_sitio": n_sitio,
            "con_amplicon_completo": n_amp,
            "con_el_gen": n_gen,
            "frac_sitio": f"{n_sitio / len(fnas):.3f}" if fnas else "0",
            "frac_sitio_entre_los_que_tienen_el_gen":
                f"{min(1.0, n_sitio / n_gen):.3f}" if n_gen else "-",
            "con_el_sitio_o_el_coctel": n_coctel,
            "frac_con_coctel":
                f"{min(1.0, n_coctel / n_gen):.3f}" if n_gen else "-"})

    f_out = out / "holdout.tsv"
    with open(f_out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(filas)

    print()
    print(f"Validación en {len(fnas)} ensamblados que el diseño no usó\n")
    print(f"{'gen':<7} {'con el sitio':>14} {'amplicón':>10} "
          f"{'entre los que llevan el gen':>29}")
    for f in filas:
        print(f"{f['gene']:<7} {f['con_el_sitio']:>7}/{f['ensamblados']:<6} "
              f"{f['con_amplicon_completo']:>9} "
              f"{f['frac_sitio_entre_los_que_tienen_el_gen']:>29}")
    # La métrica con la que ADAPT reporta sus diseños es la fracción de genomas
    # detectados, con un objetivo del 85 % o más (Metsky 2022). Se contrasta
    # aquí para que la cifra sea comparable con la de la herramienta que diseñó
    # las guías, y no solo con el criterio interno de este pipeline (D43).
    objetivo = 0.85
    clave = "frac_sitio_entre_los_que_tienen_el_gen"
    bajos = [f for f in filas if float(f[clave]) < objetivo]
    print(f"\nMétrica de ADAPT (fracción de genomas detectados, objetivo "
          f">= {objetivo:.0%}):")
    print(f"  {len(filas) - len(bajos)} de {len(filas)} genes la alcanzan en "
          f"este conjunto independiente.")
    for f in bajos:
        print(f"  por debajo: {f['gene']} con {f[clave]}")

    print(f"\nescrito en {f_out}")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    raise SystemExit(main())
