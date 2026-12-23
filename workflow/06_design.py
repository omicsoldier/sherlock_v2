#!/usr/bin/env python3
"""Módulo 06 — Diseño de blancos completos: partidores y guía entre ellos.

Usa ADAPT en modo `complete-targets`, que busca a la vez el par de partidores y
el conjunto de guías contenido entre ellos. El modo `sliding-window`, en cambio,
diseña solo guías, y luego buscaba partidores por separado: de ahí que 29 de sus
un spacer quede fuera de su propio amplicón, con lo que nunca se amplificaría
la región que la guía reconoce. Con `complete-targets` eso no puede ocurrir
por construcción (ver D11).

Dos detalles de la salida de ADAPT que es fácil interpretar mal:

- Las guías salen **en el mismo sentido que las secuencias de entrada**. Lo que
  se sintetiza es su complemento reverso (D01). Aquí la conversión es
  explícita y se verifica.
- Las posiciones son índices **base 0** y **absolutos sobre el alineamiento**.
  No se les suma el inicio de ninguna ventana (D02).

Uso:
    python workflow/06_design.py [--genes tcdB] [--adapt-bin RUTA] [--force]
"""
from __future__ import annotations

import argparse
import csv
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (die, load_config, log, read_fasta, revcomp, stage_dir)


def find_adapt(explicit: Optional[Path]) -> str:
    """Localiza el ejecutable de ADAPT."""
    if explicit:
        if not Path(explicit).is_file():
            die(f"No existe el ejecutable de ADAPT: {explicit}")
        return str(explicit)
    found = shutil.which("design.py")
    if found:
        return found
    for cand in ("/opt/mm/envs/adapt/bin/design.py",
                 Path.home() / "miniconda3/envs/adapt/bin/design.py"):
        if Path(cand).is_file():
            return str(cand)
    die("No se encontró design.py (ADAPT). Activa el entorno 'adapt' "
        "(env/adapt.yml) o pasa --adapt-bin.")


def run_adapt(binary: str, aln: Path, out_prefix: Path, d: dict, force: bool) -> Path:
    """Ejecuta ADAPT. El programa añade '.tsv' al nombre que se le pasa."""
    produced = Path(str(out_prefix) + ".tsv")
    if produced.is_file() and not force and produced.stat().st_mtime >= aln.stat().st_mtime:
        log(f"  diseño ya presente: {produced.name}")
        return produced
    cmd = [
        binary, "complete-targets", "fasta", str(aln),
        "-o", str(out_prefix),
        "-gl", str(d["guide_length"]),
        "-pl", str(d["primer_length"]),
        "--max-target-length", str(d["max_target_length"]),
        "--best-n-targets", str(d["best_n_targets"]),
        "--primer-gc-content-bounds", str(d["primer_gc_bounds"][0]), str(d["primer_gc_bounds"][1]),
        "--obj", d["objective"],
        "--predict-cas13a-activity-model",
        "--seed", str(d["seed"]),
    ]
    log(f"  ejecutando ADAPT ({' '.join(cmd[1:6])} ...)")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not produced.is_file():
        die(f"ADAPT falló en {aln.name}:\n{res.stderr.strip()[-800:]}")
    return produced


def reference_row(aln: Dict[str, str], accession: str) -> str:
    for name, seq in aln.items():
        if name.split("|")[0] == accession:
            return seq
    die(f"La referencia {accession} no está en el alineamiento.")


def alignment_to_reference(ref_row: str) -> List[Optional[int]]:
    """Posición en la referencia de cada columna (índice base 0 → posición base 1)."""
    out: List[Optional[int]] = []
    pos = 0
    for ch in ref_row:
        if ch != "-":
            pos += 1
            out.append(pos)
        else:
            out.append(None)
    return out


def parse_targets(path: Path, aln: Dict[str, str], ref_row: str, gene: str,
                  guide_len: int) -> List[dict]:  # noqa: C901
    """Lee la salida de ADAPT y la traduce a oligos verificados."""
    mapping = alignment_to_reference(ref_row)
    ref_seq = ref_row.replace("-", "")
    rows: List[dict] = []

    with open(path, newline="") as fh:
        for rank, rec in enumerate(csv.DictReader(fh, delimiter="\t"), 1):
            guides = rec["guide-target-sequences"].split()
            positions = [int(p) for p in
                         rec["guide-target-sequence-positions"].strip("{}").replace(",", " ").split()]
            # ADAPT puede proponer VARIOS partidores por extremo, que cubren
            # la población en conjunto y se mezclan en la reacción. Se guardan
            # todos, separados por ";" (ver D15).
            lps = rec["left-primer-target-sequences"].split()
            rps = rec["right-primer-target-sequences"].split()
            lp = ";".join(lps)
            rp = ";".join(rps)
            lp_start = int(rec["left-primer-start"])
            rp_start = int(rec["right-primer-start"])

            for gi, (guide, gpos) in enumerate(zip(guides, positions), 1):
                # --- comprobación 1: la posición informada es la real ---
                # La guía no tiene por qué coincidir con la referencia: ADAPT
                # elige la variante que mejor cubre el conjunto, que puede ser
                # otra. La referencia solo fija el sistema de coordenadas
                # (ver D14). Lo que sí debe cumplirse es que alguna secuencia
                # lleve esa guía en esa columna.
                n_con_guia = sum(1 for row in aln.values()
                                 if row[gpos:gpos + guide_len] == guide)
                if n_con_guia == 0:
                    die(f"{gene} rango {rank}: la guía no aparece en la columna "
                        f"{gpos} en ninguna secuencia. ADAPT cambió de convención "
                        f"de índices; revisa el módulo 06 antes de seguir.")
                igual_a_referencia = ref_row[gpos:gpos + guide_len] == guide

                ref_positions = mapping[gpos:gpos + guide_len]
                if any(p is None for p in ref_positions):
                    # La guía cae sobre una inserción respecto de la referencia.
                    start_ref = end_ref = None
                else:
                    start_ref, end_ref = ref_positions[0], ref_positions[-1]

                # --- comprobación 2: orientación (D01) ---
                spacer = revcomp(guide)
                if revcomp(spacer) != guide:
                    die(f"{gene} rango {rank}: el complemento reverso no es involutivo.")
                hybridises = any(guide in r.replace("-", "") for r in aln.values())
                sense_error = (any(spacer in r.replace("-", "") for r in aln.values())
                               and not hybridises)

                # --- comprobación 3: la guía queda dentro del amplicón (D02) ---
                lp_end = lp_start + max(len(x) for x in lps)  # tras el partidor
                g_end = gpos + guide_len
                inside = lp_end <= gpos and g_end <= rp_start

                rows.append({
                    "gene": gene,
                    "rango": rank,
                    "guia_n": gi,
                    "objetivo": round(float(rec["objective-value"]), 4),
                    "actividad_esperada": round(float(rec["guide-set-expected-activity"]), 4),
                    "frac_cubierta_adapt": round(float(rec["total-frac-bound-by-guides"]), 4),
                    "col_guia_inicio": gpos,
                    "pos_ref_inicio": start_ref if start_ref else "",
                    "pos_ref_fin": end_ref if end_ref else "",
                    "secuencia_blanco": guide,
                    "secuencias_con_guia": n_con_guia,
                    "igual_a_referencia": "si" if igual_a_referencia else "no",
                    "spacer": spacer,
                    "amplicon_inicio": int(rec["target-start"]),
                    "amplicon_fin": int(rec["target-end"]),
                    "amplicon_largo": int(rec["target-length"]),
                    "primer_fw": lp,
                    "primer_rv": rp,
                    "n_primer_fw": len(lps),
                    "n_primer_rv": len(rps),
                    "guia_en_amplicon": "si" if inside else "no",
                    "guia_hibrida": "si" if hybridises else "no",
                    "orientacion_invertida": "si" if sense_error else "no",
                })
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=None)
    ap.add_argument("--genes", type=str, default=None)
    ap.add_argument("--adapt-bin", type=Path, default=None)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    cfg = load_config(args.config)
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "06_design")
    d = cfg["design"]
    ref_acc = cfg["align"]["reference"]
    genes = args.genes.split(",") if args.genes else list(cfg["align"]["genes"])
    binary = find_adapt(args.adapt_bin)
    log(f"ADAPT: {binary}")

    all_rows: List[dict] = []
    for gene in genes:
        aln_path = data / "04_align" / f"{gene}.aln.fasta"
        if not aln_path.is_file():
            die(f"Falta {aln_path}. Ejecuta el módulo 04 primero.")
        log(f"{gene}:")
        produced = run_adapt(binary, aln_path, out / f"{gene}.targets", d, args.force)
        aln = read_fasta(aln_path)
        rows = parse_targets(produced, aln, reference_row(aln, ref_acc), gene,
                             int(d["guide_length"]))
        bad_amp = [r for r in rows if r["guia_en_amplicon"] == "no"]
        bad_or = [r for r in rows if r["orientacion_invertida"] == "si"]
        log(f"  candidatos {len(rows)} | fuera del amplicón {len(bad_amp)} | "
            f"orientación invertida {len(bad_or)}")
        if bad_amp or bad_or:
            die(f"{gene}: hay diseños que no superan las comprobaciones. "
                f"No se continúa (ver D01 y D02).")
        all_rows.extend(rows)

    # Con --genes solo se rediseñan esos genes, pero la tabla conjunta debe
    # seguir conteniendo los demás: ADAPT tarda decenas de minutos en los genes
    # largos y sobrescribirla dejaría el pipeline sin diseños que ya estaban
    # calculados y verificados. Los resultados por gen se conservan en
    # <gen>.targets.tsv, así que la tabla se reconstruye a partir de ellos.
    path = out / "targets.tsv"
    rehechos = {r["gene"] for r in all_rows}
    previas = []
    if path.exists():
        with open(path) as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                if r["gene"] not in rehechos:
                    previas.append(r)
    if previas:
        log(f"  se conservan {len(previas)} candidatos de "
            f"{len(set(x['gene'] for x in previas))} genes no rediseñados")
    all_rows = previas + all_rows
    if not all_rows:
        die("no hay ningún candidato que escribir")
    campos = list(all_rows[-1].keys())
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", fieldnames=campos,
                           extrasaction="ignore")
        w.writeheader()
        for r in all_rows:
            w.writerow({k: r.get(k, "") for k in campos})
    log(f"\nDiseños: {path}  ({len(all_rows)} candidatos)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
