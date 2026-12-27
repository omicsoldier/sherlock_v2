#!/usr/bin/env python3
"""El panel contra el microbioma intestinal entero, no contra 66 especies.

El módulo 08 criba las sondas contra una base de exclusión de 66 especies
elegidas a mano: los Clostridia cercanos, los géneros que la reclasificación
separó de Clostridioides, y los habitantes intestinales abundantes. Esa lista
está bien escogida y ya encuentra dos riesgos reales —tpiA rango 1 contra
Faecalimicrobium dakarense y Romboutsia hominis, gluD rango 6 contra
Peptacetobacter hiranonis—, lo que dice que el fondo intestinal sí interfiere.

Pero el ensayo corre sobre heces, y el fondo real son miles de especies. El UHGG
(Almeida et al. 2021, doi:10.1038/s41587-020-0603-3) reúne 204.938 genomas no
redundantes de 4.644 procariotas intestinales, y su dato decisivo para esto es
otro: **más del 70 % de esas especies no tiene representante cultivado**. No
están en RefSeq, no están en ninguna lista curada, y aun así están en la muestra.

Este módulo repite el cribado del módulo 08 contra ese catálogo, con el mismo
criterio de dos capas: solo hay riesgo cuando una misma especie da un amplicón
espurio Y un spacer que lo reconoce.

Los genomas no se descargan desde aquí: son unos 12 GB y la ruta del EBI cambia
entre versiones. Se le pasa el directorio que ya se tenga.

    python3 workflow/08b_uhgg_screen.py --genomas RUTA [--metadatos RUTA]

Cómo conseguirlos está en docs/UHGG.md.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Set

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (die, leer_tsv, load_config, log,  # noqa: E402
                    stage_dir)


def abrir(f: Path):
    return gzip.open(f, "rt") if f.suffix == ".gz" else open(f)


def taxonomia(metadatos: Path) -> Dict[str, str]:
    """Del metadato del UHGG: genoma -> especie.

    Si las columnas no son las esperadas, muere en vez de devolver un mapa
    vacío. Un mapa vacío no da error: hace que cada acierto se nombre con su
    identificador de genoma, y como el riesgo se agrupa por especie, pasaría a
    agruparse por genoma. El criterio cambiaría sin que nadie lo note, y el
    resultado parecería correcto. Entre versiones del UHGG estos nombres han
    cambiado, así que la comprobación no es teórica (D100)."""
    mapa: Dict[str, str] = {}
    with abrir(metadatos) as fh:
        lector = csv.DictReader(fh, delimiter="\t")
        campos = lector.fieldnames or []
        col_g = next((c for c in campos if c.lower() in
                      ("genome", "genome_accession", "genome_id")), None)
        col_l = next((c for c in campos if c.lower() in
                      ("lineage", "taxonomy", "gtdb_taxonomy")), None)
        if not col_g or not col_l:
            die(f"{metadatos.name} no trae las columnas esperadas. Hacen falta "
                f"una de genoma (Genome, Genome_accession, Genome_id) y una de "
                f"linaje (Lineage, Taxonomy, GTDB_taxonomy). Las que trae: "
                f"{', '.join(campos[:12])}. Sin ellas los riesgos se agruparían "
                "por genoma en vez de por especie, que no es el criterio del "
                "módulo 08.")
        for row in lector:
            g = (row.get(col_g) or "").strip()
            lin = (row.get(col_l) or "")
            if not g:
                continue
            sp = ""
            for parte in lin.split(";"):
                if parte.startswith("s__"):
                    sp = parte[3:].strip()
            mapa[g] = sp or lin or g
    if not mapa:
        die(f"{metadatos.name} no dio ninguna correspondencia genoma-especie "
            f"pese a tener las columnas {col_g} y {col_l}. Mirar si el fichero "
            "está vacío o truncado.")
    return mapa


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config")
    ap.add_argument("--genomas", type=Path, required=True,
                    help="directorio con los FNA de UHGG (.fna o .fna.gz)")
    ap.add_argument("--metadatos", type=Path,
                    help="genomes-all_metadata.tsv de UHGG, para nombrar las especies")
    args = ap.parse_args()

    cfg = load_config(Path(args.config) if args.config else None)
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "08b_uhgg_screen")
    sp_cfg = cfg["specificity"]
    max_mm_sp = int(sp_cfg["max_mismatches_spacer"])
    max_mm_pr = int(sp_cfg["max_mismatches_primer"])
    max_amp = int(sp_cfg["max_spurious_amplicon"])
    hilos = int(cfg.get("threads", 8))

    if not args.genomas.is_dir():
        die(f"{args.genomas} no es un directorio. Cómo obtener el UHGG: docs/UHGG.md")
    fnas = sorted([p for p in args.genomas.rglob("*")
                   if p.suffix in (".fna", ".fa", ".fasta")
                   or p.name.endswith((".fna.gz", ".fa.gz", ".fasta.gz"))])
    if not fnas:
        die(f"ningún .fna en {args.genomas}. Cómo obtener el UHGG: docs/UHGG.md")
    log(f"Genomas del UHGG: {len(fnas)}")

    mapa = taxonomia(args.metadatos) if args.metadatos and args.metadatos.is_file() else {}
    if mapa:
        log(f"Taxonomía leída: {len(mapa)} genomas")
    else:
        log("Sin metadatos: los aciertos saldrán con el identificador del genoma")

    # Las sondas, las mismas que el módulo 08 evaluó.
    f_ol = data / "07_oligos" / "oligos.tsv"
    if not f_ol.is_file():
        die(f"falta {f_ol}: ejecuta antes el módulo 07")
    # Los nombres de columna son los del módulo 07, comprobados contra el
    # fichero y no supuestos: con nombres inventados no se encontraría ningún
    # partidor, no habría amplicón espurio posible y el módulo diría "ok" para
    # todo. Un falso negativo así no se nota (D99).
    t7 = cfg["oligos"]["t7_promoter"].upper()
    sondas: List[dict] = []
    for r in leer_tsv(f_ol):
        gen = r.get("gene")
        # La clave lleva guia_n porque un mismo rango puede tener varias guías
        # con sus propios partidores. Agrupando solo por gen y rango se mezclan
        # partidores de guías distintas y se forman pares fw/rv que nunca están
        # juntos en un tubo (D99).
        rango = f"{r.get('rango','')}_{r.get('guia_n','1')}"
        sp = (r.get("spacer_dna") or "").strip().upper()
        if sp:
            sondas.append({"id": f"{gen}|{rango}|spacer|0", "gen": gen,
                           "rango": rango, "clase": "spacer", "seq": sp})
        # El fw lleva el promotor delante, que no está en ningún genoma: se
        # consulta sin él, igual que hace el módulo 08. Y puede traer más de un
        # partidor separados por espacios, uno por variante del sitio.
        for i, pr in enumerate((r.get("primer_fw_T7") or "").split(), 1):
            seq = pr[len(t7):] if pr.upper().startswith(t7) else pr
            if seq:
                sondas.append({"id": f"{gen}|{rango}|primer|fw{i}", "gen": gen,
                               "rango": rango, "clase": "primer",
                               "seq": seq.upper()})
        for i, pr in enumerate((r.get("primer_rv") or "").split(), 1):
            if pr:
                sondas.append({"id": f"{gen}|{rango}|primer|rv{i}", "gen": gen,
                               "rango": rango, "clase": "primer",
                               "seq": pr.upper()})
    if not sondas:
        die(f"ninguna sonda legible en {f_ol}; columnas: "
            f"{', '.join(leer_tsv(f_ol)[0]) if leer_tsv(f_ol) else '(vacío)'}")
    log(f"Sondas a cribar: {len(sondas)}\n")

    # Una sola base con todo: 4.644 genomas caben de sobra en un disco normal y
    # un BLAST contra una base es mucho más rápido que 4.644 BLAST.
    base = out / "uhgg"
    base.mkdir(parents=True, exist_ok=True)
    combinado = base / "uhgg.fna"
    if not combinado.is_file() or combinado.stat().st_size == 0:
        log("Concatenando los genomas (una vez)...")
        with combinado.open("w") as sal:
            for i, f in enumerate(fnas, 1):
                etiqueta = f.name.split(".")[0]
                with abrir(f) as fh:
                    for ln in fh:
                        if ln.startswith(">"):
                            sal.write(f">{etiqueta}|{ln[1:].strip()}\n")
                        else:
                            sal.write(ln)
                if i % 500 == 0:
                    log(f"  {i}/{len(fnas)}")
    if not (base / "uhgg.nin").is_file() and not (base / "uhgg.nal").is_file():
        log("Construyendo la base BLAST...")
        r = subprocess.run(["makeblastdb", "-in", str(combinado), "-dbtype", "nucl",
                            "-out", str(base / "uhgg")], capture_output=True, text=True)
        if r.returncode != 0:
            die(f"makeblastdb falló: {r.stderr.strip()[:300]}")

    consulta = out / "sondas.fasta"
    with consulta.open("w") as fh:
        for s in sondas:
            fh.write(f">{s['id']}\n{s['seq']}\n")

    log("BLAST contra el UHGG...")
    tsv = out / "hits.tsv"
    r = subprocess.run(
        ["blastn", "-task", "blastn-short", "-query", str(consulta),
         "-db", str(base / "uhgg"), "-outfmt",
         "6 qseqid sseqid pident length mismatch gapopen qstart qend sstart send evalue",
         "-evalue", str(sp_cfg["blast_evalue"]), "-num_threads", str(hilos),
         # Sin DUST ni enmascarado blando, igual que el módulo 08. Con un genoma
         # al 28,9 % de GC casi toda sonda es de baja complejidad, y dejar el
         # filtro puesto hace que BLAST enmascare parte de la consulta y
         # devuelva un recuento de desajustes distinto del que el módulo 08
         # obtiene sobre los mismos datos (D99).
         "-dust", "no", "-soft_masking", "false",
         "-max_target_seqs", "5000", "-out", str(tsv)],
        capture_output=True, text=True)
    if r.returncode != 0:
        die(f"blastn falló: {r.stderr.strip()[:300]}")

    # Las dos capas, por separado, igual que el módulo 08.
    por_sonda = {s["id"]: s for s in sondas}
    sp_por_especie: Dict[str, Set[str]] = {}
    pr_por_especie: Dict[str, Dict[str, List[tuple]]] = {}
    n_hits = 0
    with tsv.open() as fh:
        for ln in fh:
            c = ln.rstrip("\n").split("\t")
            if len(c) < 11:
                continue
            n_hits += 1
            qid, sid = c[0], c[1]
            s = por_sonda.get(qid)
            if not s:
                continue
            mm = int(c[4]) + int(c[5]) + (len(s["seq"]) - int(c[3]))
            genoma = sid.split("|")[0]
            especie = mapa.get(genoma, genoma)
            # Por contig y no solo por especie: dos partidores en contigs
            # distintos del mismo genoma no pueden dar un amplicón, y contarlos
            # juntos inventa riesgos. Comprobado contra el módulo 08 sobre su
            # propia base: agrupando por especie salían 6 riesgos donde el 08
            # ve 2, y los 4 de más eran pares repartidos entre contigs (D99).
            contig = sid
            if s["clase"] == "spacer" and mm <= max_mm_sp:
                sp_por_especie.setdefault(f"{s['gen']}|{s['rango']}", set()).add(especie)
            elif s["clase"] == "primer" and mm <= max_mm_pr:
                clave = f"{s['gen']}|{s['rango']}"
                pr_por_especie.setdefault(clave, {}).setdefault(contig, []).append(
                    (int(c[8]), int(c[9]), s["id"], especie))
    log(f"  {n_hits} alineamientos\n")

    filas = []
    for clave in sorted(set(sp_por_especie) | set(pr_por_especie)):
        gen, rango = clave.split("|")
        # Amplicón espurio: dos partidores distintos en la misma especie, a una
        # distancia que la RPA podría recorrer.
        amp_especies = set()
        for _contig, posiciones in pr_por_especie.get(clave, {}).items():
            # fw contra rv, no un partidor contra otro cualquiera: dos forward
            # no amplifican nada. Emparejar ids distintos sin mirar el sentido
            # marcaba cuatro riesgos de tcdB que el módulo 08 no ve (D99).
            fws = [x for x in posiciones if "|fw" in x[2] or x[2].endswith("fw")]
            rvs = [x for x in posiciones if "|rv" in x[2] or x[2].endswith("rv")]
            for a in fws:
                for b in rvs:
                    sep = (max(a[0], a[1], b[0], b[1])
                           - min(a[0], a[1], b[0], b[1]))
                    if sep <= max_amp:
                        amp_especies.add(a[3])
                        break
        riesgo = sorted(amp_especies & sp_por_especie.get(clave, set()))
        filas.append({
            "gen": gen, "rango": rango,
            "especies_con_spacer": len(sp_por_especie.get(clave, set())),
            "especies_con_amplicon": len(amp_especies),
            "riesgo_especies": ";".join(riesgo[:10]) or "-",
            "veredicto": "RIESGO" if riesgo else "ok",
        })

    if not filas:
        log("Ninguna sonda alineó contra el UHGG dentro de los umbrales.")
        return 0

    dest = out / "uhgg_screen.tsv"
    with dest.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]), delimiter="\t")
        w.writeheader()
        w.writerows(filas)

    log(f"{'gen':<7}{'rg':>4}{'spacer en':>11}{'amplicón en':>13}  veredicto")
    for f in filas:
        log(f"  {f['gen']:<7}{f['rango']:>3}{f['especies_con_spacer']:>10}"
            f"{f['especies_con_amplicon']:>12}  {f['veredicto']}")

    riesgos = [f for f in filas if f["veredicto"] == "RIESGO"]
    if riesgos:
        log(f"\n{len(riesgos)} diseño(s) con riesgo que las 66 especies no veían:")
        for f in riesgos:
            log(f"  {f['gen']} rango {f['rango']}: {f['riesgo_especies']}")
    else:
        log("\nNingún riesgo nuevo en el UHGG. La base de 66 especies bastaba "
            "para lo que este panel toca.")
    log(f"\n  {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
