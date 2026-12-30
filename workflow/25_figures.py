#!/usr/bin/env python3
"""Figuras del diseño, listas para publicar.

Las cifras del pipeline viven en tablas, y una tabla de 46 filas no deja ver lo
que una figura enseña de una vez: dónde caen los blancos sobre cada locus, qué
parte de cada gen está conservada, o cuánto margen separa a un candidato del
siguiente. Este módulo las dibuja desde los mismos ficheros que el informe cita,
de modo que figura y texto no puedan discrepar.

Cada figura sale en PDF —vectorial, que es lo que pide una revista— y en PNG a
300 ppp. Sin secuencias: ninguna muestra un oligo, solo posiciones y medidas, de
modo que la carpeta sí se versiona.

Criterios de dibujo, por si alguien añade una figura:

  - Nada de texto que el eje ya diga. Una etiqueta por dato, no por adorno.
  - Las etiquetas de valor van dentro de la barra cuando quepan, y el eje se
    extiende para que ninguna se salga del área.
  - Color solo donde distingue algo; el resto en gris. Las paletas se eligen
    para seguir siendo legibles impresas en blanco y negro.
  - Si dos elementos pueden solaparse, se separan con un desplazamiento
    calculado, no a ojo (D55).

    python workflow/25_figures.py [--config RUTA]
"""
from __future__ import annotations

import argparse
import gzip
import sys
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyArrow, Rectangle  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import leer_tsv as leer, load_config, log, repo_root, stage_dir  # noqa: E402

# Colores de nucleótido. Los cuatro de uso común en visores de alineamientos,
# que mucha gente ya tiene aprendidos, y que siguen distinguiéndose impresos en
# gris porque su luminancia es distinta.
# Okabe-Ito, la paleta de referencia para daltonismo en publicación científica.
# Validada con el script de la guía de visualización: pasa banda de luminosidad,
# suelo de croma, separación CVD y visión normal. El único aviso es el contraste
# del naranja sobre blanco, cubierto porque cada celda lleva su letra dentro.
BASES = {"A": "#009E73", "C": "#0072B2", "G": "#E69F00", "T": "#D55E00",
         "-": "#DDDDDD"}

AZUL, GRIS, ROJO, VERDE, CLARO = (
    "#0072B2", "#999999", "#D55E00", "#009E73", "#E8E8E8")
# Convenciones de figura de revista. Los anchos son los de Nature: 89 mm una
# columna, 120 mm una y media, 183 mm el ancho de página. Los cuerpos de letra
# son los que esas guías piden (5-7 pt una vez impresa la figura a su tamaño
# final), y por eso aquí parecen pequeños: una figura con letra de presentación
# se encoge al maquetarla y deja de leerse. 600 dpi por petición (D155).
ANCHO_1COL = 3.50     # 89 mm
ANCHO_15COL = 4.72    # 120 mm
ANCHO_2COL = 7.20     # 183 mm

plt.rcParams.update({
    "figure.dpi": 110,
    "savefig.dpi": 600,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.02,
    "font.size": 7,
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "axes.titlesize": 7.5,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.titlepad": 4.0,
    "axes.labelsize": 7,
    "axes.labelpad": 2.5,
    "axes.linewidth": 0.5,
    "xtick.labelsize": 6.5,
    "ytick.labelsize": 6.5,
    "xtick.major.width": 0.5,
    "ytick.major.width": 0.5,
    "xtick.major.size": 2.5,
    "ytick.major.size": 2.5,
    "xtick.major.pad": 2.0,
    "ytick.major.pad": 2.0,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.18,
    "grid.linewidth": 0.35,
    "lines.linewidth": 1.0,
    "lines.markersize": 3.2,
    "patch.linewidth": 0.5,
    "legend.frameon": False,
    "legend.fontsize": 6.5,
    "legend.handlelength": 1.2,
    "legend.handletextpad": 0.5,
    "legend.columnspacing": 1.0,
    "legend.borderaxespad": 0.3,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "svg.fonttype": "none",
})


def it(g: str) -> str:
    """El nombre de un gen en cursiva, como pide la nomenclatura."""
    return f"$\\it{{{g}}}$"


def guarda(fig, destino: Path, nombre: str, hechas: list, que: str) -> None:
    destino.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(destino / f"{nombre}.{ext}")
    plt.close(fig)
    hechas.append(f"- **{nombre}** — {que}")
    log(f"  {nombre}")


def loci_de_la_referencia(cfg, data: Path) -> dict:
    """Coordenadas de los genes del PaLoc y del CdtLoc en la referencia."""
    ref = cfg["align"]["reference"]
    base = None
    for sub in ("anchors", "chilean", ""):
        cand = data / "01_download" / sub / "ncbi_dataset" / "data" / ref
        if cand.is_dir():
            base = cand
            break
    if base is None:
        return {}
    gff = next((x for x in base.iterdir() if "gff" in x.name), None)
    if gff is None:
        return {}
    quiero = ("tcdR", "tcdB", "tcdE", "tcdA", "tcdC",
              "cdtR", "cdtA", "cdtB", "gluD")
    op = gzip.open if gff.name.endswith(".gz") else open
    genes: dict = {}
    with op(gff, "rt") as fh:
        for linea in fh:
            if linea.startswith("#"):
                continue
            c = linea.split("\t")
            if len(c) < 9 or c[2] != "CDS":
                continue
            for g in quiero:
                if f"gene={g};" in c[8] or c[8].rstrip().endswith(f"gene={g}"):
                    genes.setdefault(g, (int(c[3]), int(c[4]), c[6]))
    return genes


def fig_loci(cfg, data: Path, out: Path, hechas: list, faltan: list) -> None:
    """Los dos loci de toxina, con sus genes y los blancos del panel."""
    genes = loci_de_la_referencia(cfg, data)
    if not genes:
        faltan.append("loci: no se localiza el GFF de la referencia")
        return
    sint = leer(data / "09_report" / "sintesis.tsv")
    ol = leer(data / "07_oligos" / "oligos.tsv")
    # posición del sitio elegido, dentro de su gen
    sitio_en_gen: dict = {}
    for s in [x for x in sint if x["tipo"] == "crRNA"]:
        cr = s["secuencia"].upper().replace("U", "T")
        fila = next((x for x in ol if x["gene"] == s["gen"]
                     and x["spacer_dna"].upper() in cr), None)
        if fila:
            sitio_en_gen[s["gen"]] = int(fila["pos_ref_inicio"])

    loci = [("PaLoc", ["tcdR", "tcdB", "tcdE", "tcdA", "tcdC"], "19.6 kb"),
            ("CdtLoc", ["cdtR", "cdtA", "cdtB"], "6.3 kb")]
    fig, axes = plt.subplots(2, 1, figsize=(ANCHO_2COL, 3.2))
    for ax, (nombre, orden, tam) in zip(axes, loci, strict=True):
        presentes = [g for g in orden if g in genes]
        if not presentes:
            continue
        ini = min(genes[g][0] for g in presentes)
        fin = max(genes[g][1] for g in presentes)
        margen = (fin - ini) * 0.04
        ax.plot([ini - margen, fin + margen], [0, 0], color=GRIS, lw=0.9,
                zorder=1)
        for g in presentes:
            a, b, hebra = genes[g]
            en_panel = g in sitio_en_gen
            color = AZUL if en_panel else CLARO
            punta = min((b - a) * 0.3, (fin - ini) * 0.012)
            x0, dx = (a, b - a - punta) if hebra == "+" else (b, -(b - a - punta))
            ax.add_patch(FancyArrow(
                x0, 0, dx, 0, width=0.42, head_width=0.42,
                head_length=punta, length_includes_head=True,
                facecolor=color, edgecolor="white", linewidth=0.6, zorder=2))
            ax.text((a + b) / 2, -0.52, it(g), ha="center", va="top",
                    fontsize=8, color="black" if en_panel else "#6b7075")
            if en_panel:
                # el blanco, marcado sobre el gen
                x = a + sitio_en_gen[g] if hebra == "+" else b - sitio_en_gen[g]
                ax.plot([x], [0.46], marker="v", markersize=5.5, color=ROJO,
                        zorder=4, clip_on=False)
        ax.set_xlim(ini - margen, fin + margen)
        ax.set_ylim(-1.0, 0.95)
        ax.set_yticks([])
        ax.set_title(f"{nombre} · {tam}", loc="left", pad=3)
        ax.spines["left"].set_visible(False)
        ax.grid(False)
        ax.ticklabel_format(style="plain", axis="x")
        ax.set_xlabel("position in the R20291 genome (nt)", labelpad=1)
    axes[0].plot([], [], marker="v", color=ROJO, linestyle="none",
                 label="panel target")
    axes[0].add_patch(Rectangle((0, 0), 0, 0, facecolor=AZUL,
                                label="gene in the panel"))
    axes[0].add_patch(Rectangle((0, 0), 0, 0, facecolor=CLARO,
                                label="locus gene, not used"))
    axes[0].legend(loc="upper right", ncol=3, bbox_to_anchor=(1.0, 1.55))
    fig.tight_layout(h_pad=1.6)
    guarda(fig, out, "fig2_toxin_loci", hechas,
           "the two toxin loci with their genes to scale and each channel's "
           "target. Shows what the panel covers in each locus and what it "
           "leaves out")


def fig_cepas(data: Path, out: Path, hechas: list, faltan: list) -> None:
    cepas = leer(data / "24_strain_metadata" / "cepas.tsv")
    if not cepas:
        faltan.append("cepas: falta `24_strain_metadata/cepas.tsv`")
        return
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(ANCHO_2COL, 2.6),
                                 gridspec_kw={"width_ratios": [1, 1.15]})
    paises = Counter(c["pais"].split(":")[0].strip() for c in cepas if c["pais"])
    top = paises.most_common(8)
    resto = sum(paises.values()) - sum(v for _, v in top)
    etq = [k for k, _ in top] + ([f"other ({len(paises) - 8})"] if resto else [])
    val = [v for _, v in top] + ([resto] if resto else [])
    y = np.arange(len(etq))
    colores = [ROJO if k == "Chile" else AZUL for k in etq]
    a1.barh(y, val, color=colores, height=0.68)
    a1.set_yticks(y)
    a1.set_yticklabels(etq)
    a1.invert_yaxis()
    a1.set_xlim(0, max(val) * 1.18)
    for i, v in enumerate(val):
        a1.text(v + max(val) * 0.015, i, str(v), va="center", fontsize=7.5)
    a1.set_xticks([])
    a1.grid(False)
    a1.spines["bottom"].set_visible(False)
    a1.set_title("a · origin", loc="left")

    anios = sorted(int(c["fecha_de_coleccion"][:4]) for c in cepas
                   if c["fecha_de_coleccion"][:4].isdigit())
    if anios:
        # Recorta la cola antigua: hay aislados de 1935 que estiran el eje y
        # dejan el grueso de los datos apelotonado en el margen derecho.
        corte = int(np.percentile(anios, 2))
        vis = [a for a in anios if a >= corte]
        a2.hist(vis, bins=range(corte, max(vis) + 2, 2), color=AZUL,
                edgecolor="white", linewidth=0.5)
        a2.set_xlabel("collection year")
        a2.set_ylabel("assemblies")
        a2.grid(axis="x", visible=False)
        a2.set_title("b · when they were isolated", loc="left")
        fuera = len(anios) - len(vis)
        if fuera:
            a2.text(0.98, 0.95, f"{fuera} earlier than {corte}",
                    transform=a2.transAxes, ha="right", va="top", fontsize=7,
                    color="#6b7075")
    fig.suptitle(f"Design set · {len(cepas)} assemblies", x=0.005, y=1.04,
                 ha="left", fontsize=10, weight="bold")
    fig.tight_layout(w_pad=2.0)
    guarda(fig, out, "fig1_strain_set", hechas,
           "where the strains come from and when they were isolated; Chile in "
           "red, the project's target population")


def fig_mapa_candidatos(data: Path, out: Path, hechas: list,
                        faltan: list) -> None:
    ol = leer(data / "07_oligos" / "oligos.tsv")
    sint = leer(data / "09_report" / "sintesis.tsv")
    if not ol:
        faltan.append("mapa: falta `07_oligos/oligos.tsv`")
        return
    panel_genes = {r["gen"] for r in sint} if sint else set()
    genes = sorted({r["gene"] for r in ol
                    if not panel_genes or r["gene"] in panel_genes})
    largos = {}
    for g in genes:
        f = data / "03_cds" / f"{g}.fasta"
        if not f.is_file():
            continue
        trozos: list = []
        for linea in f.read_text().splitlines():
            if linea.startswith(">"):
                if trozos:
                    break
                continue
            trozos.append(linea.strip())
        if trozos:
            largos[g] = len("".join(trozos))

    fig, ax = plt.subplots(figsize=(ANCHO_2COL, 0.40 * len(genes) + 0.85))
    for i, g in enumerate(genes):
        L = largos.get(g, 0)
        if L:
            ax.add_patch(Rectangle((0, i - 0.17), L, 0.34, facecolor=CLARO,
                                   edgecolor="none"))
            ax.text(L + 90, i, f"{L/1000:.1f} kb", va="center", fontsize=7,
                    color="#6b7075")
        for r in [x for x in ol if x["gene"] == g]:
            try:
                ax.plot([int(r["pos_ref_inicio"])], [i], marker="|",
                        markersize=8, color=GRIS, markeredgewidth=1.0)
            except (ValueError, KeyError):
                continue
        elegido = next((x for x in sint if x["gen"] == g
                        and x["tipo"] == "crRNA"), None)
        if elegido:
            cr = elegido["secuencia"].upper().replace("U", "T")
            fila = next((x for x in ol if x["gene"] == g
                         and x["spacer_dna"].upper() in cr), None)
            if fila:
                ax.plot([int(fila["pos_ref_inicio"])], [i], marker="v",
                        markersize=6, color=ROJO, zorder=3)
    ax.set_yticks(range(len(genes)))
    ax.set_yticklabels([it(g) for g in genes])
    ax.invert_yaxis()
    ax.set_xlabel("position in the CDS (nt)")
    ax.set_xlim(-150, max(largos.values(), default=1000) * 1.1)
    ax.grid(axis="y", visible=False)
    ax.plot([], [], marker="|", color=GRIS, linestyle="none",
            label="candidate evaluated")
    ax.plot([], [], marker="v", color=ROJO, linestyle="none",
            label="in the panel")
    ax.legend(loc="lower right", ncol=2)
    ax.set_title("Where each candidate falls on its gene", loc="left")
    fig.tight_layout()
    guarda(fig, out, "fig3_target_map", hechas,
           "where every candidate falls along its gene, with the panel's one "
           "highlighted and each gene's length annotated")


def fig_cobertura_margen(cfg, data: Path, out: Path, hechas: list,
                         faltan: list) -> None:
    esp = leer(data / "08_specificity" / "specificity.tsv")
    ol = leer(data / "07_oligos" / "oligos.tsv")
    if not (esp and ol):
        faltan.append("cobertura/margen: falta `08_specificity/specificity.tsv`")
        return
    cob = {(r["gene"], r["rango"]): r for r in ol}
    minm = int(cfg["report"]["min_margen_spacer"])
    fig, ax = plt.subplots(figsize=(ANCHO_15COL, 3.3))
    vistos: Counter = Counter()
    for r in esp:
        k = (r["gene"], r["rango"])
        if k not in cob:
            continue
        try:
            n, tot = (int(x) for x in cob[k]["cobertura_0mm"].split("/"))
            m = int(r["spacer_min_desajustes"])
        except (ValueError, KeyError):
            continue
        x = 100.0 * n / tot
        # Muchos candidatos caen en el mismo punto (cobertura 100 %, margen
        # entero). Se separan con un desplazamiento creciente para que no se
        # tapen unos a otros, en vez de confiar en la transparencia.
        clave = (round(x, 1), m)
        vistos[clave] += 1
        # En abanico a los dos lados y no en fila hacia un lado: con ocho
        # candidatos en cobertura 100 % y el mismo margen entero, un paso de
        # 0,55 % los dejaba encimados y la nube se salía del eje por la
        # izquierda. Alternando el signo ocupan la mitad de ancho y ninguno
        # tapa a otro (D155).
        k = vistos[clave] - 1
        dx = ((k + 1) // 2) * 1.15 * (1 if k % 2 else -1)
        riesgo = r["veredicto"] == "RIESGO"
        ax.scatter(x + dx, m, s=18,
                   color=ROJO if riesgo else (GRIS if m < minm else AZUL),
                   alpha=0.92, edgecolor="white", linewidth=0.4, zorder=3)
    ax.axhspan(-0.4, minm - 0.5, color=ROJO, alpha=0.05, lw=0)
    ax.axhline(minm - 0.5, color=ROJO, linestyle="--", linewidth=0.9)
    ax.set_xlabel("coverage in the design set (%)")
    ax.set_ylabel("specificity margin (mismatches)")
    ax.set_ylim(-0.6, None)
    ax.set_title("Coverage and specificity do not go together", loc="left",
                 pad=16)
    ax.scatter([], [], color=AZUL, label="eligible", s=18)
    ax.scatter([], [], color=GRIS, label=f"margin < {minm}", s=18)
    ax.scatter([], [], color=ROJO, label="false-positive risk", s=18)
    # Arriba y fuera del marco: dentro pisaba los candidatos de margen bajo,
    # que son justo los que la figura quiere que se vean.
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.02), ncol=3,
              borderaxespad=0)
    fig.tight_layout()
    guarda(fig, out, "fig4_coverage_vs_specificity", hechas,
           "every candidate placed by coverage and by margin. Points sharing a "
           "position are spread horizontally so none hides another, so a dot "
           "slightly past 100 % is that spread and not a value. The red band is "
           "what the panel discards: there are designs with perfect coverage "
           "at margin zero, so the two cannot be traded against each other")


def fig_plegado(data: Path, out: Path, hechas: list, faltan: list) -> None:
    fold = leer(data / "13_folding" / "folding.tsv")
    if not fold:
        faltan.append("plegado: falta `13_folding/folding.tsv`")
        return
    fig, ax = plt.subplots(figsize=(ANCHO_15COL, 3.1))
    vistos: Counter = Counter()
    for r in fold:
        try:
            h = float(r["horquilla_conservada"]) * 100
            s = float(r["spacer_libre"]) * 100
        except (ValueError, KeyError):
            continue
        clave = (round(h), round(s))
        vistos[clave] += 1
        dy = (vistos[clave] - 1) * 1.1
        ok = r["veredicto"] == "ok"
        ax.scatter(h, s + dy, s=24, color=AZUL if ok else GRIS, alpha=0.9,
                   edgecolor="white", linewidth=0.5, zorder=3)
    ax.axvspan(99, 101, color=VERDE, alpha=0.07, lw=0)
    ax.set_xlim(None, 103)
    ax.set_xlabel("repeat hairpin conserved (%)")
    ax.set_ylabel("spacer free (%)")
    ax.set_title("Folding of every candidate crRNA", loc="left")
    ax.text(100, ax.get_ylim()[0] + 2, "hairpin\nintact", ha="center",
            fontsize=7, color=VERDE)
    ax.scatter([], [], color=AZUL, label="no warnings", s=24)
    ax.scatter([], [], color=GRIS, label="with warnings", s=24)
    ax.legend(loc="lower left")
    fig.tight_layout()
    guarda(fig, out, "fig5_crrna_folding", hechas,
           "the hairpin the enzyme recognises against the available spacer; "
           "points away from the green band are guides that may not load")


def fig_candidatos(cfg, data: Path, out: Path, hechas: list,
                   faltan: list) -> None:
    esp = leer(data / "08_specificity" / "specificity.tsv")
    if not esp:
        faltan.append("candidatos: falta `08_specificity/specificity.tsv`")
        return
    minm = int(cfg["report"]["min_margen_spacer"])
    genes = sorted({r["gene"] for r in esp})
    aptos, riesgo, bajo = [], [], []
    for g in genes:
        c = [r for r in esp if r["gene"] == g]
        ri = sum(1 for r in c if r["veredicto"] == "RIESGO")
        ba = sum(1 for r in c if r["veredicto"] != "RIESGO"
                 and 0 <= int(r["spacer_min_desajustes"] or -1) < minm)
        riesgo.append(ri)
        bajo.append(ba)
        aptos.append(len(c) - ri - ba)
    fig, ax = plt.subplots(figsize=(ANCHO_15COL, 2.8))
    x = np.arange(len(genes))
    ax.bar(x, aptos, color=AZUL, label="eligible", width=0.6)
    ax.bar(x, bajo, bottom=aptos, color=GRIS, label=f"margin < {minm}",
           width=0.6)
    ax.bar(x, riesgo, bottom=[a + b for a, b in zip(aptos, bajo, strict=True)],
           color=ROJO, label="false-positive risk", width=0.6)
    for i, n in enumerate(aptos):
        if n:
            ax.text(i, n / 2, str(n), ha="center", va="center", fontsize=8,
                    color="white", weight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels([it(g) for g in genes])
    ax.set_ylabel("ADAPT candidates")
    ax.grid(axis="x", visible=False)
    ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.22))
    ax.set_title("How many candidates survive the filters", loc="left")
    fig.tight_layout()
    guarda(fig, out, "fig7_candidates_per_gene", hechas,
           "how many designs each gene starts from and which filter the rest "
           "fall to. Explains why some genes have ten alternatives and "
           "others three")


def fig_snps(cfg, data: Path, out: Path, hechas: list,
             faltan: list) -> None:
    """Dónde están los polimorfismos de cada gen, y dónde no."""
    sint = leer(data / "09_report" / "sintesis.tsv")
    ol = leer(data / "07_oligos" / "oligos.tsv")
    genes = sorted({r["gen"] for r in sint})
    datos = []
    for g in genes:
        filas = [r for r in leer(data / "04_align" / f"{g}.conservation.tsv")
                 if r.get("pos_ref", "").strip().isdigit()]
        if not filas:
            continue
        pos = np.array([int(r["pos_ref"]) for r in filas])
        ent = np.array([float(r["entropia_bits"] or 0) for r in filas])
        poli = pos[ent > 0]
        elegido = next((x for x in sint if x["gen"] == g
                        and x["tipo"] == "crRNA"), None)
        sitio = amplicon = None
        if elegido:
            cr = elegido["secuencia"].upper().replace("U", "T")
            fila = next((x for x in ol if x["gene"] == g
                         and x["spacer_dna"].upper() in cr), None)
            if fila:
                largo_g = int(cfg["design"]["guide_length"])
                sitio = (int(fila["pos_ref_inicio"]),
                         int(fila["pos_ref_inicio"]) + largo_g)
                amplicon = (int(fila["amplicon_ref_inicio"]),
                            int(fila["amplicon_ref_fin"]))
        datos.append((g, pos.max(), poli, pos, sitio, amplicon))
    if not datos:
        faltan.append("SNPs: faltan los `04_align/*.conservation.tsv`")
        return

    fig, axes = plt.subplots(len(datos), 1,
                             figsize=(ANCHO_2COL, 0.78 * len(datos) + 0.70))
    axes = np.atleast_1d(axes)
    for ax, (g, largo, poli, pos, sitio, amplicon) in zip(
            axes, datos, strict=True):
        # Densidad de polimorfismos en ventanas de 100 nt: el rasgueado de
        # posiciones sueltas no deja ver dónde se acumulan, que es lo que
        # importa para elegir dónde poner un blanco.
        paso = 100
        bordes = np.arange(0, largo + paso, paso)
        dens, _ = np.histogram(poli, bins=bordes)
        alto = max(dens.max(), 1)
        ax.bar(bordes[:-1], dens, width=paso * 0.92, align="edge",
               color=AZUL, linewidth=0)
        # El amplicón y el sitio van en una pista bajo el eje, no encima de las
        # barras. Superpuestos tapaban la densidad justo donde más importa — en
        # el blanco elegido — y el verde traslúcido sobre el azul daba un
        # turquesa que no significa nada: un lector cuenta tres colores donde
        # hay dos cosas (D163).
        pista, hueco = alto * 0.13, alto * 0.05
        if amplicon:
            ax.add_patch(Rectangle(
                (amplicon[0], -hueco - pista), amplicon[1] - amplicon[0],
                pista, facecolor=VERDE, linewidth=0, clip_on=False))
        if sitio:
            ax.add_patch(Rectangle(
                (sitio[0], -hueco - pista), sitio[1] - sitio[0], pista,
                facecolor=ROJO, linewidth=0, clip_on=False, zorder=4))
        pct = 100.0 * len(poli) / len(pos)
        # Arriba y con sitio de sobra: a media altura se cruzaba con las barras.
        ax.text(0.008, 0.90, f"{it(g)}  ·  {pct:.0f} % polymorphic",
                transform=ax.transAxes, fontsize=8, va="center")
        ax.set_xlim(0, largo)
        ax.set_ylim(-hueco - pista, alto * 1.30)
        ax.set_yticks([0, int(alto)])
        ax.spines["bottom"].set_position(("data", 0))
        # Cinco marcas en vez de tres: con tres no se lee dónde cae el blanco.
        marcas = [int(round(largo * f / 4)) for f in range(5)]
        ax.set_xticks(marcas)
        ax.grid(axis="x", visible=False)
        # Las cifras del eje pasan por debajo de la pista: con el pad de
        # siempre caían justo encima de ella.
        ax.tick_params(axis="x", pad=9)
    axes[-1].set_xlabel("position in the CDS (nt)", labelpad=3)
    fig.supylabel("polymorphic sites per 100 nt", x=0.005, fontsize=8.5)
    axes[0].set_title("Where the variation sits in each gene", loc="left",
                      pad=13)
    axes[0].add_patch(Rectangle((0, 0), 0, 0, facecolor=ROJO,
                                label="crRNA site"))
    axes[0].add_patch(Rectangle((0, 0), 0, 0, facecolor=VERDE,
                                label="RT-RPA amplicon"))
    axes[0].legend(loc="lower right", ncol=2, bbox_to_anchor=(1.0, 1.0))
    fig.tight_layout(h_pad=0.75)
    guarda(fig, out, "fig6_variation_per_gene", hechas,
           "polymorphic sites per 100 nt along each gene, with the crRNA site "
           "marked. The targets sit in the quiet stretches, and tcdB's "
           "variation is spread rather than clustered — which is why it has "
           "fewest eligible candidates")


def fig_haplotipos(cfg, data: Path, out: Path, hechas: list,
                   faltan: list) -> None:
    """Los haplotipos de cada sitio, con la base coloreada donde hay variación.

    Solo se colorean las posiciones donde los haplotipos difieren entre sí
    —una o dos por gen—, que es lo único que la figura tiene que enseñar: el
    resto del sitio es idéntico en todos los aislados, y el gris uniforme lo
    dice mejor que 28 celdas de colores. La secuencia completa de cada oligo
    está publicada en docs/panel/ (D57, D61).
    """
    LARGO = int(cfg["design"]["guide_length"])
    sint = leer(data / "09_report" / "sintesis.tsv")
    ol = leer(data / "07_oligos" / "oligos.tsv")
    paneles = []
    for g in sorted({r["gen"] for r in sint}):
        elegido = next((x for x in sint if x["gen"] == g
                        and x["tipo"] == "crRNA"), None)
        if not elegido:
            continue
        cr = elegido["secuencia"].upper().replace("U", "T")
        fila = next((x for x in ol if x["gene"] == g
                     and x["spacer_dna"].upper() in cr), None)
        f_aln = data / "04_align" / f"{g}.aln.fasta"
        if not (fila and f_aln.is_file()):
            continue
        a_col = {}
        for r in leer(data / "04_align" / f"{g}.conservation.tsv"):
            if r.get("pos_ref", "").strip().isdigit():
                a_col[int(r["pos_ref"])] = int(r["col"]) - 1
        ini = a_col.get(int(fila["pos_ref_inicio"]))
        if ini is None:
            continue
        seqs, buf = [], []
        for linea in f_aln.read_text().splitlines():
            if linea.startswith(">"):
                if buf:
                    seqs.append("".join(buf))
                    buf = []
            else:
                buf.append(linea.strip())
        if buf:
            seqs.append("".join(buf))
        sitios = [s_[ini:ini + LARGO].upper() for s_ in seqs
                  if len(s_) >= ini + LARGO]
        if not sitios:
            continue
        cuenta = Counter(sitios)
        haps = cuenta.most_common()
        # posiciones en que los haplotipos difieren entre sí
        var = [j for j in range(LARGO)
               if len({h[j] for h, _ in haps}) > 1]
        paneles.append((g, haps, var, len(sitios)))
    if not paneles:
        faltan.append("haplotipos: faltan los alineamientos o el panel")
        return

    filas_tot = sum(len(h) for _, h, _, _ in paneles)
    fig, ax = plt.subplots(figsize=(ANCHO_2COL, 0.26 * filas_tot + 1.15))
    y = 0
    etiquetas, posiciones = [], []
    for g, haps, var, n_tot in paneles:
        for sitio, n in haps:
            for j in range(LARGO):
                # Gris para todo lo conservado; color de base solo donde los
                # haplotipos se separan.
                col = BASES.get(sitio[j], "#999") if j in var else "#e8eaed"
                ax.add_patch(Rectangle((j, y - 0.42), 1, 0.84, facecolor=col,
                                       edgecolor="white", linewidth=0.25))
                if j in var:
                    ax.text(j + 0.5, y, sitio[j], ha="center", va="center",
                            fontsize=6.5, color="white", weight="bold")
            ax.text(LARGO + 0.5, y, f"{n} / {n_tot}", va="center", fontsize=7.2,
                    color="#4a4f54")
            etiquetas.append(it(g) if n == haps[0][1] else "")
            posiciones.append(y)
            y += 1
        y += 0.55
    ax.set_xlim(-0.3, 33)
    ax.set_ylim(y - 0.6, -0.9)
    ax.set_yticks(posiciones)
    ax.set_yticklabels(etiquetas)
    ax.set_xticks([0.5, 13.5, 27.5])
    ax.set_xticklabels(["1", str(LARGO // 2), str(LARGO)])
    ax.set_xlabel(f"position within the {LARGO} nt crRNA site")
    ax.grid(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_visible(False)
    ax.tick_params(length=0)
    ax.set_title("Haplotypes of each chosen site", loc="left", pad=16)
    for base in "ACGT":
        ax.add_patch(Rectangle((0, 0), 0, 0, facecolor=BASES[base], label=base))
    ax.add_patch(Rectangle((0, 0), 0, 0, facecolor="#e8eaed",
                           label="identical in every isolate"))
    ax.legend(loc="lower right", ncol=5, bbox_to_anchor=(1.0, 1.0))
    fig.tight_layout()
    guarda(fig, out, "fig8_site_haplotypes", hechas,
           "every haplotype of each chosen site, with the number of isolates "
           "carrying it. Four of the six sites have a single haplotype across "
           "the whole set. Only the positions where haplotypes differ carry a "
           "nucleotide colour: the rest is identical everywhere, and uniform "
           "grey says that better than 28 coloured cells would")


def fig_dominios(data: Path, out: Path, hechas: list, faltan: list) -> None:
    """Los dominios de cada proteína, con los candidatos sobre ellos."""
    dom = leer(data / "26_domains" / "dominios.tsv")
    if not dom:
        faltan.append("dominios: ejecuta el módulo 26 (consulta UniProt)")
        return
    sint = leer(data / "09_report" / "sintesis.tsv")
    ol = leer(data / "07_oligos" / "oligos.tsv")
    # Solo las regiones funcionales: los dominios de familia (GT44, Peptidase)
    # se solapan con ellas y dibujarlos duplicaría la misma barra.
    regiones: dict = {}
    for r in dom:
        if r["tipo"] != "Region":
            continue
        regiones.setdefault(r["gen"], []).append(r)
    genes = [g for g in sorted(regiones) if regiones[g]]
    if not genes:
        faltan.append("dominios: UniProt no anota regiones para estos genes")
        return

    # Una paleta por posición en la proteína, no por nombre: así el mismo
    # dominio sale del mismo color en tcdA y en tcdB, que es lo que permite
    # compararlos de un vistazo.
    paleta = ["#0072B2", "#009E73", "#E69F00", "#D55E00", "#CC79A7", "#56B4E9"]
    fig, axes = plt.subplots(len(genes), 1,
                             figsize=(ANCHO_2COL, 0.84 * len(genes) + 0.8))
    axes = np.atleast_1d(axes)
    for ax, g in zip(axes, genes, strict=True):
        regs = sorted(regiones[g], key=lambda r: int(r["nt_inicio"]))
        largo = max(int(r["largo_aa"]) for r in regs) * 3
        ax.add_patch(Rectangle((0, -0.17), largo, 0.34, facecolor="#f0f2f4",
                               edgecolor="none"))
        for i, r in enumerate(regs):
            a, b = int(r["nt_inicio"]), int(r["nt_fin"])
            ax.add_patch(Rectangle((a, -0.26), b - a, 0.52,
                                   facecolor=paleta[i % len(paleta)],
                                   edgecolor="white", linewidth=0.7))
            # Nombres cortos: la caja de un dominio no da para la frase entera
            # de UniProt, y recortarla por longitud deja cosas como
            # «Receptor-binding (CROP».
            nombre = (r["descripcion"].replace(" region", "")
                      .replace("Receptor-binding (CROPS)", "CROPS repeats")
                      .replace("Four-helical bundle", "4-helix")
                      .replace("Glucosyltransferase", "Glucosyltransf."))
            if (b - a) / largo > 0.12:
                ax.text((a + b) / 2, 0, nombre, ha="center", va="center",
                        fontsize=6.6, color="white", weight="bold")
            else:
                ax.text((a + b) / 2, -0.42, nombre, ha="center", va="top",
                        fontsize=6.2, color="#4a4f54")
        # los candidatos, y el del panel aparte
        elegido = next((x for x in sint if x["gen"] == g
                        and x["tipo"] == "crRNA"), None)
        nt_panel = None
        if elegido:
            cr = elegido["secuencia"].upper().replace("U", "T")
            fila = next((x for x in ol if x["gene"] == g
                         and x["spacer_dna"].upper() in cr), None)
            if fila:
                nt_panel = int(fila["pos_ref_inicio"])
        for r in [x for x in ol if x["gene"] == g]:
            try:
                nt = int(r["pos_ref_inicio"])
            except (ValueError, KeyError):
                continue
            if nt != nt_panel:
                ax.plot([nt], [0.42], marker="|", markersize=6, color=GRIS,
                        markeredgewidth=1.0, clip_on=False)
        if nt_panel is not None:
            ax.plot([nt_panel], [0.46], marker="v", markersize=6.5, color=ROJO,
                    clip_on=False, zorder=5)
        ax.set_xlim(-largo * 0.01, largo * 1.01)
        ax.set_ylim(-0.75, 0.62)
        ax.set_yticks([])
        ax.set_ylabel(it(g), rotation=0, ha="right", va="center", labelpad=8,
                      fontsize=9)
        ax.grid(False)
        ax.spines["left"].set_visible(False)
        ax.set_xticks([0, largo // 2, largo])
        ax.tick_params(axis="x", pad=1.5, labelsize=7)
    axes[-1].set_xlabel("position in the CDS (nt)", labelpad=2)
    axes[0].set_title("Functional domains, and where the targets fall",
                      loc="left", pad=14)
    axes[0].plot([], [], marker="|", color=GRIS, linestyle="none",
                 label="candidate")
    axes[0].plot([], [], marker="v", color=ROJO, linestyle="none",
                 label="panel target")
    axes[0].legend(loc="lower right", ncol=2, bbox_to_anchor=(1.0, 1.0))
    fig.tight_layout(h_pad=0.8)
    guarda(fig, out, "fig9_protein_domains", hechas,
           "UniProt's annotated regions for each protein, with every candidate "
           "and the panel's target on them. *tcdB*'s target sits in the CROPS "
           "repeats, the most variable part of the gene, which is why that "
           "channel has the lowest coverage")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=None)
    args = ap.parse_args()
    cfg = load_config(args.config)
    data = stage_dir(cfg, "")
    out = repo_root() / "docs" / "figures"
    hechas: list = []
    faltan: list = []
    # Las figuras están versionadas, así que no se borran hasta saber que hay
    # con qué rehacerlas: sin esta comprobación, ejecutar el módulo en un clon
    # recién hecho dejaba la carpeta vacía y las figuras publicadas marcadas
    # como borradas en git (D55).
    if not (data / "07_oligos" / "oligos.tsv").is_file():
        log("faltan los datos del pipeline: no se toca docs/figures/")
        log("ejecuta antes los módulos 01 a 09")
        return 0
    # Solo las suyas. Cuando se escribió esto las nueve de este módulo eran las
    # únicas del directorio; ahora los módulos 43, 44 y 45 dejan ahí las suyas, y
    # un `glob("*.p*")` se las llevaba por delante: fig0 desapareció del
    # repositorio en una corrida, y fig10 a fig12 no llegaron a entrar. Un módulo
    # limpia lo que produce, nunca el directorio entero (D159).
    MIAS = ("fig1_strain_set", "fig2_toxin_loci", "fig3_target_map",
            "fig4_coverage_vs_specificity", "fig5_crrna_folding",
            "fig6_variation_per_gene", "fig7_candidates_per_gene",
            "fig8_site_haplotypes", "fig9_protein_domains")
    if out.exists():
        for nombre in MIAS:
            for ext in ("pdf", "png"):
                f = out / f"{nombre}.{ext}"
                if f.is_file():
                    f.unlink()
    log("figuras:")

    fig_cepas(data, out, hechas, faltan)
    fig_loci(cfg, data, out, hechas, faltan)
    fig_mapa_candidatos(data, out, hechas, faltan)
    fig_cobertura_margen(cfg, data, out, hechas, faltan)
    fig_plegado(data, out, hechas, faltan)
    fig_candidatos(cfg, data, out, hechas, faltan)
    fig_snps(cfg, data, out, hechas, faltan)
    fig_haplotipos(cfg, data, out, hechas, faltan)
    fig_dominios(data, out, hechas, faltan)

    L = ["# Figures", "",
         "Generated by `workflow/25_figures.py` from the same files the reports "
         "cite, so that figure and text cannot disagree. Each one in PDF "
         "(vector) and PNG at 300 dpi.", "",
         "None shows sequences: only positions and measurements. That is why "
         "this folder is versioned, unlike `sequences/` (D01, D55).", ""]
    L += sorted(hechas)
    if faltan:
        L += ["", "## Not generated", ""] + [f"- {x}" for x in faltan]
    L.append("")
    out.mkdir(parents=True, exist_ok=True)
    (out / "README.md").write_text("\n".join(L) + "\n")
    log(f"\n{len(hechas)} figuras en {out}")
    if faltan:
        log(f"{len(faltan)} no generadas; el README de la carpeta dice por qué")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
