#!/usr/bin/env python3
"""Contrasta el control de 16S con el catálogo de cepas tipo de NCBI.

Las 29 especies de exclusión del módulo 08 son pocas para juzgar un blanco en el
16S, que es el gen más conservado de la bacteria: D23 dejó anotado que antes de
sintetizar había que contrastarlo con un catálogo amplio. Este módulo lo hace
contra `16S_ribosomal_RNA` de NCBI, la base curada de secuencias de 16S de cepas
tipo de bacterias y arqueas, unas 27.600 en 2026.

La pregunta que responde no es cuántas especies comparten algún tramo, que en un
gen así siempre serán miles, sino cuántas llevan **a la vez** el sitio del crRNA
y los dos partidores, que son las únicas que podrían dar señal completa.

Se descarga de ftp.ncbi.nlm.nih.gov y se guarda en caché: son unos 70 MB.
"""

import argparse
import csv
import re
import shutil
import subprocess
import sys
import tarfile
import urllib.request
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import die, load_config, log, stage_dir

URL = ("https://ftp.ncbi.nlm.nih.gov/blast/db/16S_ribosomal_RNA.tar.gz")
DB = "16S_ribosomal_RNA"


def asegurar_db(cache: Path) -> Path:
    """Descarga y descomprime la base, si no está ya."""
    cache.mkdir(parents=True, exist_ok=True)
    if (cache / f"{DB}.ndb").exists():
        log(f"  base ya en caché: {cache}")
        return cache
    tgz = cache / "16S_ribosomal_RNA.tar.gz"
    log(f"  descargando {URL} (~70 MB)...")
    with urllib.request.urlopen(URL, timeout=900) as r, open(tgz, "wb") as fh:
        shutil.copyfileobj(r, fh)
    # Contenido descargado: se extrae en su propio directorio y nada se ejecuta
    # desde él.
    with tarfile.open(tgz) as tf:
        for m in tf.getmembers():
            if m.isdir() or m.isfile():
                p = Path(m.name)
                if p.is_absolute() or ".." in p.parts:
                    die(f"ruta sospechosa en el archivo: {m.name}")
        tf.extractall(cache)
    tgz.unlink(missing_ok=True)
    return cache


def especie(titulo: str) -> str:
    """Nombre binomial del título de la secuencia."""
    m = re.search(r"(?:^|\s)([A-Z][a-z]+ [a-z]+)", titulo)
    return m.group(1) if m else titulo.split()[0]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cache", type=Path,
                    default=Path.home() / ".cache" / "sherlock_16S",
                    help="dónde guardar la base de NCBI")
    args = ap.parse_args()

    cfg = load_config()
    data = Path(cfg["paths"]["data"])
    f_ctrl = data / "11_control" / "control_16S.tsv"
    if not f_ctrl.exists():
        die(f"falta {f_ctrl}: ejecuta antes el módulo 11")
    if not shutil.which("blastn"):
        die("falta blastn")

    filas = [r for r in csv.DictReader(open(f_ctrl), delimiter="\t")
             if r.get("primer_fw")]
    if not filas:
        die("ningún candidato con partidores en el módulo 11")
    mejor = max(filas,
                key=lambda r: int(str(r["genomas_completos"]).split("/")[0]))
    log(f"Control de 16S en la posición {mejor['pos_en_16S']}, "
        f"amplicón de {mejor['amplicon_largo']} nt")

    out = stage_dir(cfg, "15_16S_catalog")
    cache = asegurar_db(args.cache)

    consultas = {
        "sitio_crRNA": str(mejor["secuencia_blanco"]).upper(),
        "primer_fw": str(mejor["primer_fw"]).upper().split(";")[0],
        "primer_rv": str(mejor["primer_rv"]).upper().split(";")[0],
    }
    f_q = out / "consultas.fasta"
    with open(f_q, "w") as fh:
        for k, v in consultas.items():
            fh.write(f">{k}\n{v}\n")

    log("  alineando con blastn-short...")
    pr = subprocess.run(
        ["blastn", "-query", str(f_q), "-db", DB, "-task", "blastn-short",
         "-word_size", "11", "-evalue", "1000", "-perc_identity", "90",
         "-max_target_seqs", "50000", "-num_threads", "4",
         "-outfmt", "6 qseqid pident length qlen stitle"],
        capture_output=True, text=True, cwd=cache, timeout=3600)
    if pr.returncode != 0:
        die(f"blastn falló: {pr.stderr[:300]}")

    exacto = defaultdict(set)
    un_des = defaultdict(set)
    parcial = defaultdict(set)
    for ln in pr.stdout.splitlines():
        f = ln.split("\t")
        if len(f) < 5:
            continue
        q, pid, alen, qlen, tit = f[0], float(f[1]), int(f[2]), int(f[3]), f[4]
        sp = especie(tit)
        parcial[q].add(sp)
        if alen >= qlen - 1:          # la consulta alinea entera
            if pid >= 100.0:
                exacto[q].add(sp)
            if pid >= 96.0:
                un_des[q].add(sp)

    # Lo que de verdad importa: las que llevan los tres elementos
    completas = exacto["sitio_crRNA"] & exacto["primer_fw"] & exacto["primer_rv"]
    relajado = un_des["sitio_crRNA"] & un_des["primer_fw"] & un_des["primer_rv"]

    path = out / "catalogo_16S.tsv"
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["elemento", "especies_parciales", "especies_exactas",
                    "especies_1_desajuste"])
        for q in consultas:
            w.writerow([q, len(parcial[q]), len(exacto[q]), len(un_des[q])])
        w.writerow([])
        w.writerow(["especies_con_los_tres_elementos", "", len(completas), ""])
        for sp in sorted(completas):
            w.writerow(["", "", sp, ""])
        w.writerow(["con_1_desajuste_en_cualquiera", "", len(relajado), ""])
        for sp in sorted(relajado - completas):
            w.writerow(["", "", sp, ""])

    log(f"\n{'elemento':<14}{'parciales':>11}{'exactas':>9}{'1 desaj.':>10}")
    for q in consultas:
        log(f"{q:<14}{len(parcial[q]):>11}{len(exacto[q]):>9}{len(un_des[q]):>10}")

    log(f"\nEspecies con el sitio del crRNA y los dos partidores: "
        f"{len(completas)}")
    for sp in sorted(completas):
        log(f"   {sp}")
    if relajado - completas:
        log(f"Con un desajuste en cualquiera de los tres, "
            f"{len(relajado)} en total:")
        for sp in sorted(relajado - completas):
            log(f"   {sp}")
    log(f"\nResultados: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
