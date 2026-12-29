#!/usr/bin/env python3
"""Las sondas del panel contra los pseudogenes que RefSeq ya tiene anotados.

El módulo 39 tiene la intención correcta —si un sitio sobrevive en un gen roto,
el ensayo miente— y el método equivocado: busca en lo que el módulo 03 descartó,
es decir, en secuencias que la anotación llamó como el gen blanco. El pseudogén
que importaba no estaba ahí. En C. difficile 630 el sitio del crRNA de cóctel de
cdtB cae en `CD630_RS19900`, que RefSeq anota así:

    /pseudo
    /product = iota toxin protein Ib
    /note = frameshifted; internal stop; incomplete; missing N-terminus

Es el remanente del CdtLoc (D134), y lleva el producto «iota toxin protein Ib» en
vez de «cdtB», de modo que el módulo 03 no lo extrae y el 39 no lo ve. Pero el
fichero GenBank lo declara pseudogén con todas las letras, así que no hay que
deducirlo de longitudes ni cruzar coordenadas: basta leerlo. La idea es de Fausto
Cabezas-Mera (D135).

Lo que esto mide. Para cada sonda del panel, si cae dentro de un CDS marcado
`/pseudo` en los GBFF de una muestra del conjunto. Un positivo aquí es grave: el
sitio dará señal en una cepa que no puede producir la proteína.

    python3 workflow/42_annotated_pseudogenes.py [--muestra 24]
"""
from __future__ import annotations

import argparse
import csv
import random
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (busca, die, leer_tsv, load_config, log,  # noqa: E402
                    sondas_del_panel, stage_dir)


def bajar_gbff(accs: List[str], dest: Path) -> List[Path]:
    """Los GBFF de estas accesiones, en un zip que se descomprime y se borra."""
    dest.mkdir(parents=True, exist_ok=True)
    z = dest / "lote.zip"
    r = subprocess.run(
        ["datasets", "download", "genome", "accession", *accs,
         "--include", "gbff", "--filename", str(z)],
        capture_output=True, text=True)
    if r.returncode != 0 or not z.is_file():
        return []
    subprocess.run(["unzip", "-oq", str(z), "-d", str(dest)],
                   capture_output=True)
    z.unlink(missing_ok=True)
    return sorted(dest.rglob("genomic.gbff"))


def pseudos(gb: Path) -> tuple:
    """Los CDS marcados /pseudo, con su secuencia."""
    try:
        from Bio import SeqIO
    except ImportError:
        die("hace falta biopython para leer los GBFF")
    fuera, intactos, sin_seq = [], [], 0
    for rec in SeqIO.parse(str(gb), "genbank"):
        # Algunos GBFF de `datasets` traen la anotación sin la secuencia, y
        # entonces biopython levanta UndefinedSequenceError al leerla. Sin
        # secuencia no se puede buscar la sonda, así que ese registro se cuenta
        # y se salta en vez de tumbar el módulo.
        try:
            seq = str(rec.seq).upper()
        except Exception:
            sin_seq += 1
            continue
        for f in rec.features:
            if f.type != "CDS":
                continue
            q = f.qualifiers
            if "pseudo" not in q:
                # Los íntegros se guardan enteros: hacen falta para saber si un
                # pseudogén es el propio gen roto en esa cepa o algo distinto.
                intactos.append(seq[int(f.location.start):int(f.location.end)])
                continue
            fuera.append({
                "contig": rec.id,
                "locus_tag": (q.get("locus_tag") or ["?"])[0],
                "product": (q.get("product") or ["?"])[0],
                "note": (q.get("note") or [""])[0],
                "ini": int(f.location.start) + 1,
                "fin": int(f.location.end),
                "seq": seq[int(f.location.start):int(f.location.end)],
            })
    if sin_seq:
        fuera.append({"contig": "", "locus_tag": "", "product": "",
                      "note": "", "ini": 0, "fin": 0, "seq": "",
                      "_sin_secuencia": sin_seq})
    return fuera, intactos


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--muestra", type=int, default=24,
                    help="cuántos ensamblados del conjunto mirar")
    ap.add_argument("--semilla", type=int, default=20261229,
                    help="semilla del muestreo, para poder repetirlo")
    args = ap.parse_args()

    cfg = load_config()
    data = stage_dir(cfg, "")
    out = stage_dir(cfg, "42_annotated_pseudogenes")

    log("Sondas del panel contra los pseudogenes anotados por RefSeq\n")

    panel = sondas_del_panel(data)
    if not panel:
        die("no hay panel: hace falta el módulo 09")
    sondas: Dict[str, dict] = {}
    for gen, s in sorted(panel.items()):
        if s.get("sitio"):
            sondas[f"{gen} sitio"] = {"gen": gen, "seq": s["sitio"]}
        for i, c in enumerate(s.get("sitios_coctel") or [], 1):
            sondas[f"{gen} cóctel {i}"] = {"gen": gen, "seq": c}
    log(f"sondas a comprobar: {len(sondas)}")

    filas = leer_tsv(data / "01_download" / "calidad.tsv")
    # Al azar y con semilla, como el módulo 41. Tomar los primeros del fichero
    # daba el 58,3 % de tcdC roto donde el módulo 02, que mide los 329, da el
    # 38,3 %: `calidad.tsv` no está en orden aleatorio y los primeros no son una
    # muestra (D151).
    todas = [r["accession"] for r in filas if r.get("accession")]
    random.seed(args.semilla)
    accs = random.sample(todas, min(args.muestra, len(todas)))
    if not accs:
        die("no hay accesiones: hace falta el módulo 01")
    log(f"ensamblados a mirar: {len(accs)}\n")

    tmp = out / "_tmp"
    if tmp.exists():
        shutil.rmtree(tmp)
    gbs = bajar_gbff(accs, tmp)
    log(f"GBFF descargados: {len(gbs)}")
    if not gbs:
        die("no se pudo descargar ningún GBFF")

    hallazgos, n_pseudo, n_asm, saltados = [], 0, 0, 0
    for gb in gbs:
        ps, intactos = pseudos(gb)
        saltados += sum(p.get("_sin_secuencia", 0) for p in ps)
        ps = [p for p in ps if p.get("seq")]
        n_pseudo += len(ps)
        n_asm += 1
        for p in ps:
            for k, s in sondas.items():
                if busca(p["seq"], s["seq"]):
                    # ¿Hay en este mismo ensamblado una copia íntegra del gen?
                    # Si no la hay, el pseudogén ES el gen de esta cepa, rota, y
                    # eso ningún ensayo de ADN lo distingue con 28 nt. Si la hay,
                    # el sitio está apareando en algo que no es su gen, que es el
                    # caso grave (D135).
                    # Comparar el nombre del gen con el /product no sirve: NCBI
                    # llama a cdtB "iota toxin protein Ib". Lo que decide es si
                    # la propia sonda está además en un CDS íntegro de este
                    # genoma: si lo está, el gen existe aquí y el pseudogén es
                    # otra cosa.
                    tiene_intacto = any(busca(x, s["seq"]) for x in intactos)
                    clase = ("el gen propio, roto en esta cepa"
                             if not tiene_intacto else
                             "OTRO locus, con el gen intacto aparte")
                    hallazgos.append({
                        "clase": clase,
                        "secuencia": s["seq"],
                        "sonda": k, "gen": s["gen"],
                        "ensamblado": gb.parent.name,
                        "locus_tag": p["locus_tag"],
                        "product": p["product"],
                        "note": p["note"][:160],
                        "ini": p["ini"], "fin": p["fin"],
                        "largo_pseudogen": p["fin"] - p["ini"] + 1,
                    })
    shutil.rmtree(tmp, ignore_errors=True)

    log(f"pseudogenes anotados en total: {n_pseudo} en {n_asm} ensamblados")
    if saltados:
        log(f"  ({saltados} registros venían sin secuencia y no se pudieron "
            "comprobar)")
    log("")

    # Lo que hace falta de aquí no es la lista de casos sino la tasa por canal:
    # en qué fracción de las cepas el gen aparece roto, porque eso es lo que un
    # resultado positivo de ese canal NO puede afirmar (D136).
    if hallazgos:
        por_gen = {}
        for h in hallazgos:
            por_gen.setdefault(h["gen"], set()).add(h["ensamblado"])
        log("  con qué frecuencia aparece roto el gen de cada canal:")
        for g in sorted(por_gen):
            k = len(por_gen[g])
            log(f"    {g:<6} {k:>3}/{n_asm} ensamblados  "
                f"{100.0 * k / n_asm:5.1f} %")
        log("")

    graves = [h for h in hallazgos if h["clase"].startswith("OTRO")]
    propios = [h for h in hallazgos if not h["clase"].startswith("OTRO")]

    if graves:
        log(f"  GRAVE: {len(graves)} coincidencia(s) en un pseudogén que no es")
        log("  el gen de la sonda, estando ese gen intacto en el mismo genoma")
        vistos = set()
        for h in graves:
            clave = (h["sonda"], h["product"])
            if clave in vistos:
                continue
            vistos.add(clave)
            log(f"    {h['sonda']} en {h['locus_tag']}  ({h['product']})")
            if h["note"]:
                log(f"      /note: {h['note'][:110]}")
        log("    Esa sonda dará señal donde su gen no está. No sintetizarla.")
        log("")

    if propios:
        vistos = set()
        log(f"  Aviso menor: {len(propios)} coincidencia(s) en el propio gen,")
        log("  roto en esa cepa concreta:")
        for h in propios:
            clave = (h["sonda"], h["product"])
            if clave in vistos:
                continue
            vistos.add(clave)
            log(f"    {h['sonda']} en {h['locus_tag']}  ({h['product']})")
        log("    Ningún ensayo de ADN distingue con 28 nt un gen intacto de uno")
        log("    con un codón de parada interno, así que esto no se arregla")
        log("    cambiando la sonda: es un límite del método, y el informe de")
        log("    laboratorio debe decir que informa del gen, no de la proteína.")
        log("")
        log("    Cruzar con el módulo 41 antes de dar por buena una sonda: este")
        log("    módulo mira un genoma cada vez y no puede ver que una sonda")
        log("    esté en más cepas que su gen. Así se escapó el cóctel de cdtB,")
        log("    que aquí sale como gen propio roto —correcto, en esa cepa el")
        log("    locus está degenerado— y en el 41 sale a +55 pp (D132, D134).")
        log("")

    if not hallazgos:
        log("  Ninguna sonda del panel cae dentro de un pseudogén anotado.")

    dest = out / "pseudogenes_anotados.tsv"
    campos = ["clase", "secuencia", "sonda", "gen", "ensamblado", "locus_tag",
              "product", "note", "ini", "fin", "largo_pseudogen"]
    with dest.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=campos, delimiter="\t")
        w.writeheader()
        w.writerows(hallazgos)
    log(f"\n  escrito {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
