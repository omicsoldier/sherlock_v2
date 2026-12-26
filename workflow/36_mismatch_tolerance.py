#!/usr/bin/env python3
"""Lo que el panel pierde de verdad, que es menos de lo que la cifra sugiere.

Toda la cobertura que este pipeline reporta se mide por coincidencia **exacta**:
un genoma cuenta como cubierto si el sitio aparece letra por letra. Pero Cas13a
no exige identidad perfecta. Molina Vargas et al. 2024
(doi:10.1093/nar/gkad1132) perfilan su tolerancia a desajustes y muestran que
dónde cae el desajuste importa más que cuántos hay, y Leski et al. 2023
(PMID 37081092) sitúan las regiones que no lo perdonan: el interruptor HEPN en
las posiciones 5-8 del spacer y la semilla central en 8-16.

De modo que un «98,64 % de cobertura» no significa que el 1,36 % restante sea
invisible. Este módulo mide cuánto de esa pérdida es un desajuste único y dónde
cae, que es lo que decide si el ensayo lo detectará igualmente.

    python workflow/36_mismatch_tolerance.py [--config RUTA]
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import die, leer_tsv, log, revcomp, stage_dir, load_config  # noqa: E402

HEPN = range(5, 9)        # interruptor de la nucleasa
SEMILLA = range(9, 17)    # semilla central


def region(pos: int) -> str:
    if pos in HEPN:
        return "interruptor HEPN"
    if pos in SEMILLA:
        return "semilla central"
    return "fuera de las críticas"


def cds_por_accession(f: Path) -> Dict[str, str]:
    out: Dict[str, str] = {}
    acc, buf = None, []
    for ln in open(f):
        if ln.startswith(">"):
            if acc and buf:
                out[acc] = "".join(buf).upper()
            buf = []
            m = re.search(r"(GC[AF]_\d+\.\d+)", ln)
            acc = m.group(1) if m else ln[1:].split()[0]
        else:
            buf.append(ln.strip())
    if acc and buf:
        out[acc] = "".join(buf).upper()
    return out


def mejor_sitio(blanco: str, s: str) -> Tuple[int, List[int]]:
    """Menor número de desajustes y sus posiciones en el spacer (desde su 5')."""
    L = len(blanco)
    mejor, donde = L, []
    for i in range(len(s) - L + 1):
        d = []
        for j in range(L):
            if blanco[j] != s[i + j]:
                d.append(j)
                if len(d) >= mejor:
                    break
        if len(d) < mejor:
            mejor, donde = len(d), d
            if mejor == 0:
                return 0, []
    return mejor, [L - j for j in donde]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=None)
    args = ap.parse_args()
    cfg = load_config(args.config)
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "36_mismatch_tolerance")
    dr = cfg["oligos"]["direct_repeat"].upper().replace("U", "T")

    sint = leer_tsv(data / "09_report" / "sintesis.tsv")
    if not sint:
        die("falta data/09_report/sintesis.tsv: ejecuta antes el módulo 09")
    guias = [r for r in sint
             if "crRNA" in r["tipo"] or "crrna" in r["tipo"]]

    resumen, detalle = [], []
    for r in guias:
        f = data / "03_cds" / f"{r['gen']}.fasta"
        if not f.is_file():
            continue
        cds = cds_por_accession(f)
        if not cds:
            continue
        blanco = revcomp(r["secuencia"].upper().replace("U", "T")[len(dr):])
        n = len(cds)
        exacto = uno = dos = 0
        for acc, s in cds.items():
            m, pos = mejor_sitio(blanco, s)
            if m == 0:
                exacto += 1
                uno += 1
                dos += 1
                continue
            if m <= 1:
                uno += 1
            if m <= 2:
                dos += 1
            if m <= 2:
                detalle.append({
                    "oligo": r["nombre"], "gen": r["gen"], "accession": acc,
                    "desajustes": m,
                    "posiciones": "; ".join(f"{p} ({region(p)})" for p in pos),
                    "toca_region_critica":
                        "si" if any(p in HEPN or p in SEMILLA for p in pos)
                        else "no",
                })
        resumen.append({
            "oligo": r["nombre"], "gen": r["gen"], "secuencias": n,
            "exacto_pct": f"{100 * exacto / n:.2f}",
            "hasta_1_mm_pct": f"{100 * uno / n:.2f}",
            "hasta_2_mm_pct": f"{100 * dos / n:.2f}",
            "ganancia_con_1_mm_pp": f"{100 * (uno - exacto) / n:.2f}",
        })

    if not resumen:
        die("no se pudo medir ningún canal")
    for nombre, filas in (("tolerancia.tsv", resumen), ("desajustes.tsv", detalle)):
        if not filas:
            continue
        with open(out / nombre, "w", newline="") as fh:
            w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                               fieldnames=list(filas[0].keys()))
            w.writeheader()
            w.writerows(filas)

    log("Cobertura exacta frente a cobertura con desajustes tolerados\n")
    log(f"  {'canal':<16}{'exacto':>9}{'<=1 mm':>9}{'ganancia':>11}")
    for f in resumen:
        log(f"  {f['oligo']:<16}{f['exacto_pct']:>8} %{f['hasta_1_mm_pct']:>8} %"
            f"{f['ganancia_con_1_mm_pp']:>9} pp")
    criticos = [d for d in detalle if d["toca_region_critica"] == "si"]
    log(f"\n  genomas no cubiertos exacto, con 1 o 2 desajustes: {len(detalle)}")
    log(f"  de ellos, con el desajuste en región crítica: {len(criticos)}")
    if criticos:
        for d in criticos:
            log(f"    {d['oligo']} / {d['accession']}: {d['posiciones']}")
    log("\n  Un desajuste fuera del interruptor HEPN y de la semilla central")
    log("  probablemente se detecta igual; uno dentro, probablemente no.")
    log("  Esa distinción es de la literatura, no una medida de este ensayo.")
    log(f"\n  escrito {out / 'tolerancia.tsv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
