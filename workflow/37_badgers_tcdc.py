#!/usr/bin/env python3
"""Guías artificiales para el canal más difícil del panel: tcdC de RT027.

Los cinco genes del panel se resuelven con guías naturales, porque ADAPT ya
alcanza el 100 % de cobertura hasta el 95 % de identidad y una guía artificial
no mejora un 100 %. El canal de RT027 es otro asunto: discriminar la deleción
Δ117 de tcdC es distinguir una sola base, y el módulo 10 lo resuelve metiendo un
desajuste sintético elegido a mano sobre la región semilla.

Mantena et al. 2025 (doi:10.1038/s41587-024-02422-w, Nature Biotechnology)
automatizan precisamente eso. Su objetivo `diff` busca guías con varios
desajustes respecto a cualquier secuencia natural que maximicen la diferencia de
actividad entre un conjunto on-target y uno off-target, y reportan que sus
diseños acaban colocando el SNP discriminante en la región sensible de Cas13a,
que es el mismo razonamiento del módulo 10 hecho por búsqueda en vez de a ojo.

BADGERS vive en su propio entorno, con Python 3.7 y ADAPT como dependencia, así
que no se invoca desde aquí: este módulo prepara su entrada y luego lee su
salida, igual que el módulo 29 hace con PrimedRPA.

    python3 workflow/37_badgers_tcdc.py [--gene tcdC] [--grupo clade2_RT027]

Primera pasada, sin resultados de BADGERS todavía: escribe los dos alineamientos
y dice qué ejecutar. Segunda pasada, con el TSV ya en su sitio: lo convierte a
crRNA y lo compara con el discriminante del módulo 10.
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path
from typing import Dict

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (die, leer_tsv, load_config, log, mismatches,  # noqa: E402
                    read_fasta, revcomp, stage_dir, write_fasta)

HEPN = range(5, 9)
SEMILLA = range(9, 17)


def region(pos: int) -> str:
    if pos in HEPN:
        return "interruptor HEPN"
    if pos in SEMILLA:
        return "semilla central"
    return "fuera de las criticas"


def particionar(aln: Dict[str, str], grupo: str) -> tuple:
    """Separa el alineamiento en on-target y off-target por la etiqueta de
    grupo que el módulo 03 deja en el nombre."""
    dentro = {n: s for n, s in aln.items() if f"|{grupo}" in n}
    fuera = {n: s for n, s in aln.items() if f"|{grupo}" not in n}
    return dentro, fuera


def a_crrna(protospacer: str, dr: str) -> str:
    """De lo que BADGERS devuelve al oligo que se sintetiza.

    Su TSV da la secuencia en el marco del protoespaciador, es decir, la hebra
    del blanco. El spacer es su complemento reverso, en RNA, con el direct
    repeat delante."""
    return dr + revcomp(protospacer.upper()).replace("T", "U")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config")
    ap.add_argument("--gene", default="tcdC")
    ap.add_argument("--grupo", default="clade2_RT027")
    ap.add_argument("--resultados", type=Path,
                    help="TSV de BADGERS; por defecto, el de su directorio de trabajo")
    args = ap.parse_args()

    cfg = load_config(Path(args.config) if args.config else None)
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "37_badgers")
    dr = cfg["oligos"]["direct_repeat"]
    largo = int(cfg["design"]["guide_length"])

    aln_f = data / "04_align" / f"{args.gene}.aln.fasta"
    if not aln_f.exists():
        die(f"falta {aln_f}; ejecuta antes el módulo 04")
    aln = read_fasta(aln_f)

    dentro, fuera = particionar(aln, args.grupo)
    if not dentro:
        die(f"ninguna secuencia del grupo {args.grupo} en {aln_f}")
    if not fuera:
        die(f"todas las secuencias de {aln_f} son del grupo {args.grupo}: "
            "no hay off-target contra el que discriminar")

    entrada = out / "entrada"
    entrada.mkdir(parents=True, exist_ok=True)
    write_fasta(entrada / f"{args.grupo}.fasta", dentro)
    write_fasta(entrada / "resto.fasta", fuera)
    log(f"{args.gene}: {len(dentro)} secuencias de {args.grupo}, {len(fuera)} del resto")
    log(f"  entrada para BADGERS en {entrada}")

    tsv = args.resultados
    if tsv is None:
        por_defecto = Path.home() / "badgers_work" / "resultados"
        for nombre in ("results_compiled_wgan_am.tsv", "results_compiled_evolutionary.tsv"):
            if (por_defecto / nombre).exists():
                tsv = por_defecto / nombre
                break

    if tsv is None or not tsv.exists():
        log("\nTodavía no hay resultados de BADGERS. En su entorno:")
        log(f"  python design_guides.py diff both {entrada} ~/badgers_work/resultados")
        log("y vuelve a ejecutar este módulo.")
        return

    filas = leer_tsv(tsv)
    if not filas:
        die(f"{tsv} no tiene filas")
    col = "guide_sequence"
    if col not in filas[0]:
        die(f"{tsv} no trae la columna {col}; columnas: {', '.join(filas[0])}")

    log(f"\n{len(filas)} diseños en {tsv.name}")

    # El crRNA que el módulo 10 produjo, para comparar contra lo mismo.
    nat = None
    disc = data / "10_discriminant" / "discriminante.tsv"
    if disc.exists():
        for f in leer_tsv(disc):
            if f.get("spacer_mmv") or f.get("spacer"):
                nat = (f.get("spacer_mmv") or f.get("spacer")).upper().replace("U", "T")
                break

    salida = []
    for f in filas:
        g = f[col].strip().upper()
        if len(g) != largo:
            continue
        fila = {
            "fuente": "badgers",
            "gene": args.gene,
            "grupo": args.grupo,
            "start_pos": f.get("start_pos", ""),
            "fitness": f.get("fitness", ""),
            "act_on_target": f.get("mean_on_target_act", ""),
            "act_off_target": f.get("mean_off_target_act", ""),
            "G_PFS": f.get("G_PFS", ""),
            "protospacer": g,
            "crrna": a_crrna(g, dr),
        }
        if nat and len(nat) == len(g):
            d = mismatches(revcomp(g), nat)
            fila["desajustes_vs_modulo10"] = d
            donde = [i + 1 for i, (a, b) in enumerate(zip(revcomp(g), nat, strict=True)) if a != b]
            fila["posiciones"] = ";".join(str(p) for p in donde)
            fila["regiones"] = ";".join(sorted({region(p) for p in donde}))
        salida.append(fila)

    if not salida:
        die(f"ningún diseño de {tsv} mide {largo} nt, que es el spacer de este panel")

    dest = out / "badgers_tcdc.tsv"
    campos = list(salida[0])
    with dest.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=campos, delimiter="\t")
        w.writeheader()
        w.writerows(salida)
    log(f"  {len(salida)} diseños escritos en {dest}")

    if nat:
        log("\nFrente al discriminante del módulo 10:")
        for f in salida[:5]:
            d = f.get("desajustes_vs_modulo10")
            if d is None:
                continue
            log(f"  posición {f['start_pos']:>5}: {d} desajustes, en {f.get('regiones') or 'ninguna'}")
    else:
        log("\n  (sin data/10_discriminant/discriminante.tsv no hay con qué comparar)")


if __name__ == "__main__":
    main()
