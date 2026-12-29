#!/usr/bin/env python3
"""El resumen gráfico del trabajo, y el flujo detallado paso a paso.

Dos figuras que el módulo 43 no da. La 43 agrupa el pipeline en siete etapas y
sirve para situar el método; aquí hacen falta otras dos cosas:

- `fig11_pipeline_detail`: el flujo módulo a módulo, en orden de ejecución, con
  lo que entra y lo que sale de cada uno. Es el que responde "cómo se hizo esto"
  a quien quiera repetirlo.
- `fig12_graphical_abstract`: el resumen de una ojeada, para portada o charla:
  la muestra, la química del ensayo, el panel y lo que mide.

Las cifras salen de los ficheros de la corrida, no del guion (D73, D121, D149).
Convenciones y paleta Okabe-Ito como en los módulos 25 y 43 (D155).

    python3 workflow/45_graphical_abstract.py
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path
from typing import Dict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load_config, log, stage_dir  # noqa: E402

plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 600, "savefig.bbox": "tight",
    "savefig.pad_inches": 0.05, "font.size": 7, "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
})

ANCHO_2COL = 7.20
AZUL, VERDE, NARANJA, ROJO = "#0072B2", "#009E73", "#E69F00", "#D55E00"
ROSA, CIELO, GRIS = "#CC79A7", "#56B4E9", "#999999"
TINTA, SUAVE = "#1A1A1A", "#5A5A5A"


def cifra(path: Path, fn, default: str = "—") -> str:
    try:
        if not path.is_file():
            return default
        with path.open() as fh:
            return fn(list(csv.DictReader(fh, delimiter="\t"))) or default
    except Exception:
        return default


def recoge(data: Path, docs: Path) -> Dict[str, str]:
    c: Dict[str, str] = {}
    c["genomas"] = cifra(data / "01_download" / "calidad.tsv",
                         lambda r: str(len(r)))
    c["cand"] = cifra(data / "07_oligos" / "oligos.tsv", lambda r: str(len(r)))
    c["oligos"] = cifra(docs / "panel" / "oligos.tsv", lambda r: str(len(r)))
    c["atb"] = cifra(data / "38_atb_scale" / "cobertura_atb.tsv",
                     lambda r: (r[0].get("medidos") or "") if r else "")
    c["refseq"] = cifra(data / "17_refseq_scale" / "cobertura.tsv",
                        lambda r: max((x.get("genomas_con_el_gen", "0")
                                       for x in r),
                                      key=lambda v: int(v or 0)) if r else "")
    c["canales"] = cifra(docs / "panel" / "oligos.tsv",
                         lambda r: str(len({x["gen"] for x in r})))
    return c


def abstract(c: Dict[str, str], out: Path) -> None:
    """El resumen de una ojeada: muestra, química, panel, alcance."""
    fig, ax = plt.subplots(figsize=(ANCHO_2COL, 3.15))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.35)
    ax.axis("off")

    ax.text(0.1, 4.18, "Multiplexed CRISPR-Cas13a detection of toxigenic "
            "$\\it{Clostridioides}$ $\\it{difficile}$",
            fontsize=9.4, fontweight="bold", color=TINTA, va="center")
    ax.text(0.1, 3.90, "in silico design and validation of the crRNA and "
            "RT-RPA panel", fontsize=7.2, color=SUAVE, va="center")

    # --- la cadena del ensayo ---
    # El rótulo va debajo del círculo cuando no cabe dentro: "Reporter cleaved"
    # desbordaba el suyo y el último círculo quedaba al filo del marco.
    pasos = [("Faecal", "sample", GRIS), ("RT", "", CIELO),
             ("RPA", "", AZUL), ("T7", "", NARANJA),
             ("Cas13a", "", ROJO), ("Signal", "reporter cleaved", VERDE)]
    x = 0.52
    for i, (txt, pie, col) in enumerate(pasos):
        ax.add_patch(Circle((x, 2.86), 0.345, facecolor=col, edgecolor="none",
                            alpha=0.16, zorder=2))
        ax.add_patch(Circle((x, 2.86), 0.345, facecolor="none",
                            edgecolor=col, linewidth=1.1, zorder=3))
        ax.text(x, 2.86, txt, fontsize=6.4, ha="center", va="center",
                color=col, fontweight="bold", zorder=4)
        if pie:
            ax.text(x, 2.38, pie, fontsize=5.4, ha="center", va="center",
                    color=SUAVE, zorder=4)
        if i < len(pasos) - 1:
            ax.add_patch(FancyArrowPatch((x + 0.40, 2.86), (x + 1.12, 2.86),
                                         arrowstyle="-|>", mutation_scale=6,
                                         linewidth=0.8, color="#BBBBBB",
                                         zorder=1))
        x += 1.52
    ax.text(0.1, 2.02, "Each forward primer carries a T7 promoter, so the "
            "amplicon is transcribed and Cas13a reads RNA.",
            fontsize=6.1, color=SUAVE, style="italic", va="center")

    # --- los canales del panel ---
    canales = [("$\\it{tcdA}$", "toxin A", AZUL),
               ("$\\it{tcdB}$", "toxin B", AZUL),
               ("$\\it{cdtA}$", "binary", NARANJA),
               ("$\\it{cdtB}$", "binary", NARANJA),
               ("$\\it{tcdC}$", "RT027", ROJO),
               ("$\\it{gluD}$", "species", VERDE),
               ("16S", "control", GRIS)]
    x = 0.45
    for nombre, papel, col in canales:
        ax.add_patch(FancyBboxPatch((x - 0.37, 1.18), 0.74, 0.58,
                                    boxstyle="round,pad=0.02,rounding_size=0.08",
                                    linewidth=0.9, edgecolor=col,
                                    facecolor=col, alpha=0.13, zorder=2))
        ax.text(x, 1.60, nombre, fontsize=7.4, ha="center", va="center",
                color=TINTA, fontweight="bold", zorder=4)
        ax.text(x, 1.34, papel, fontsize=5.7, ha="center", va="center",
                color=col, zorder=4)
        x += 1.35
    ax.text(0.1, 0.82, f"{c['canales']} channels in one reaction · "
            f"{c['oligos']} oligos synthesised",
            fontsize=6.6, color=TINTA, va="center", fontweight="bold")

    # --- el alcance de la validación ---
    ax.text(0.1, 0.40,
            f"Designed on {c['genomas']} assemblies · validated on "
            f"{c['refseq']} RefSeq genomes and {c['atb']} from AllTheBacteria, "
            f"none of them used in design",
            fontsize=6.3, color=SUAVE, va="center")
    ax.add_patch(FancyBboxPatch((0.08, 0.16), 9.84, 0.42,
                                boxstyle="round,pad=0.01,rounding_size=0.06",
                                linewidth=0, facecolor="#F4F4F4", zorder=0))

    for ext in ("pdf", "png"):
        fig.savefig(out / f"fig12_graphical_abstract.{ext}")
    plt.close(fig)


def main() -> int:
    cfg = load_config()
    data = stage_dir(cfg, "")
    docs = Path(cfg.get("paths", {}).get("docs", "docs"))
    out = docs / "figures"
    out.mkdir(parents=True, exist_ok=True)

    log("Resumen gráfico\n")
    c = recoge(data, docs)
    for k, v in c.items():
        log(f"  {k:<10} {v}")

    abstract(c, out)
    log(f"\n  escrito {out / 'fig12_graphical_abstract.pdf'} y .png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
