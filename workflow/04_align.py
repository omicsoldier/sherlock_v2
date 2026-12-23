#!/usr/bin/env python3
"""Módulo 04 — Alineamiento múltiple y perfil de conservación.

Alinea las secuencias de cada gen blanco y calcula, columna a columna, cuán
conservado está el alineamiento.

Corrige A6 del v1. Allí se derivaba un consenso descartando las columnas con más
de la mitad de huecos y luego se cruzaban esas posiciones con las del
alineamiento, que ya no correspondían. Aquí no se recorta nada: cada fila del
perfil lleva su columna del alineamiento y su posición en la secuencia de
referencia, de modo que ambos sistemas de coordenadas quedan explícitos y
convertibles en cualquier momento.

Uso:
    python workflow/04_align.py [--config RUTA] [--genes tcdB,tcdA] [--force]
"""
from __future__ import annotations

import argparse
import csv
import math
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import die, load_config, log, read_fasta, stage_dir

GAP = "-"
BASES = ("A", "C", "G", "T")


def align(src: Path, dest: Path, method: str, threads: int, force: bool) -> None:
    """Ejecuta MAFFT, salvo que el resultado ya exista y sea más reciente."""
    if dest.is_file() and not force and dest.stat().st_mtime >= src.stat().st_mtime:
        log(f"  alineamiento ya presente: {dest.name}")
        return
    cmd = ["mafft", *method.split(), "--thread", str(threads), "--quiet", str(src)]
    with open(dest, "w") as fh:
        res = subprocess.run(cmd, stdout=fh, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        die(f"MAFFT falló en {src.name}: {res.stderr.strip()[:300]}")


def pick_reference(aln: Dict[str, str], accession: str) -> Tuple[str, str]:
    """Elige la fila que sirve de referencia de coordenadas."""
    for name, seq in aln.items():
        if name.split("|")[0] == accession:
            return name, seq
    die(f"La referencia {accession} no está en el alineamiento. "
        f"Cámbiala en config/config.yaml (align.reference).")


def column_to_reference(ref_row: str) -> List[Optional[int]]:
    """Posición en la referencia de cada columna, o None si allí hay un hueco."""
    mapping: List[Optional[int]] = []
    pos = 0
    for ch in ref_row:
        if ch != GAP:
            pos += 1
            mapping.append(pos)
        else:
            mapping.append(None)
    return mapping


def entropy(counts: Counter, total: int) -> float:
    """Entropía de Shannon en bits sobre las bases observadas, sin huecos."""
    if total <= 0:
        return 0.0
    h = 0.0
    for b in BASES:
        n = counts.get(b, 0)
        if n:
            p = n / total
            h -= p * math.log2(p)
    return h


def profile(aln: Dict[str, str], ref_name: str) -> List[dict]:
    """Perfil por columna, con las dos coordenadas en cada fila."""
    rows = list(aln.values())
    n = len(rows)
    width = len(rows[0])
    if any(len(r) != width for r in rows):
        die("El alineamiento tiene filas de distinto largo.")
    mapping = column_to_reference(aln[ref_name])

    out: List[dict] = []
    for col in range(width):
        counts = Counter(r[col] for r in rows)
        gaps = counts.get(GAP, 0)
        observed = n - gaps
        base_counts = Counter({b: counts.get(b, 0) for b in BASES})
        top, top_n = (base_counts.most_common(1)[0] if observed else ("", 0))
        out.append({
            "col": col + 1,
            "pos_ref": mapping[col] if mapping[col] is not None else "",
            "n_observadas": observed,
            "frac_hueco": round(gaps / n, 4),
            "base_mayoritaria": top if observed else "",
            "frac_mayoritaria": round(top_n / observed, 4) if observed else 0.0,
            "entropia_bits": round(entropy(base_counts, observed), 4),
            "identica": "si" if observed == n and top_n == n else "no",
        })
    return out


def conserved_windows(rows: List[dict], size: int) -> List[Tuple[int, int]]:
    """Tramos de `size` columnas idénticas en todas las secuencias, sin huecos."""
    flags = [r["identica"] == "si" for r in rows]
    out: List[Tuple[int, int]] = []
    run = 0
    for i, ok in enumerate(flags):
        run = run + 1 if ok else 0
        if run >= size:
            start = i - size + 2  # columna 1-based donde empieza la ventana
            out.append((start, start + size - 1))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=None)
    ap.add_argument("--genes", type=str, default=None,
                    help="Lista separada por comas; por omisión, los del config.")
    ap.add_argument("--force", action="store_true", help="Rehace los alineamientos.")
    args = ap.parse_args()

    cfg = load_config(args.config)
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "04_align")
    acfg = cfg["align"]
    threads = int(cfg.get("threads", 4))
    probe = int(cfg["accessibility"]["probe"])
    genes = args.genes.split(",") if args.genes else list(acfg["genes"])

    summary: List[dict] = []
    for gene in genes:
        src = data / "03_cds" / f"{gene}.fasta"
        if not src.is_file():
            die(f"Falta {src}. Ejecuta el módulo 03 primero.")
        log(f"{gene}:")
        dest = out / f"{gene}.aln.fasta"
        align(src, dest, acfg["method"], threads, args.force)

        aln = read_fasta(dest)
        ref_name, _ = pick_reference(aln, acfg["reference"])
        rows = profile(aln, ref_name)

        prof_path = out / f"{gene}.conservation.tsv"
        with open(prof_path, "w", newline="") as fh:
            w = csv.DictWriter(fh, delimiter="\t", fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

        identical = sum(1 for r in rows if r["identica"] == "si")
        windows = conserved_windows(rows, probe)
        ref_len = sum(1 for r in rows if r["pos_ref"] != "")
        log(f"  secuencias {len(aln)}, columnas {len(rows)}, referencia {ref_len} nt")
        log(f"  columnas idénticas en todas: {identical} ({identical/len(rows):.1%})")
        log(f"  ventanas de {probe} nt idénticas en todas: {len(windows)}")

        summary.append({
            "gene": gene, "n_secuencias": len(aln), "columnas": len(rows),
            "largo_referencia": ref_len, "columnas_identicas": identical,
            f"ventanas_{probe}nt_identicas": len(windows),
        })

    sum_path = out / "summary.tsv"
    with open(sum_path, "w", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", fieldnames=list(summary[0].keys()))
        w.writeheader()
        w.writerows(summary)
    log(f"\nResumen: {sum_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
