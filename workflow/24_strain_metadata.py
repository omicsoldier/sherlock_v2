#!/usr/bin/env python3
"""Metadata completa de cada cepa usada en el diseño.

El pipeline registraba de cada ensamblado su accesión, sus rutas y sus métricas
de calidad, que es lo que necesita para trabajar. Pero describir el conjunto en
un artículo pide otra cosa: de qué cepa se trata, de qué país y de qué año, de
qué huésped, con qué se secuenció y quién la depositó. Eso estaba en NCBI y no
en el repositorio, de modo que la tabla de cepas había que rehacerla a mano.

Este módulo la construye: pide a NCBI Datasets el resumen de las accesiones del
conjunto, lo cruza con el clado que asignó el módulo 02 y con la calidad que
registró el módulo 01, y escribe una fila por cepa. También resume el conjunto
—países, años, niveles de ensamblado— porque es lo que se cita en la sección de
métodos.

No descarga genomas: solo metadata, en una llamada para todas las accesiones.

    python workflow/24_strain_metadata.py [--config RUTA]
"""
from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import die, load_config, log, stage_dir  # noqa: E402

CAMPOS = [
    "accession", "cepa", "organismo", "pais", "fecha_de_coleccion", "huesped",
    "fuente_de_aislamiento", "biosample", "bioproject", "nivel_de_ensamblado",
    "tecnologia_de_secuenciacion", "depositante", "fecha_de_publicacion",
    "tamano_del_genoma", "gc_pct", "contigs", "contig_n50",
    "clado", "completitud", "contaminacion", "ani", "subconjunto",
]


def hondo(d: dict, ruta: str, por_omision: str = "") -> str:
    """Lee una clave anidada con notación de puntos."""
    cur = d
    for parte in ruta.split("."):
        if not isinstance(cur, dict) or parte not in cur:
            return por_omision
        cur = cur[parte]
    return "" if cur is None else str(cur)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=None)
    ap.add_argument("--lote", type=int, default=100,
                    help="accesiones por llamada a NCBI")
    args = ap.parse_args()
    cfg = load_config(args.config)
    data = stage_dir(cfg, "")
    out = stage_dir(cfg, "24_strain_metadata")

    man = data / "01_download" / "manifest.tsv"
    if not man.is_file():
        die("falta data/01_download/manifest.tsv: ejecuta antes el módulo 01")
    filas_man = list(csv.DictReader(open(man), delimiter="\t"))
    accs = [r["accession"] for r in filas_man]
    subconj = {r["accession"]: r.get("subset", "") for r in filas_man}
    log(f"accesiones del conjunto: {len(accs)}")

    # Clado (módulo 02) y calidad (módulo 01), para no repetir el cálculo.
    clado = {}
    f_tip = data / "02_typing" / "typing.tsv"
    if f_tip.is_file():
        for r in csv.DictReader(open(f_tip), delimiter="\t"):
            clado[r.get("accession", "")] = (r.get("clado")
                                             or r.get("grupo") or "")
    calidad = {}
    f_cal = data / "01_download" / "calidad.tsv"
    if f_cal.is_file():
        for r in csv.DictReader(open(f_cal), delimiter="\t"):
            calidad[r["accession"]] = r

    # NCBI, por lotes: una llamada por cada cien accesiones.
    resumen: dict = {}
    for i in range(0, len(accs), args.lote):
        lote = accs[i:i + args.lote]
        lf = out / "accs.txt"
        lf.write_text("\n".join(lote))
        r = subprocess.run(
            ["datasets", "summary", "genome", "accession",
             "--inputfile", str(lf), "--as-json-lines"],
            capture_output=True, text=True)
        if r.returncode != 0:
            log(f"  lote {i // args.lote + 1}: NCBI no respondió, se omite")
            continue
        for linea in r.stdout.splitlines():
            if not linea.strip():
                continue
            try:
                d = json.loads(linea)
            except json.JSONDecodeError:
                continue
            resumen[d.get("accession", "")] = d
        log(f"  {min(i + args.lote, len(accs))}/{len(accs)} consultadas")
        lf.unlink(missing_ok=True)

    sin_datos = [a for a in accs if a not in resumen]
    if sin_datos:
        log(f"sin metadata en NCBI: {len(sin_datos)} "
            f"({', '.join(sin_datos[:3])}{'...' if len(sin_datos) > 3 else ''})")

    filas = []
    for acc in accs:
        d = resumen.get(acc, {})
        bs = "assembly_info.biosample."
        cal = calidad.get(acc, {})
        filas.append({
            "accession": acc,
            "cepa": hondo(d, bs + "strain"),
            "organismo": hondo(d, bs + "description.organism.organism_name"),
            "pais": hondo(d, bs + "geo_loc_name"),
            "fecha_de_coleccion": hondo(d, bs + "collection_date"),
            "huesped": hondo(d, bs + "host"),
            "fuente_de_aislamiento": hondo(d, bs + "isolation_source"),
            "biosample": hondo(d, bs + "accession"),
            "bioproject": hondo(d, "assembly_info.bioproject_accession"),
            "nivel_de_ensamblado": hondo(d, "assembly_info.assembly_level"),
            "tecnologia_de_secuenciacion": hondo(d, "assembly_info.sequencing_tech"),
            "depositante": hondo(d, "assembly_info.submitter"),
            "fecha_de_publicacion": hondo(d, "assembly_info.release_date"),
            "tamano_del_genoma": hondo(d, "assembly_stats.total_sequence_length"),
            "gc_pct": hondo(d, "assembly_stats.gc_percent"),
            "contigs": hondo(d, "assembly_stats.number_of_contigs"),
            "contig_n50": hondo(d, "assembly_stats.contig_n50"),
            "clado": clado.get(acc, ""),
            "completitud": cal.get("completeness", ""),
            "contaminacion": cal.get("contamination", ""),
            "ani": cal.get("ani_taxonomy_check", ""),
            "subconjunto": subconj.get(acc, ""),
        })

    f_out = out / "cepas.tsv"
    with open(f_out, "w", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                           fieldnames=CAMPOS)
        w.writeheader()
        w.writerows(filas)
    log(f"\nescrito en {f_out}")

    # Resumen del conjunto: lo que se cita en métodos.
    def cuenta(campo: str, n: int = 12) -> list:
        c = Counter(f[campo] for f in filas if f[campo])
        return c.most_common(n)

    def cuenta_pais(n: int = 15) -> list:
        """Por país, quitando la ciudad.

        NCBI escribe el origen unas veces como «Chile» y otras como
        «Chile:Santiago», de modo que contar la cadena entera partía el mismo
        país en dos filas y hacía parecer que había siete cepas chilenas cuando
        son doce (D54)."""
        c = Counter(f["pais"].split(":")[0].strip()
                    for f in filas if f["pais"])
        return c.most_common(n)

    anios = [f["fecha_de_coleccion"][:4] for f in filas
             if f["fecha_de_coleccion"][:4].isdigit()]
    L = ["# Cepas del conjunto de diseño", "",
         f"{len(filas)} ensamblados. Metadata de NCBI Datasets, cruzada con el "
         "clado del módulo 02 y la calidad del módulo 01. Una fila por cepa en "
         "`cepas.tsv`.", ""]
    L += [f"- Con nombre de cepa: {sum(1 for f in filas if f['cepa'])}",
          f"- Con país de origen: {sum(1 for f in filas if f['pais'])}",
          f"- Con fecha de colección: {sum(1 for f in filas if f['fecha_de_coleccion'])}",
          f"- Con huésped: {sum(1 for f in filas if f['huesped'])}"]
    if anios:
        L.append(f"- Años de colección: {min(anios)}–{max(anios)}")
    L.append("")
    c = cuenta_pais()
    if c:
        L += ["## Países", "", "| País | Ensamblados |", "|---|---|"]
        L += [f"| {k} | {v} |" for k, v in c]
        L.append("")
    for titulo, campo in (("Nivel de ensamblado", "nivel_de_ensamblado"),
                          ("Huésped", "huesped"),
                          ("Clado", "clado")):
        c = cuenta(campo)
        if not c:
            continue
        L += [f"## {titulo}", "", "| Valor | Ensamblados |", "|---|---|"]
        L += [f"| {k} | {v} |" for k, v in c]
        L.append("")
    (out / "resumen.md").write_text("\n".join(L) + "\n")
    log(f"resumen del conjunto: {out / 'resumen.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
