#!/usr/bin/env python3
"""Cobertura del panel por grupos de secuencia, al margen de la tipificación.

El módulo 02 agrupa los aislados por clado, y el 14 valida en ensamblados no
usados. Ninguno de los dos responde una pregunta que la literatura plantea
expresamente para *tcdB*: si el sitio de cada crRNA cubre la diversidad real del
gen, que no sigue la filogenia de la cepa.

Dos trabajos de 2020 lo establecen. Shen et al. (*Commun Biol* 3:347,
doi:10.1038/s42003-020-1078-y) subtipifican TcdB sobre 3.269 genomas y concluyen
que *"the distribution of TcdB subtypes was not completely aligned with the
phylogeny of C. difficile"*, porque los genes *tcdB* *"not only frequently
mutate, but also continuously transfer and exchange among C. difficile
strains"*. Mansfield et al. (*PLoS Pathog* 16:e1009181,
doi:10.1371/journal.ppat.1009181), sobre 8.839 genomas, describen que
*"TcdB has diversified through extensive homologous recombination throughout its
entire sequence"*, frente a TcdA, que varía sobre todo en el número de
repeticiones de su región C-terminal. Los mismos autores afirman que
*"toxin sequence variation poses major challenges for the development of
diagnostic assays"*.

La consecuencia para este pipeline es concreta: **seleccionar genomas por clado
no garantiza haber cubierto la diversidad de tcdB**. Por eso aquí los aislados se
agrupan por similitud de secuencia del propio gen, sin usar la tipificación, y se
mide la cobertura del sitio dentro de cada grupo. Un sitio que falle en un grupo
entero es un punto ciego, aunque la cobertura global parezca alta.

No se reproduce aquí ninguno de los dos esquemas de subtipos publicados, que son
de aminoácidos y no son intercambiables entre sí (Shen define B1-B8; Mansfield,
B1-B12). Lo que se mide es diversidad de nucleótidos, que es sobre lo que actúan
el crRNA y los partidores.
"""

import argparse
import csv
import sys
from pathlib import Path
from typing import Dict, List, Set

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import die, load_config, log, read_fasta, revcomp, stage_dir

K = 21
UMBRAL = 0.90


def kmers(s: str, k: int = K) -> Set[str]:
    return {s[i:i + k] for i in range(len(s) - k + 1)}


def agrupa(seqs: Dict[str, str], umbral: float = UMBRAL) -> List[List[str]]:
    """Agrupa por similitud de Jaccard sobre k-meros, sin usar la tipificación."""
    km = {a: kmers(s) for a, s in seqs.items()}
    grupos: List[List[str]] = []
    for a in seqs:
        for g in grupos:
            rep = g[0]
            inter = len(km[a] & km[rep])
            union = len(km[a] | km[rep]) or 1
            if inter / union >= umbral:
                g.append(a)
                break
        else:
            grupos.append([a])
    grupos.sort(key=len, reverse=True)
    return grupos


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--umbral", type=float, default=UMBRAL,
                    help="Jaccard mínimo para agrupar (por defecto 0.90)")
    args = ap.parse_args()

    cfg = load_config()
    data = Path(cfg["paths"]["data"])
    f_sint = data / "09_report" / "sintesis.tsv"
    if not f_sint.exists():
        die(f"falta {f_sint}: ejecuta antes el módulo 09")
    dr = cfg["oligos"]["direct_repeat"].upper().replace("U", "T")

    filas = list(csv.DictReader(open(f_sint), delimiter="\t"))
    crs = [r for r in filas if r.get("tipo") == "crRNA"]
    if not crs:
        die("ningún crRNA en la lista de síntesis")

    out = stage_dir(cfg, "16_subtypes")
    resultados = []
    log(f"{'gen':<8}{'secs':>6}{'grupos':>8}{'grupos cubiertos':>18}"
        f"{'cobertura':>11}")
    for r in crs:
        nombre = r.get("nombre", "")
        gen = next((g for g in cfg["align"]["genes"] if g in nombre), None)
        if not gen:
            continue
        f_gen = data / "03_cds" / f"{gen}.fasta"
        if not f_gen.exists():
            continue
        seqs = {n.split("|")[0]: s.upper()
                for n, s in read_fasta(f_gen).items()}
        if not seqs:
            continue
        spacer = r["secuencia"].upper().replace("U", "T")[len(dr):]
        blanco = revcomp(spacer)
        grupos = agrupa(seqs, args.umbral)
        llenos = 0
        detalle = []
        for i, g in enumerate(grupos, 1):
            ok = sum(1 for a in g
                     if blanco in seqs[a] or spacer in seqs[a])
            if ok == len(g):
                llenos += 1
            detalle.append((i, len(g), ok))
            resultados.append({
                "gen": gen, "grupo": i, "secuencias": len(g),
                "con_el_sitio": ok,
                "cobertura": f"{ok / len(g):.3f}",
            })
        tot = sum(d[2] for d in detalle)
        n = sum(d[1] for d in detalle)
        log(f"{gen:<8}{n:>6}{len(grupos):>8}{llenos:>14}/{len(grupos):<3}"
            f"{tot / n * 100:>10.1f} %")
        # Un grupo entero sin el sitio es un punto ciego, por pequeño que sea.
        ciegos = [d for d in detalle if d[2] == 0 and d[1] >= 2]
        for i, tam, _ in ciegos:
            log(f"    AVISO: el grupo {i} ({tam} secuencias) no lleva el sitio")

    path = out / "subtipos.tsv"
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t",
                           fieldnames=["gen", "grupo", "secuencias",
                                       "con_el_sitio", "cobertura"])
        w.writeheader()
        w.writerows(resultados)
    log(f"\nAgrupado por identidad de nucleótidos (Jaccard de {K}-meros "
        f">= {args.umbral}), sin usar la tipificación por clado.")
    log(f"Resultados: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
