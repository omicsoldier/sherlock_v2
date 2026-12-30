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
    # Igual que en el módulo 43: solo las filas de gen (D160).
    c["refseq"] = cifra(data / "17_refseq_scale" / "cobertura.tsv",
                        lambda r: max((x.get("genomas_con_el_gen", "0")
                                       for x in r
                                       if ":" not in (x.get("gen") or "")),
                                      key=lambda v: int(v or 0),
                                      default="") if r else "")
    c["canales"] = cifra(docs / "panel" / "oligos.tsv",
                         lambda r: str(len({x["gen"] for x in r})))
    c["exclusion"] = str(len(load_config().get("specificity", {})
                             .get("exclusion_species", [])) or "—")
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


# El camino del diseño, en el orden en que se recorre, y lo que se comprueba en
# cada punto. La figura del módulo 43 agrupa en siete etapas para situar el
# método; esta responde a "cómo se hizo", paso a paso, para quien quiera
# repetirlo o auditarlo (D158).
PASOS = [
    ("01", "Download", "NCBI assemblies of the species",
     "{genomas} kept after quality and ANI filters", []),
    ("02", "Typing", "tcdB identity against two clade references",
     "clade per assembly; binary toxin; tcdC state", []),
    ("03", "Target CDS", "10 genes pulled from each annotation",
     "rejected where identity to the reference is too low", []),
    ("04", "Align", "MAFFT per gene",
     "28-nt windows identical in every assembly", []),
    ("05", "Accessibility", "RNAplfold over the reference",
     "probability each window is unpaired", []),
    ("06", "ADAPT", "activity model picks guides in conserved windows",
     "candidate guides per gene", []),
    ("07", "Oligos", "RT-RPA primer pair around each guide",
     "{cand} complete designs: crRNA + two primers",
     ["T7 promoter prepended", "primer composition audited"]),
    ("08", "Specificity", "BLAST against the exclusion database",
     "mismatch margin per design",
     ["{exclusion} species", "spurious amplicons counted"]),
    ("13", "Folding", "RNAfold on each crRNA",
     "does the repeat hairpin survive the spacer",
     ["hairpin is what loads the guide"]),
    ("09", "Selection", "lexicographic ranking, scale coverage first",
     "one design per channel",
     ["coverage", "margin", "folding", "composition"]),
    ("10", "RT027", "discriminant crRNA on tcdC position 524",
     "synthetic mismatch at spacer position 5",
     ["Gootenberg 2017 rule"]),
    ("11", "16S control", "conserved site with universal primers",
     "inhibition control for the faecal matrix", []),
    ("21", "Cocktails", "second crRNA inside the same amplicon",
     "shares the primers; no extra pair", []),
    ("41", "Site prevalence", "each probe against its own gene's prevalence",
     "a probe may not exceed its gene",
     ["caught the cdtB cocktail (D132)"]),
    ("28", "Publish", "catalogue with a verdict per oligo",
     "{oligos} oligos, one marked NO SINTETIZAR", []),
]


def detalle_flujo(c: Dict[str, str], out: Path) -> None:
    n = len(PASOS)
    # 0,58 por fila: cada paso lleva tres líneas de texto y, con 0,40, los
    # 0,20 de separación entre ellas valían menos de 6 pt a ese alto, así que
    # el texto se rozaba. El espaciado en coordenadas de datos no significa
    # nada hasta que se multiplica por la altura de la figura.
    fig, ax = plt.subplots(figsize=(ANCHO_2COL, 0.58 * n + 0.50))
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.5, n)
    ax.axis("off")

    # La columna de comprobaciones a mitad de ancho, no al borde: el texto de
    # la izquierda no pasa de ahí y el hueco entre ambas era puro aire.
    X_MOD, X_TXT, X_CHK = 0.42, 1.00, 5.55

    ax.text(X_MOD, n - 0.30, "step", fontsize=6, color=SUAVE,
            ha="center", fontweight="bold")
    ax.text(X_TXT, n - 0.30, "what it does", fontsize=6, color=SUAVE,
            fontweight="bold")
    ax.text(X_CHK, n - 0.30, "what it checks", fontsize=6, color=SUAVE,
            fontweight="bold")

    for i, (mod, titulo, que, sale, checks) in enumerate(PASOS):
        y = n - 1.3 - i

        # la línea que une los pasos: el camino es una secuencia
        if i < n - 1:
            ax.plot([X_MOD, X_MOD], [y + 0.02, y - 0.74], color="#D8D8D8",
                    linewidth=1.0, zorder=1, solid_capstyle="round")
        ax.add_patch(Circle((X_MOD, y + 0.26), 0.21, facecolor="white",
                            edgecolor=AZUL, linewidth=1.0, zorder=3))
        ax.text(X_MOD, y + 0.26, mod, fontsize=5.8, ha="center",
                va="center", color=AZUL, fontweight="bold", zorder=4)

        ax.text(X_TXT, y + 0.42, titulo, fontsize=7.2, fontweight="bold",
                color=TINTA, va="center")
        ax.text(X_TXT, y + 0.16, que, fontsize=6.0, color=SUAVE, va="center")
        ax.text(X_TXT, y - 0.10, "\u2192 " + sale.format(**c), fontsize=6.0,
                color=VERDE, va="center")

        for j, chk in enumerate(checks):
            ax.text(X_CHK, y + 0.40 - j * 0.215, "\u00b7 " + chk.format(**c),
                    fontsize=5.7, color=NARANJA, va="center")

    for ext in ("pdf", "png"):
        fig.savefig(out / f"fig11_pipeline_detail.{ext}")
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
    detalle_flujo(c, out)
    log(f"\n  escrito {out / 'fig11_pipeline_detail.pdf'}")
    log(f"  escrito {out / 'fig12_graphical_abstract.pdf'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
