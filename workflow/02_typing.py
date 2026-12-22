#!/usr/bin/env python3
"""Módulo 02 — Tipificación por clado y registro de atributos.

Asigna el clado de cada aislado por identidad de su *tcdB* contra las
referencias ancla, y registra por separado la presencia de toxina binaria y el
estado de *tcdC*.

Corrige A4 del v1, que agrupaba por presencia de toxina binaria y trataba ese
grupo como si fuera el linaje RT027: 43 de 109 cepas así clasificadas no lo
eran. La toxina binaria no es exclusiva de RT027, de modo que aquí es un
atributo más, nunca el criterio de agrupación (ver D07).

Corrige también A5: el estado de *tcdC* no se decide por un umbral de longitud,
sino por tres señales independientes que se registran sin interpretar.

Uso:
    python workflow/02_typing.py [--config RUTA]
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path
from typing import Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (Assembly, check_orf, die, find_assemblies, gene_profile,
                    jaccard, kmers, load_config, log, stage_dir, write_fasta)

DIVERGENT = "divergente"
ABSENT = "ausente"


def read_manifest(path: Path) -> List[dict]:
    if not path.is_file():
        die(f"Falta el manifiesto del módulo 01: {path}. Ejecútalo primero.")
    with open(path, newline="") as fh:
        return [r for r in csv.DictReader(fh, delimiter="\t") if r["status"] == "ok"]


def longest(seqs: List[str]) -> Optional[str]:
    """Cuando un gen aparece más de una vez, se usa la copia más larga."""
    return max(seqs, key=len) if seqs else None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=None)
    args = ap.parse_args()

    cfg = load_config(args.config)
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "02_typing")
    tcfg = cfg["typing"]
    k = int(tcfg["kmer_size"])
    threshold = float(tcfg["min_jaccard"])
    wanted = {g: v.get("product_aliases", []) for g, v in cfg["genes"].items()}

    rows = read_manifest(data / "01_download" / "manifest.tsv")
    log(f"Ensamblados a tipificar: {len(rows)}")

    assemblies: Dict[str, Assembly] = {}
    for sub in ("filtered", "chilean", "anchors"):
        assemblies.update(find_assemblies(data / "01_download" / sub))

    # Perfil de las referencias de clado, primero: sin ellas no hay tipificación.
    ref_kmers: Dict[str, set] = {}
    for clade, acc in tcfg["clade_refs"].items():
        asm = assemblies.get(acc)
        if asm is None:
            die(f"Falta la referencia de clado {clade} ({acc}).")
        tcdb = gene_profile(asm, wanted)["genes"].get("tcdB")
        if not tcdb:
            die(f"La referencia {clade} ({acc}) no tiene tcdB anotado.")
        ref_kmers[clade] = kmers(tcdb, k)
        log(f"  referencia {clade}: {acc}, tcdB de {len(tcdb)} nt")

    results: List[dict] = []
    tcdb_seqs: Dict[str, str] = {}
    for i, row in enumerate(rows, 1):
        acc = row["accession"]
        asm = assemblies.get(acc)
        if asm is None:
            continue
        if i % 50 == 0:
            log(f"  {i}/{len(rows)}")

        prof = gene_profile(asm, wanted)
        genes, pseudo = prof["genes"], prof["pseudo"]
        tcdb = genes.get("tcdB")

        # Clado: por identidad de tcdB, nunca por toxina binaria.
        scores = {c: (jaccard(kmers(tcdb, k), kk) if tcdb else 0.0)
                  for c, kk in ref_kmers.items()}
        if not tcdb:
            clade = ABSENT
        else:
            best = max(scores, key=scores.get)
            clade = best if scores[best] >= threshold else DIVERGENT

        # tcdC: tres señales independientes, registradas sin interpretar.
        tcdc = genes.get("tcdC")
        orf = check_orf(tcdc) if tcdc else None

        if tcdb:
            tcdb_seqs[acc] = tcdb

        results.append({
            "accession": acc,
            "subset": row["subset"],
            "clade": clade,
            **{f"jaccard_{c}": f"{v:.4f}" for c, v in scores.items()},
            "tcdA": "si" if genes.get("tcdA") else "no",
            "tcdB": "si" if tcdb else "no",
            "tcdB_len": len(tcdb) if tcdb else 0,
            "binary_toxin": "si" if (genes.get("cdtA") and genes.get("cdtB")) else "no",
            "cdtA": "si" if genes.get("cdtA") else "no",
            "cdtB": "si" if genes.get("cdtB") else "no",
            "tcdC_len": len(tcdc) if tcdc else 0,
            "tcdC_pseudo": "si" if pseudo.get("tcdC") else "no",
            "tcdC_orf_completo": ("si" if orf.complete else "no") if orf else "",
            "tcdC_nota": "; ".join(orf.reasons) if orf and orf.reasons else "",
        })

    cols = list(results[0].keys()) if results else []
    tsv = out / "typing.tsv"
    with open(tsv, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t")
        w.writeheader()
        w.writerows(results)
    write_fasta(out / "tcdB.fasta", tcdb_seqs)

    # Resumen: clado frente a toxina binaria, para hacer visible que son
    # atributos distintos.
    log(f"\nResultados: {tsv}")
    clades = sorted({r["clade"] for r in results})
    log(f"\n{'clado':<16}{'n':>6}{'binaria +':>12}{'tcdC trunco':>14}")
    for c in clades:
        sub = [r for r in results if r["clade"] == c]
        bt = sum(1 for r in sub if r["binary_toxin"] == "si")
        tr = sum(1 for r in sub if r["tcdC_orf_completo"] == "no")
        log(f"{c:<16}{len(sub):>6}{bt:>12}{tr:>14}")
    log(f"\ntcdB recuperados: {len(tcdb_seqs)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
