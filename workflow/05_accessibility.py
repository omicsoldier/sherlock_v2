#!/usr/bin/env python3
"""Módulo 05 — Accesibilidad estructural y ventanas candidatas.

Calcula con RNAplfold la probabilidad de que cada tramo del transcrito esté
desapareado, y la combina con el perfil de conservación del módulo 04 en una
tabla de ventanas candidatas, que es el insumo del diseño de guías.

Sobre qué se calcula el plegamiento. En el ensayo la Cas13a no encuentra el mRNA
completo, sino el transcrito del amplicón RT-RPA, de unos pocos cientos de
nucleótidos. Por eso el plegamiento se hace local, con una ventana del orden del
amplicón (`accessibility.window`), en lugar de plegar el gen entero: una
estructura que exigiera aparear bases separadas por miles de nucleótidos no
existe en la molécula que se va a detectar.

Las coordenadas son las de la referencia fijada en el módulo 04, de modo que
conservación y accesibilidad se cruzan sin conversiones implícitas: una
conversión de coordenadas hecha de memoria es una fuente de error silencioso.

Uso:
    python workflow/05_accessibility.py [--config RUTA] [--genes tcdB]
"""
from __future__ import annotations

import argparse
import csv
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import die, load_config, log, read_fasta, stage_dir, write_fasta


def reference_sequence(aln_path: Path, accession: str) -> str:
    """Secuencia de referencia sin huecos, tal como quedó en el alineamiento."""
    aln = read_fasta(aln_path)
    for name, seq in aln.items():
        if name.split("|")[0] == accession:
            return seq.replace("-", "")
    die(f"La referencia {accession} no está en {aln_path.name}.")


def run_plfold(seq: str, window: int, span: int, probe: int, workdir: Path) -> List[Optional[float]]:
    """Probabilidad de que el tramo de `probe` bases que termina en i no esté apareado.

    Devuelve una lista indexada desde 1: unpaired[i] corresponde al tramo
    [i-probe+1, i] del transcrito.
    """
    name = "ref"
    fasta = workdir / "in.fasta"
    write_fasta(fasta, {name: seq.replace("T", "U")})
    cmd = ["RNAplfold", "-W", str(window), "-L", str(span), "-u", str(probe)]
    with open(fasta) as fh:
        res = subprocess.run(cmd, stdin=fh, cwd=workdir,
                             capture_output=True, text=True)
    if res.returncode != 0:
        die(f"RNAplfold falló: {res.stderr.strip()[:300]}")

    lunp = workdir / f"{name}_lunp"
    if not lunp.is_file():
        die(f"RNAplfold no produjo {lunp.name}")

    values: List[Optional[float]] = [None] * (len(seq) + 1)
    for line in lunp.read_text().splitlines():
        if line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) < 2:
            continue
        try:
            i = int(parts[0])
        except ValueError:
            continue
        # La columna `probe` es la última pedida; "NA" en los primeros tramos.
        cell = parts[probe] if len(parts) > probe else "NA"
        if cell != "NA" and 1 <= i <= len(seq):
            try:
                values[i] = float(cell)
            except ValueError:
                pass
    return values


def gc_fraction(s: str) -> float:
    return (s.count("G") + s.count("C")) / len(s) if s else 0.0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=None)
    ap.add_argument("--genes", type=str, default=None)
    args = ap.parse_args()

    cfg = load_config(args.config)
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "05_accessibility")
    acc_cfg = cfg["accessibility"]
    window, span, probe = (int(acc_cfg["window"]), int(acc_cfg["span"]),
                           int(acc_cfg["probe"]))
    ref_acc = cfg["align"]["reference"]
    genes = args.genes.split(",") if args.genes else list(cfg["align"]["genes"])

    summary: List[dict] = []
    for gene in genes:
        aln_path = data / "04_align" / f"{gene}.aln.fasta"
        cons_path = data / "04_align" / f"{gene}.conservation.tsv"
        if not aln_path.is_file() or not cons_path.is_file():
            die(f"Falta la salida del módulo 04 para {gene}. Ejecútalo primero.")

        seq = reference_sequence(aln_path, ref_acc)
        log(f"{gene}: referencia de {len(seq)} nt, ventana {window}, span {span}")

        with tempfile.TemporaryDirectory() as tmp:
            unpaired = run_plfold(seq, window, span, probe, Path(tmp))

        # Perfil de conservación. Se guarda completo y, además, el índice de
        # la columna que corresponde a cada posición de la referencia.
        profile_rows: List[dict] = []
        col_of_pos: Dict[int, int] = {}
        with open(cons_path, newline="") as fh:
            for row in csv.DictReader(fh, delimiter="\t"):
                profile_rows.append(row)
                if row["pos_ref"]:
                    col_of_pos[int(row["pos_ref"])] = int(row["col"])

        rows: List[dict] = []
        for start in range(1, len(seq) - probe + 2):
            end = start + probe - 1
            if start not in col_of_pos or end not in col_of_pos:
                continue
            # Se evalúa el tramo completo del alineamiento entre ambos
            # extremos, columnas de inserción incluidas. Saltárselas daría por
            # conservada una ventana en la que otras cepas llevan bases extra,
            # con las que el spacer no hibridaría.
            cols = profile_rows[col_of_pos[start] - 1:col_of_pos[end]]
            if len(cols) < probe:
                continue
            inserciones = len(cols) - probe
            identical = sum(1 for c in cols if c["identica"] == "si")
            min_major = min(float(c["frac_mayoritaria"]) for c in cols)
            max_gap = max(float(c["frac_hueco"]) for c in cols)
            sub = seq[start - 1:end]
            rows.append({
                "pos_inicio": start,
                "pos_fin": end,
                "secuencia": sub,
                "gc": round(gc_fraction(sub), 4),
                "columnas_alineamiento": len(cols),
                "inserciones": inserciones,
                "columnas_identicas": identical,
                "todas_identicas": "si" if identical == len(cols) else "no",
                "frac_mayoritaria_min": round(min_major, 4),
                "frac_hueco_max": round(max_gap, 4),
                "copias_en_referencia": seq.count(sub),
                "prob_desapareado": (round(unpaired[end], 6)
                                     if unpaired[end] is not None else ""),
            })

        path = out / f"{gene}.windows.tsv"
        with open(path, "w", newline="") as fh:
            w = csv.DictWriter(fh, delimiter="\t", fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

        perfect = [r for r in rows if r["todas_identicas"] == "si"]
        with_acc = [r for r in perfect if r["prob_desapareado"] != ""]
        best = sorted(with_acc, key=lambda r: -float(r["prob_desapareado"]))[:3]
        log(f"  ventanas totales {len(rows)}, idénticas en todas {len(perfect)}")
        if best:
            log("  más accesibles entre las idénticas:")
            for r in best:
                log(f"    pos {r['pos_inicio']:>5}  p={float(r['prob_desapareado']):.4f}"
                    f"  GC={r['gc']:.2f}  {r['secuencia']}")
        summary.append({
            "gene": gene, "ventanas": len(rows), "identicas": len(perfect),
            "mejor_prob": (round(float(best[0]["prob_desapareado"]), 6)
                           if best else ""),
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
