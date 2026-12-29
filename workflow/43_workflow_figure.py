#!/usr/bin/env python3
"""La figura del flujo de trabajo, en calidad de publicación.

Un diagrama de las siete etapas del pipeline con los módulos de cada una, las
comprobaciones que aplica y las cifras que salen de la corrida, leídas de los
ficheros y no escritas aquí: una figura con cifras fijadas envejece igual que un
informe con cifras fijadas (D73, D121, D149).

Sigue las convenciones del módulo 25: fuentes incrustadas como texto en el PDF
(`pdf.fonttype 42`), 300 dpi en el PNG, sin color decorativo. El color solo
distingue las etapas de validación de las de diseño, porque esa distinción es el
argumento de la figura.

    python3 workflow/43_workflow_figure.py
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load_config, log, stage_dir  # noqa: E402

plt.rcParams.update({
    "figure.dpi": 110,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.04,
    "font.size": 7.6,
    "font.family": "sans-serif",
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})

# Gris para diseño, azul apagado para validación: la figura argumenta que cada
# diseño pasa por varias validaciones independientes, así que esa es la única
# distinción que merece color.
C_DIS = "#e8e8e8"
C_VAL = "#d6e4ef"
C_OUT = "#dfe9dc"
C_BORDE = "#4a4a4a"


def cifra(path: Path, fn, default: str = "—") -> str:
    """Una cifra leída de un fichero, o un guion si no está."""
    try:
        if not path.is_file():
            return default
        with path.open() as fh:
            return fn(list(csv.DictReader(fh, delimiter="\t"))) or default
    except Exception:
        return default


def recoge(data: Path) -> Dict[str, str]:
    """Las cifras que la figura muestra, de los ficheros de la corrida."""
    c: Dict[str, str] = {}
    c["genomas"] = cifra(
        data / "01_download" / "calidad.tsv",
        lambda r: str(len(r)))
    c["candidatos"] = cifra(
        data / "07_oligos" / "oligos.tsv",
        lambda r: str(len(r)))
    c["exclusion"] = str(len(
        load_config().get("specificity", {}).get("exclusion_species", [])) or "—")
    c["holdout"] = cifra(
        data / "14_holdout" / "holdout.tsv",
        lambda r: (r[0].get("ensamblados") or "") if r else "")
    c["escala"] = cifra(
        data / "17_refseq_scale" / "cobertura.tsv",
        lambda r: max((x.get("genomas_con_el_gen", "0") for x in r),
                      key=lambda v: int(v or 0)) if r else "")
    c["atb"] = cifra(
        data / "38_atb_scale" / "cobertura_atb.tsv",
        lambda r: (r[0].get("medidos") or "") if r else "")
    # Del catálogo publicado, no de sintesis.tsv: el módulo 28 añade los tres
    # oligos del control de 16S al publicar, así que la figura decía 24 donde el
    # fichero que se encarga tiene 27 (D154).
    docs = Path(load_config().get("paths", {}).get("docs", "docs"))
    c["oligos"] = cifra(
        docs / "panel" / "oligos.tsv",
        lambda r: str(len(r)))
    if c["oligos"] == "—":
        c["oligos"] = cifra(data / "09_report" / "sintesis.tsv",
                            lambda r: str(len(r)))
    c["pseudo"] = cifra(
        data / "42_annotated_pseudogenes" / "pseudogenes_anotados.tsv",
        lambda r: str(len({x.get("ensamblado") for x in r})) if r else "0")
    return c


ETAPAS: List[Tuple[str, str, List[str], str]] = [
    ("Genomes",
     "01 download · 02 typing · 03 CDS · 04 align",
     ["{genomas} assemblies, quality-filtered and clade-typed"], C_DIS),
    ("Design",
     "05 accessibility · 06 ADAPT · 07 primers",
     ["{candidatos} candidate designs: crRNA + RT-RPA primer pair"], C_DIS),
    ("Specificity, outward",
     "08 exclusion · 15 16S catalogue · 18 in-silico amplicons",
     ["{exclusion} exclusion species · 27,657 type-strain 16S sequences"], C_VAL),
    ("Specificity, inward",
     "19 paralogues · 41 site prevalence · 42 annotated pseudogenes",
     ["probe vs its own gene's prevalence; pseudogenes in {pseudo} assemblies"],
     C_VAL),
    ("Scale",
     "14 holdout · 16 subtypes · 17 RefSeq · 38 AllTheBacteria",
     ["{holdout} held out · {escala} RefSeq · {atb} AllTheBacteria"], C_VAL),
    ("Physical checks",
     "13 crRNA folding · 34 panel dimers · 35 crRNA interference · 40 transcript",
     ["hairpin of the direct repeat, dimers at assay concentration"], C_VAL),
    ("Panel",
     "09 selection · 21 cocktails · 10 RT027 discriminant · 11 16S control",
     ["{oligos} oligos published with per-oligo verdicts (28)"], C_OUT),
]


def main() -> int:
    cfg = load_config()
    data = stage_dir(cfg, "")
    out = Path(cfg.get("paths", {}).get("docs", "docs")) / "figures"
    out.mkdir(parents=True, exist_ok=True)

    c = recoge(data)
    log("Figura del flujo de trabajo\n")
    log("  cifras leídas de la corrida:")
    for k, v in c.items():
        log(f"    {k:<12} {v}")

    n = len(ETAPAS)
    fig, ax = plt.subplots(figsize=(6.5, 0.78 * n + 0.34))
    ax.set_xlim(0, 9.0)
    ax.set_ylim(-0.42, n)
    ax.axis("off")

    for i, (titulo, modulos, lineas, color) in enumerate(ETAPAS):
        y = n - 1 - i
        caja = FancyBboxPatch(
            (0.10, y + 0.12), 8.80, 0.72,
            boxstyle="round,pad=0.015,rounding_size=0.04",
            linewidth=0.7, edgecolor=C_BORDE, facecolor=color, zorder=2)
        ax.add_patch(caja)
        ax.text(0.30, y + 0.63, titulo, fontsize=8.4, fontweight="bold",
                va="center", zorder=3)
        ax.text(0.30, y + 0.42, modulos, fontsize=6.9, va="center",
                color="#333333", zorder=3, family="monospace")
        texto = " · ".join(lineas).format(**c)
        ax.text(0.30, y + 0.23, texto, fontsize=7.0, va="center",
                color="#1a1a1a", style="italic", zorder=3)
        if i < n - 1:
            ax.add_patch(FancyArrowPatch(
                (4.5, y + 0.12), (4.5, y - 0.04),
                arrowstyle="-|>", mutation_scale=7,
                linewidth=0.8, color=C_BORDE, zorder=4))

    ax.text(4.5, -0.26,
            "Each design passes outward and inward specificity, three "
            "independent scales, and physical checks before publication.",
            ha="center", va="center", fontsize=6.9, color="#444444")

    for ext in ("pdf", "png"):
        fig.savefig(out / f"fig0_workflow.{ext}")
    plt.close(fig)
    log(f"\n  escrito {out / 'fig0_workflow.pdf'} y .png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
