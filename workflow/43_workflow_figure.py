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
    "savefig.dpi": 600,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.05,
    "font.size": 7,
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "svg.fonttype": "none",
})

ANCHO_2COL = 7.20   # 183 mm, el ancho de página de Nature

# Gris para diseño, azul apagado para validación: la figura argumenta que cada
# diseño pasa por varias validaciones independientes, así que esa es la única
# distinción que merece color.
# Okabe-Ito en dos registros: una barra saturada al borde izquierdo que
# identifica la etapa y un relleno muy claro del mismo tono que no compite con
# el texto. Validada con el script de la guía; el contraste del texto va sobre
# el relleno claro, no sobre la barra.
C_BARRA = {"dis": "#999999", "val": "#0072B2", "out": "#009E73"}
C_FONDO = {"dis": "#F2F2F2", "val": "#EAF2F8", "out": "#E8F4EF"}
C_TEXTO = "#1A1A1A"
C_SUAVE = "#5A5A5A"
C_BORDE = "#C8C8C8"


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
    # Solo las filas de gen, sin ":". El fichero guarda también una fila por
    # candidato y conserva las claves de corridas anteriores (D48), así que el
    # máximo sobre todas podía devolver la cifra de una medición vieja: el
    # módulo 17 informaba de 3.132 y esta figura decía 3.205, leyendo el mismo
    # fichero (D160).
    c["escala"] = cifra(
        data / "17_refseq_scale" / "cobertura.tsv",
        lambda r: max((x.get("genomas_con_el_gen", "0") for x in r
                       if ":" not in (x.get("gen") or "")),
                      key=lambda v: int(v or 0), default="") if r else "")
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
    c["matriz"] = cifra(
        data / "34_panel_dimers" / "dimeros.tsv",
        lambda r: str(len({x.get("oligo_a") for x in r}
                          | {x.get("oligo_b") for x in r})) if r else "")
    c["pseudo"] = cifra(
        data / "42_annotated_pseudogenes" / "pseudogenes_anotados.tsv",
        lambda r: str(len({x.get("ensamblado") for x in r})) if r else "0")
    return c


# Cada etapa: título, módulos, la línea de detalle, el color, y la cifra que
# resume la etapa con su unidad, que va destacada a la derecha. Sin eso la banda
# quedaba medio vacía y la figura decía menos de lo que sabe.
ETAPAS: List[Tuple[str, str, List[str], str, str, str]] = [
    ("Genomes",
     "01 download · 02 typing · 03 CDS · 04 align",
     ["quality-filtered, clade-typed, 10 target genes extracted"], "dis",
     "{genomas}", "assemblies"),
    ("Design",
     "05 accessibility · 06 ADAPT · 07 primers",
     ["each one a crRNA with its own RT-RPA primer pair"], "dis",
     "{candidatos}", "designs"),
    ("Specificity, outward",
     "08 exclusion · 15 16S catalogue · 18 in-silico amplicons",
     ["exclusion species, plus 27,657 type-strain 16S sequences"], "val",
     "{exclusion}", "species"),
    ("Specificity, inward",
     "19 paralogues · 41 site prevalence · 42 annotated pseudogenes",
     ["a probe may not exceed its own gene's prevalence (D132)"], "val",
     "{pseudo}", "assemblies"),
    ("Scale",
     "14 holdout · 16 subtypes · 17 RefSeq · 38 AllTheBacteria",
     ["{holdout} held out · {escala} RefSeq · AllTheBacteria"], "val",
     "{atb}", "genomes"),
    ("Physical checks",
     "13 crRNA folding · 34 panel dimers · 35 crRNA interference · 40 transcript",
     ["repeat hairpin, dimers at assay concentration, seed accessibility"],
     "val", "{matriz}", "oligos paired"),
    ("Panel",
     "09 selection · 21 cocktails · 10 RT027 discriminant · 11 16S control",
     ["published with a per-oligo verdict by module 28"], "out",
     "{oligos}", "oligos"),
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
    # Una banda por etapa, con barra de color al borde izquierdo y numeración
    # grande a la izquierda del todo. La flecha va entre bandas, estrecha, para
    # que la lectura caiga por el texto y no por el adorno.
    fig, ax = plt.subplots(figsize=(ANCHO_2COL, 0.70 * n + 0.42))
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.46, n)
    ax.axis("off")

    X0, X1 = 0.52, 9.88     # extremos de la banda
    ALTO = 0.60             # alto de la banda, deja 0.10 de aire entre bandas

    for i, (titulo, modulos, lineas, clave, cifra_s, unidad) in enumerate(ETAPAS):
        y = n - 1 - i
        yb = y + 0.16

        # el número de etapa, fuera de la banda, como ancla de lectura
        ax.text(0.20, yb + ALTO / 2, f"{i + 1}", fontsize=10.5,
                fontweight="bold", color=C_BARRA[clave], ha="center",
                va="center", zorder=5)

        ax.add_patch(FancyBboxPatch(
            (X0, yb), X1 - X0, ALTO,
            boxstyle="round,pad=0.004,rounding_size=0.05",
            linewidth=0.5, edgecolor=C_BORDE, facecolor=C_FONDO[clave],
            zorder=2))
        # barra de identidad al borde izquierdo
        ax.add_patch(FancyBboxPatch(
            (X0, yb), 0.07, ALTO,
            boxstyle="round,pad=0.004,rounding_size=0.03",
            linewidth=0, facecolor=C_BARRA[clave], zorder=3))

        ax.text(X0 + 0.22, yb + ALTO - 0.15, titulo, fontsize=7.8,
                fontweight="bold", color=C_TEXTO, va="center", zorder=4)
        ax.text(X0 + 0.22, yb + ALTO - 0.33, modulos, fontsize=6.2,
                color=C_SUAVE, va="center", zorder=4, family="monospace")
        texto = " · ".join(lineas).format(**c)
        ax.text(X0 + 0.22, yb + ALTO - 0.49, texto, fontsize=6.6,
                color=C_TEXTO, va="center", zorder=4, style="italic")

        # la cifra de la etapa, a la derecha, donde la banda quedaba vacía
        val = cifra_s.format(**c)
        # Cifra y unidad apiladas y alineadas a la derecha. En una sola línea
        # hay que saber cuánto mide cada una, y estimar el ancho de un texto por
        # el número de letras falla: con la unidad a la derecha y la cifra
        # apoyada en una estimación, las dos se montaban. Apiladas no pueden
        # colisionar, y la unidad larga tampoco se sale del borde.
        ax.text(X1 - 0.22, yb + ALTO - 0.20, val, fontsize=12.5,
                fontweight="bold", color=C_BARRA[clave], ha="right",
                va="center", zorder=4)
        ax.text(X1 - 0.22, yb + ALTO - 0.42, unidad, fontsize=6.0,
                color=C_SUAVE, ha="right", va="center", zorder=4)

        if i < n - 1:
            # centrada entre las dos bandas, no pegada a la barra de color,
            # donde parecía la cola de la barra y no una flecha
            ax.add_patch(FancyArrowPatch(
                ((X0 + X1) / 2, yb - 0.012), ((X0 + X1) / 2, yb - 0.088),
                arrowstyle="-|>", mutation_scale=6,
                linewidth=0.9, color="#B0B0B0", zorder=4))

    ax.text(X0, -0.30,
            "Every design passes outward and inward specificity, three "
            "independent scales and physical checks before publication.",
            ha="left", va="center", fontsize=6.3, color=C_SUAVE)

    for ext in ("pdf", "png"):
        fig.savefig(out / f"fig0_workflow.{ext}")
    plt.close(fig)
    log(f"\n  escrito {out / 'fig0_workflow.pdf'} y .png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
