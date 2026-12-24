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
import csv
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
from common import load_config, log, repo_root, stage_dir  # noqa: E402

AZUL, GRIS, ROJO, VERDE, CLARO = (
    "#2b5d8a", "#9aa0a6", "#b3412c", "#3f7a4e", "#dfe3e8")
plt.rcParams.update({
    "figure.dpi": 110,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.03,
    "font.size": 8.5,
    "axes.titlesize": 9.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 8.5,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.2,
    "grid.linewidth": 0.5,
    "legend.frameon": False,
    "legend.fontsize": 7.5,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})


def leer(p: Path) -> list:
    if not p.is_file():
        return []
    with open(p, newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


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
    fig, axes = plt.subplots(2, 1, figsize=(7.1, 3.4))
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


def fig_conservacion_perfil(cfg, data: Path, out: Path, hechas: list,
                            faltan: list) -> None:
    """Conservación a lo largo de cada gen, con el amplicón y el sitio."""
    sint = leer(data / "09_report" / "sintesis.tsv")
    ol = leer(data / "07_oligos" / "oligos.tsv")
    genes = sorted({r["gen"] for r in sint})
    perfiles = []
    for g in genes:
        f = data / "04_align" / f"{g}.conservation.tsv"
        if not f.is_file():
            continue
        filas = leer(f)
        if not filas:
            continue
        # Las columnas que son hueco en la referencia no tienen posición: se
        # saltan, porque el eje es la coordenada del CDS y no la del
        # alineamiento.
        utiles = [r for r in filas if r.get("pos_ref", "").strip().isdigit()]
        if not utiles:
            continue
        pos = np.array([int(r["pos_ref"]) for r in utiles])
        frac = np.array([float(r["frac_mayoritaria"] or 0) for r in utiles])
        elegido = next((x for x in sint if x["gen"] == g
                        and x["tipo"] == "crRNA"), None)
        tramo = None
        if elegido:
            cr = elegido["secuencia"].upper().replace("U", "T")
            fila = next((x for x in ol if x["gene"] == g
                         and x["spacer_dna"].upper() in cr), None)
            if fila:
                tramo = (int(fila["amplicon_ref_inicio"]),
                         int(fila["amplicon_ref_fin"]),
                         int(fila["pos_ref_inicio"]))
        perfiles.append((g, pos, frac, tramo))
    if not perfiles:
        faltan.append("perfil: faltan los `04_align/*.conservation.tsv`")
        return

    # Un eje x por panel, con su propia escala y sus propias marcas. Los genes
    # miden de 0,7 a 8,1 kb, de modo que etiquetar solo el eje de abajo daba a
    # entender que todos comparten rango: tcdB parecía medir lo mismo que tcdC
    # (D55).
    fig, axes = plt.subplots(len(perfiles), 1,
                             figsize=(6.9, 0.98 * len(perfiles) + 0.5))
    axes = np.atleast_1d(axes)
    suelo = min(
        float(np.convolve(f, np.ones(30) / 30, mode="valid").min())
        for _, _, f, _ in perfiles)
    suelo = max(0.5, np.floor(suelo * 20) / 20)
    for ax, (g, pos, frac, tramo) in zip(axes, perfiles, strict=True):
        # media móvil de 30 nt: la conservación base a base es demasiado
        # ruidosa para verse, y lo que importa es dónde hay tramos conservados
        k = 30
        suave = np.convolve(frac, np.ones(k) / k, mode="same")
        ax.fill_between(pos, suelo, suave, color="#eef1f4", lw=0)
        ax.plot(pos, suave, color=AZUL, lw=0.75)
        if tramo:
            a, b, sitio = tramo
            ax.axvspan(a, b, color=VERDE, alpha=0.2, lw=0)
            ax.plot([sitio], [1.0], marker="v", markersize=5, color=ROJO,
                    clip_on=False, zorder=5)
        ax.set_ylim(suelo, 1.0)
        ax.set_yticks([suelo, 1.0])
        ax.set_yticklabels([f"{suelo:.2f}", "1"])
        ax.set_xlim(0, pos.max())
        ax.set_xticks([0, pos.max() // 2, pos.max()])
        ax.text(0.008, 0.08, f"{it(g)}  ·  {pos.max()/1000:.1f} kb",
                transform=ax.transAxes, fontsize=8, ha="left", va="bottom")
        ax.grid(axis="x", visible=False)
        ax.tick_params(axis="x", pad=1.5)
    axes[-1].set_xlabel("position in the CDS (nt)", labelpad=2)
    fig.supylabel("majority base (fraction of isolates)", x=0.005, fontsize=8.5)
    axes[0].set_title("Conservation along each gene", loc="left", pad=14)
    axes[0].plot([], [], marker="v", color=ROJO, linestyle="none",
                 label="crRNA site")
    axes[0].add_patch(Rectangle((0, 0), 0, 0, facecolor=VERDE, alpha=0.3,
                                label="RT-RPA amplicon"))
    axes[0].legend(loc="lower right", ncol=2, bbox_to_anchor=(1.0, 1.0))
    fig.tight_layout(h_pad=0.55)
    guarda(fig, out, "fig3_conservation_profile", hechas,
           "conservation along each gene, with the amplicon shaded and the "
           "crRNA site marked. Shows that the targets sit on conserved "
           "plateaus rather than anywhere")


def fig_cepas(data: Path, out: Path, hechas: list, faltan: list) -> None:
    cepas = leer(data / "24_strain_metadata" / "cepas.tsv")
    if not cepas:
        faltan.append("cepas: falta `24_strain_metadata/cepas.tsv`")
        return
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.1, 2.7),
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

    fig, ax = plt.subplots(figsize=(7.1, 0.46 * len(genes) + 1.0))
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
    guarda(fig, out, "fig4_target_map", hechas,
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
    fig, ax = plt.subplots(figsize=(5.3, 3.5))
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
        dx = (vistos[clave] - 1) * 0.55
        riesgo = r["veredicto"] == "RIESGO"
        ax.scatter(x - dx, m, s=24,
                   color=ROJO if riesgo else (GRIS if m < minm else AZUL),
                   alpha=0.9, edgecolor="white", linewidth=0.5, zorder=3)
    ax.axhspan(-0.4, minm - 0.5, color=ROJO, alpha=0.05, lw=0)
    ax.axhline(minm - 0.5, color=ROJO, linestyle="--", linewidth=0.9)
    ax.set_xlabel("coverage in the design set (%)")
    ax.set_ylabel("specificity margin (mismatches)")
    ax.set_ylim(-0.6, None)
    ax.set_title("Coverage and specificity do not go together", loc="left")
    ax.scatter([], [], color=AZUL, label="eligible", s=24)
    ax.scatter([], [], color=GRIS, label=f"margin < {minm}", s=24)
    ax.scatter([], [], color=ROJO, label="false-positive risk", s=24)
    ax.legend(loc="lower left", ncol=1)
    fig.tight_layout()
    guarda(fig, out, "fig5_coverage_vs_specificity", hechas,
           "every candidate placed by coverage and by margin. The red band is "
           "what the panel discards: there are designs with perfect coverage "
           "at margin zero, so the two cannot be traded against each other")


def fig_escala(data: Path, out: Path, hechas: list, faltan: list) -> None:
    sint = leer(data / "09_report" / "sintesis.tsv")
    en_panel = {r["gen"] for r in sint}
    esc = [r for r in leer(data / "17_refseq_scale" / "cobertura.tsv")
           if ":" not in r["gen"] and (not en_panel or r["gen"] in en_panel)]
    if not esc:
        faltan.append("escala: falta `17_refseq_scale/cobertura.tsv`")
        return
    d = sorted(esc, key=lambda r: float(r["cobertura_pct"]))
    fig, ax = plt.subplots(figsize=(5.6, 2.8))
    y = np.arange(len(d))
    vals = [float(r["cobertura_pct"]) for r in d]
    ax.barh(y, vals, color=AZUL, height=0.6)
    ax.set_yticks(y)
    ax.set_yticklabels([it(r["gen"]) for r in d])
    # Las etiquetas van DENTRO de la barra: fuera se salían del área y había
    # que estirar el eje hasta dejar las barras aplastadas contra el margen.
    for i, r in enumerate(d):
        ax.text(95.15, i, f"{float(r['cobertura_pct']):.2f} %",
                va="center", ha="left", fontsize=7.5, color="white",
                weight="bold")
        ax.text(vals[i] - 0.06, i,
                f"{r['sitio_intacto']}/{r['genomas_con_el_gen']}",
                va="center", ha="right", fontsize=7, color="white")
    ax.set_xlim(95, 100)
    ax.set_xlabel("genomes with the site intact (%)")
    ax.grid(axis="y", visible=False)
    ax.set_title("Coverage over 3,134 unseen RefSeq genomes", loc="left")
    fig.tight_layout()
    guarda(fig, out, "fig6_coverage_at_scale", hechas,
           "panel coverage measured outside the design set, which is the "
           "defensible figure")


def fig_plegado(data: Path, out: Path, hechas: list, faltan: list) -> None:
    fold = leer(data / "13_folding" / "folding.tsv")
    if not fold:
        faltan.append("plegado: falta `13_folding/folding.tsv`")
        return
    fig, ax = plt.subplots(figsize=(5.3, 3.3))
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
    guarda(fig, out, "fig7_crrna_folding", hechas,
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
    fig, ax = plt.subplots(figsize=(5.6, 2.9))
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
    guarda(fig, out, "fig8_candidates_per_gene", hechas,
           "how many designs each gene starts from and which filter the rest "
           "fall to. Explains why some genes have ten alternatives and "
           "others three")


def fig_snps(data: Path, out: Path, hechas: list, faltan: list) -> None:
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
        sitio = None
        if elegido:
            cr = elegido["secuencia"].upper().replace("U", "T")
            fila = next((x for x in ol if x["gene"] == g
                         and x["spacer_dna"].upper() in cr), None)
            if fila:
                sitio = (int(fila["pos_ref_inicio"]),
                         int(fila["pos_ref_inicio"]) + 28)
        datos.append((g, pos.max(), poli, ent, pos, sitio))
    if not datos:
        faltan.append("SNPs: faltan los `04_align/*.conservation.tsv`")
        return

    fig, axes = plt.subplots(len(datos), 1,
                             figsize=(6.9, 0.78 * len(datos) + 0.7))
    axes = np.atleast_1d(axes)
    for ax, (g, largo, poli, ent, pos, sitio) in zip(axes, datos, strict=True):
        # Densidad de polimorfismos en ventanas de 100 nt: el rasgueado de
        # posiciones sueltas no deja ver dónde se acumulan, que es lo que
        # importa para elegir dónde poner un blanco.
        paso = 100
        bordes = np.arange(0, largo + paso, paso)
        dens, _ = np.histogram(poli, bins=bordes)
        ax.bar(bordes[:-1], dens, width=paso * 0.92, align="edge",
               color=AZUL, linewidth=0)
        if sitio:
            ax.axvspan(sitio[0], sitio[1], color=ROJO, alpha=0.75, lw=0,
                       zorder=3)
        pct = 100.0 * len(poli) / len(pos)
        ax.text(0.008, 0.62, f"{it(g)}  ·  {pct:.0f} % polymorphic",
                transform=ax.transAxes, fontsize=8, va="center")
        ax.set_xlim(0, largo)
        ax.set_ylim(0, max(dens.max(), 1) * 1.05)
        ax.set_yticks([0, int(dens.max())])
        ax.set_xticks([0, largo // 2, largo])
        ax.grid(axis="x", visible=False)
        ax.tick_params(axis="x", pad=1.5)
    axes[-1].set_xlabel("position in the CDS (nt)", labelpad=2)
    fig.supylabel("polymorphic sites per 100 nt", x=0.005, fontsize=8.5)
    axes[0].set_title("Where the variation sits in each gene", loc="left",
                      pad=13)
    axes[0].add_patch(Rectangle((0, 0), 0, 0, facecolor=ROJO, alpha=0.75,
                                label="crRNA site"))
    axes[0].legend(loc="lower right", bbox_to_anchor=(1.0, 1.0))
    fig.tight_layout(h_pad=0.45)
    guarda(fig, out, "fig9_polymorphism_density", hechas,
           "polymorphic sites per 100 nt along each gene, with the crRNA site "
           "marked. The targets sit in the quiet stretches, and tcdB's "
           "variation is spread rather than clustered — which is why it has "
           "fewest eligible candidates")


def fig_alineamiento(data: Path, out: Path, hechas: list, faltan: list) -> None:
    """El alineamiento alrededor del sitio elegido, aislado a aislado."""
    sint = leer(data / "09_report" / "sintesis.tsv")
    ol = leer(data / "07_oligos" / "oligos.tsv")
    genes = sorted({r["gen"] for r in sint})
    paneles = []
    for g in genes:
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
        # el alineamiento, en bruto
        seqs, nombre, buf = [], None, []
        for linea in f_aln.read_text().splitlines():
            if linea.startswith(">"):
                if nombre is not None:
                    seqs.append("".join(buf))
                nombre, buf = linea, []
            else:
                buf.append(linea.strip())
        if nombre is not None:
            seqs.append("".join(buf))
        if not seqs:
            continue
        # La posición del sitio es una coordenada de la REFERENCIA, y el
        # alineamiento lleva huecos: usarla para cortar columnas desplazaba el
        # recuadro y pintaba como variable un sitio que no lo es. El fichero de
        # conservación trae las dos coordenadas, así que se traduce una en otra
        # (D56).
        a_col = {}
        for r in leer(data / "04_align" / f"{g}.conservation.tsv"):
            if r.get("pos_ref", "").strip().isdigit():
                a_col[int(r["pos_ref"])] = int(r["col"]) - 1
        ini_ref = int(fila["pos_ref_inicio"])
        ini = a_col.get(ini_ref)
        if ini is None:
            continue
        fin = a_col.get(ini_ref + 27, ini + 27) + 1
        flanco = 35
        a, b = max(0, ini - flanco), min(len(seqs[0]), fin + flanco)
        ref = seqs[0][a:b].upper()
        m = np.zeros((len(seqs), b - a), dtype=np.int8)
        for i, s_ in enumerate(seqs):
            tramo = s_[a:b].upper()
            for j, (x, y) in enumerate(zip(tramo, ref, strict=False)):
                m[i, j] = 0 if x == y else (2 if x == "-" else 1)
        paneles.append((g, m, ini - a, fin - ini))
    if not paneles:
        faltan.append("alineamiento: faltan los `04_align/*.aln.fasta`")
        return

    fig, axes = plt.subplots(len(paneles), 1,
                             figsize=(6.9, 0.95 * len(paneles) + 0.75))
    axes = np.atleast_1d(axes)
    cmap = matplotlib.colors.ListedColormap(["#eef1f4", ROJO, "#c9ced4"])
    for ax, (g, m, off, ancho) in zip(axes, paneles, strict=True):
        ax.imshow(m, aspect="auto", cmap=cmap, vmin=0, vmax=2,
                  interpolation="nearest")
        ax.add_patch(Rectangle((off - 0.5, -0.5), ancho, m.shape[0],
                               fill=False, edgecolor=AZUL, linewidth=1.3,
                               zorder=4))
        ax.set_yticks([])
        ax.set_xticks([])
        ax.set_ylabel(it(g), rotation=0, ha="right", va="center", labelpad=6,
                      fontsize=8.5)
        ax.text(1.004, 0.5, f"n={m.shape[0]}", transform=ax.transAxes,
                fontsize=7, va="center", color="#6b7075")
        ax.grid(False)
        for lado in ("left", "bottom"):
            ax.spines[lado].set_visible(False)
    axes[-1].set_xlabel("alignment window: the crRNA site and 35 nt either side",
                        labelpad=4)
    axes[0].set_title("Every isolate across the chosen site", loc="left",
                      pad=13)
    axes[0].add_patch(Rectangle((0, 0), 0, 0, facecolor=ROJO,
                                label="differs from the reference"))
    axes[0].add_patch(Rectangle((0, 0), 0, 0, fill=False, edgecolor=AZUL,
                                label="crRNA site (28 nt)"))
    axes[0].legend(loc="lower right", ncol=2, bbox_to_anchor=(1.0, 1.0))
    fig.tight_layout(h_pad=0.5)
    guarda(fig, out, "fig10_alignment_at_the_site", hechas,
           "every isolate across the chosen site and its flanks: each row is "
           "an isolate, red marks a base differing from the reference. The "
           "boxed 28 nt are almost clean, while the flanks are not — which is "
           "the whole point of choosing that window")


def fig_exclusion(data: Path, out: Path, hechas: list, faltan: list) -> None:
    """Qué especie de exclusión queda más cerca de cada canal."""
    esp = leer(data / "08_specificity" / "specificity.tsv")
    sint = leer(data / "09_report" / "sintesis.tsv")
    ol = leer(data / "07_oligos" / "oligos.tsv")
    if not esp:
        faltan.append("exclusión: falta `08_specificity/specificity.tsv`")
        return
    filas = []
    for s_ in [x for x in sint if x["tipo"] == "crRNA"]:
        g = s_["gen"]
        cr = s_["secuencia"].upper().replace("U", "T")
        fila = next((x for x in ol if x["gene"] == g
                     and x["spacer_dna"].upper() in cr), None)
        if not fila:
            continue
        e = next((x for x in esp if x["gene"] == g
                  and x["rango"] == fila["rango"]), None)
        if not e:
            continue
        try:
            m = int(e["spacer_min_desajustes"])
        except (ValueError, KeyError):
            continue
        # El módulo 08 solo nombra especies cuando el spacer se les acerca: por
        # encima de cierto margen la lista viene vacía, y escribir «—» ahí
        # sugiere un dato que falta cuando lo que pasa es que no hay vecino
        # próximo que nombrar (D56).
        especie = (e.get("spacer_especies") or "").split(";")[0].strip()
        especie = especie.replace("_", " ")[:32]
        filas.append((g, m, especie))
    if not filas:
        faltan.append("exclusión: no se pudo emparejar el panel con el módulo 08")
        return
    filas.sort(key=lambda r: r[1])
    fig, ax = plt.subplots(figsize=(6.4, 0.42 * len(filas) + 1.2))
    y = np.arange(len(filas))
    ax.barh(y, [r[1] for r in filas], color=AZUL, height=0.56)
    ax.set_yticks(y)
    ax.set_yticklabels([it(r[0]) for r in filas])
    ax.invert_yaxis()
    top = max(r[1] for r in filas)
    ax.set_xlim(0, top * 1.55)
    for i, (_, m, especie) in enumerate(filas):
        ax.text(m + top * 0.03, i, str(m), va="center", fontsize=7.5,
                weight="bold")
        # El nombre en cursiva con `style`, no con mathtext: un nombre de
        # especie lleva espacios, y escaparlos para mathtext es una fuente de
        # errores a cambio de nada.
        if especie:
            ax.text(m + top * 0.09, i, especie, va="center", fontsize=7.5,
                    style="italic")
        else:
            ax.text(m + top * 0.09, i, "no close relative", va="center",
                    fontsize=7.5, color="#6b7075")
    ax.set_xlabel("mismatches to the closest non-target species")
    ax.grid(axis="y", visible=False)
    ax.set_title("How far each channel sits from its nearest neighbour",
                 loc="left")
    fig.tight_layout()
    guarda(fig, out, "fig11_nearest_exclusion_species", hechas,
           "the margin of each panel crRNA and which exclusion species is the "
           "closest one. Names the organism behind every margin instead of "
           "leaving it as a number")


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
    if out.exists():
        for f in out.glob("*.p*"):
            f.unlink()
    log("figuras:")

    fig_cepas(data, out, hechas, faltan)
    fig_loci(cfg, data, out, hechas, faltan)
    fig_conservacion_perfil(cfg, data, out, hechas, faltan)
    fig_mapa_candidatos(data, out, hechas, faltan)
    fig_cobertura_margen(cfg, data, out, hechas, faltan)
    fig_escala(data, out, hechas, faltan)
    fig_plegado(data, out, hechas, faltan)
    fig_candidatos(cfg, data, out, hechas, faltan)
    fig_snps(data, out, hechas, faltan)
    fig_alineamiento(data, out, hechas, faltan)
    fig_exclusion(data, out, hechas, faltan)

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
