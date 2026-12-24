#!/usr/bin/env python3
"""Figuras del diseño, listas para publicar, una por cada paso que mide algo.

Las cifras del pipeline viven en tablas, y una tabla de 46 filas no deja ver lo
que una figura enseña de una vez: dónde caen los blancos sobre cada gen, cuánto
margen de especificidad separa a un candidato del siguiente, o qué parte del
conjunto de cepas viene de dónde. Este módulo las dibuja desde los mismos
ficheros que el informe cita, de modo que figura y texto no puedan discrepar.

Cada figura sale en PDF —vectorial, que es lo que pide una revista— y en PNG a
300 ppp para pegarla en un borrador. Sin secuencias: ninguna figura muestra un
oligo, solo posiciones y medidas, así que la carpeta sí se versiona.

    python workflow/25_figures.py [--config RUTA]
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load_config, log, repo_root, stage_dir  # noqa: E402

# Una paleta sobria y legible en escala de grises, porque muchas revistas aún
# imprimen en blanco y negro y una figura que solo se entiende en color se
# vuelve ilegible ahí.
AZUL, GRIS, ROJO, VERDE = "#2b5d8a", "#9aa0a6", "#b3412c", "#3f7a4e"
plt.rcParams.update({
    "figure.dpi": 110,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "font.size": 9,
    "axes.titlesize": 10,
    "axes.labelsize": 9,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linewidth": 0.5,
    "legend.frameon": False,
    "pdf.fonttype": 42,   # texto editable, no trazado
    "ps.fonttype": 42,
})


def leer(p: Path) -> list:
    if not p.is_file():
        return []
    with open(p, newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def guarda(fig, destino: Path, nombre: str, hechas: list, que: str) -> None:
    destino.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(destino / f"{nombre}.{ext}")
    plt.close(fig)
    hechas.append(f"- **{nombre}** — {que}")
    log(f"  {nombre}.pdf / .png")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=None)
    args = ap.parse_args()
    cfg = load_config(args.config)
    data = stage_dir(cfg, "")
    out = repo_root() / "docs" / "figures"
    if out.exists():
        for f in out.glob("*.p*"):
            f.unlink()
    hechas: list = []
    faltan: list = []
    log("figuras:")

    # --- 1. el conjunto de cepas -------------------------------------------
    cepas = leer(data / "24_strain_metadata" / "cepas.tsv")
    if cepas:
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.0))
        paises = Counter(c["pais"].split(":")[0].strip()
                         for c in cepas if c["pais"])
        top = paises.most_common(9)
        resto = sum(paises.values()) - sum(v for _, v in top)
        etq = [k for k, _ in top] + ([f"other ({len(paises) - 9})"] if resto else [])
        val = [v for _, v in top] + ([resto] if resto else [])
        y = range(len(etq))
        a1.barh(list(y), val, color=[AZUL if k != "Chile" else ROJO for k in etq],
                height=0.7)
        a1.set_yticks(list(y))
        a1.set_yticklabels(etq)
        a1.invert_yaxis()
        a1.set_xlabel("assemblies")
        a1.set_title("a · geographic origin", loc="left")
        a1.grid(axis="y", visible=False)
        anios = sorted(int(c["fecha_de_coleccion"][:4]) for c in cepas
                       if c["fecha_de_coleccion"][:4].isdigit())
        if anios:
            a2.hist(anios, bins=range(min(anios), max(anios) + 2, 2),
                    color=AZUL, edgecolor="white", linewidth=0.4)
            a2.set_xlabel("collection year")
            a2.set_ylabel("assemblies")
            a2.set_title("b · year of collection", loc="left")
            a2.grid(axis="x", visible=False)
        fig.suptitle(f"Design set: {len(cepas)} assemblies",
                     x=0.01, ha="left", fontsize=10.5, weight="bold")
        guarda(fig, out, "fig1_strain_set", hechas,
               "de dónde y de cuándo son las cepas sobre las que se diseñó. "
               "Chile en rojo: son el objetivo del proyecto")
    else:
        faltan.append("fig1 (cepas): falta `24_strain_metadata/cepas.tsv`")

    # --- 2. conservación por gen -------------------------------------------
    cons = leer(data / "04_align" / "summary.tsv")
    if cons:
        campo_v = next((k for k in cons[0]
                        if "ventana" in k.lower() or "window" in k.lower()), None)
        if campo_v:
            fig, ax = plt.subplots(figsize=(5.4, 3.0))
            d = sorted(cons, key=lambda r: -int(r[campo_v] or 0))
            ax.bar([r["gene"] if "gene" in r else r.get("gen", "?") for r in d],
                   [int(r[campo_v] or 0) for r in d], color=AZUL, width=0.65)
            ax.set_ylabel("28 nt windows identical\nin every isolate")
            ax.set_title("Conserved material available per gene",
                         loc="left")
            ax.grid(axis="x", visible=False)
            for i, r in enumerate(d):
                ax.text(i, int(r[campo_v] or 0), f" {r[campo_v]}",
                        ha="center", va="bottom", fontsize=7.5)
            guarda(fig, out, "fig2_conservation_per_gene", hechas,
                   "cuántas ventanas de 28 nt son idénticas en todos los "
                   "aislados de cada gen: el material con que se puede diseñar")
        else:
            faltan.append("fig2: `04_align/summary.tsv` sin columna de ventanas")
    else:
        faltan.append("fig2 (conservación): falta `04_align/summary.tsv`")

    # --- 3. dónde caen los blancos sobre cada gen --------------------------
    ol = leer(data / "07_oligos" / "oligos.tsv")
    sint = leer(data / "09_report" / "sintesis.tsv")
    if ol:
        panel_genes = {r["gen"] for r in sint} if sint else set()
        genes = sorted({r["gene"] for r in ol if not panel_genes
                        or r["gene"] in panel_genes})
        largos = {}
        for g in genes:
            f = data / "03_cds" / f"{g}.fasta"
            if not f.is_file():
                continue
            # La primera secuencia entera, no su primera línea: los FASTA van
            # envueltos a 60-80 columnas, de modo que medir una línea daba
            # barras de 60 nt para genes de 8 kb (D54).
            trozos: list = []
            for linea in f.read_text().splitlines():
                if linea.startswith(">"):
                    if trozos:
                        break
                    continue
                trozos.append(linea.strip())
            if trozos:
                largos[g] = len("".join(trozos))
        fig, ax = plt.subplots(figsize=(7.2, 0.52 * len(genes) + 1.1))
        for i, g in enumerate(genes):
            L = largos.get(g, 0)
            if L:
                ax.add_patch(Rectangle((0, i - 0.18), L, 0.36,
                                       facecolor="#e8eaed", edgecolor="none"))
            for r in [x for x in ol if x["gene"] == g]:
                try:
                    pos = int(r["pos_ref_inicio"])
                except (ValueError, KeyError):
                    continue
                ax.plot([pos], [i], marker="|", markersize=9, color=GRIS,
                        markeredgewidth=1.1)
            # el elegido, encima y en color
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
        ax.set_yticklabels([f"$\\it{{{g}}}$" for g in genes])
        ax.invert_yaxis()
        ax.set_xlabel("position in the CDS (nt)")
        ax.set_xlim(left=-40)
        ax.set_title("Where each candidate falls on its gene", loc="left")
        ax.grid(axis="y", visible=False)
        ax.plot([], [], marker="|", color=GRIS, linestyle="none",
                label="candidate evaluated")
        ax.plot([], [], marker="v", color=ROJO, linestyle="none",
                label="chosen for the panel")
        ax.legend(loc="lower right", fontsize=8)
        guarda(fig, out, "fig3_target_map", hechas,
               "la posición de cada candidato sobre su gen, con el del panel "
               "destacado. Enseña que los blancos no se agolpan en un extremo")
    else:
        faltan.append("fig3 (mapa): falta `07_oligos/oligos.tsv`")

    # --- 4. especificidad: margen contra cobertura -------------------------
    esp = leer(data / "08_specificity" / "specificity.tsv")
    if esp and ol:
        cob = {(r["gene"], r["rango"]): r for r in ol}
        fig, ax = plt.subplots(figsize=(5.6, 3.6))
        minm = int(cfg["report"]["min_margen_spacer"])
        for r in esp:
            k = (r["gene"], r["rango"])
            if k not in cob:
                continue
            try:
                c = cob[k]["cobertura_0mm"]
                n, tot = (int(x) for x in c.split("/"))
                m = int(r["spacer_min_desajustes"])
            except (ValueError, KeyError):
                continue
            riesgo = r["veredicto"] == "RIESGO"
            ax.scatter(100.0 * n / tot, m, s=26,
                       color=ROJO if riesgo else (GRIS if m < minm else AZUL),
                       alpha=0.85, edgecolor="white", linewidth=0.5, zorder=3)
        ax.axhline(minm - 0.5, color=ROJO, linestyle="--", linewidth=0.9)
        ax.text(ax.get_xlim()[0], minm - 0.5, f" required minimum: {minm} ",
                va="bottom", fontsize=7.5, color=ROJO)
        ax.set_xlabel("coverage in the design set (%)")
        ax.set_ylabel("specificity margin\n(mismatches against 65 species)")
        ax.set_title("The two criteria do not go together", loc="left")
        ax.scatter([], [], color=AZUL, label="eligible", s=26)
        ax.scatter([], [], color=GRIS, label="margin too low", s=26)
        ax.scatter([], [], color=ROJO, label="false-positive risk", s=26)
        ax.legend(loc="lower left", fontsize=8)
        guarda(fig, out, "fig4_coverage_vs_specificity", hechas,
               "cada candidato situado por cobertura y por margen. La nube "
               "enseña por qué el criterio no puede ser una suma de pesos: hay "
               "diseños de cobertura perfecta con margen cero")
    else:
        faltan.append("fig4 (especificidad): falta `08_specificity/specificity.tsv`")

    # --- 5. validación a escala --------------------------------------------
    esc = [r for r in leer(data / "17_refseq_scale" / "cobertura.tsv")
           if ":" not in r["gen"]]
    if esc:
        fig, ax = plt.subplots(figsize=(5.8, 3.0))
        d = sorted(esc, key=lambda r: float(r["cobertura_pct"]))
        y = range(len(d))
        ax.barh(list(y), [float(r["cobertura_pct"]) for r in d],
                color=AZUL, height=0.62)
        ax.set_yticks(list(y))
        ax.set_yticklabels([f"$\\it{{{r['gen']}}}$" for r in d])
        ax.set_xlim(95, 100.4)
        ax.set_xlabel("genomes with the site intact (%)")
        ax.set_title("Coverage over 3,134 unseen RefSeq genomes",
                     loc="left")
        ax.grid(axis="y", visible=False)
        for i, r in enumerate(d):
            ax.text(float(r["cobertura_pct"]) + 0.05, i,
                    f"{float(r['cobertura_pct']):.2f} %  "
                    f"({r['sitio_intacto']}/{r['genomas_con_el_gen']})",
                    va="center", fontsize=7.5)
        guarda(fig, out, "fig5_coverage_at_scale", hechas,
               "la cobertura del panel medida fuera del conjunto de diseño, "
               "que es la cifra que se puede defender")
    else:
        faltan.append("fig5 (escala): falta `17_refseq_scale/cobertura.tsv`")

    # --- 6. plegado del crRNA ----------------------------------------------
    fold = leer(data / "13_folding" / "folding.tsv")
    if fold:
        fig, ax = plt.subplots(figsize=(5.6, 3.4))
        for r in fold:
            try:
                h = float(r["horquilla_conservada"]) * 100
                s = float(r["spacer_libre"]) * 100
            except (ValueError, KeyError):
                continue
            ok = r["veredicto"] == "ok"
            ax.scatter(h, s, s=26, color=AZUL if ok else GRIS, alpha=0.85,
                       edgecolor="white", linewidth=0.5, zorder=3)
        ax.axvline(99, color=ROJO, linestyle="--", linewidth=0.9)
        ax.text(98.4, ax.get_ylim()[1], "hairpin intact ", rotation=90,
                va="top", ha="right", fontsize=7.5, color=ROJO)
        ax.set_xlabel("repeat hairpin conserved (%)")
        ax.set_ylabel("spacer free (%)")
        ax.set_title("Folding of every candidate crRNA", loc="left")
        ax.scatter([], [], color=AZUL, label="no warnings", s=26)
        ax.scatter([], [], color=GRIS, label="with warnings", s=26)
        ax.legend(loc="lower left", fontsize=8)
        guarda(fig, out, "fig6_crrna_folding", hechas,
               "la horquilla que la enzima reconoce frente al spacer "
               "disponible. Los puntos a la izquierda son guías que podrían no "
               "cargarse")
    else:
        faltan.append("fig6 (plegado): falta `13_folding/folding.tsv`")

    # --- 7. candidatos aptos y por qué caen los demás ----------------------
    if esp:
        genes = sorted({r["gene"] for r in esp})
        minm = int(cfg["report"]["min_margen_spacer"])
        aptos, riesgo, bajo = [], [], []
        for g in genes:
            c = [r for r in esp if r["gene"] == g]
            ri = sum(1 for r in c if r["veredicto"] == "RIESGO")
            ba = sum(1 for r in c if r["veredicto"] != "RIESGO"
                     and 0 <= int(r["spacer_min_desajustes"] or -1) < minm)
            riesgo.append(ri)
            bajo.append(ba)
            aptos.append(len(c) - ri - ba)
        fig, ax = plt.subplots(figsize=(5.8, 3.0))
        ax.bar(genes, aptos, color=AZUL, label="eligible", width=0.62)
        ax.bar(genes, bajo, bottom=aptos, color=GRIS,
               label="margin too low", width=0.62)
        ax.bar(genes, riesgo, bottom=[a + b for a, b in zip(aptos, bajo,
                                                            strict=True)],
               color=ROJO, label="false-positive risk", width=0.62)
        ax.set_ylabel("ADAPT candidates")
        ax.set_title("How many candidates survive the filters, per gene",
                     loc="left")
        ax.set_xticks(range(len(genes)))
        ax.set_xticklabels([f"$\\it{{{g}}}$" for g in genes])
        ax.grid(axis="x", visible=False)
        ax.legend(fontsize=8, loc="upper left")
        guarda(fig, out, "fig7_candidates_per_gene", hechas,
               "de cuántos diseños parte cada gen y cuántos quedan. Explica "
               "por qué unos genes tienen diez alternativas y otros tres")
    else:
        faltan.append("fig7 (candidatos): falta `08_specificity/specificity.tsv`")

    # --- inventario ---------------------------------------------------------
    L = ["# Figures", "",
         "Generated by `workflow/25_figures.py` from the same files the reports "
         "cite, so that figure and text cannot disagree. Each one in PDF "
         "(vector) and PNG at 300 dpi.", "",
         "None shows sequences: only positions and measurements. That is why "
         "this folder is versioned, unlike `sequences/` (D01, D54).", ""]
    L += hechas
    if faltan:
        L += ["", "## Not generated", ""]
        L += [f"- {x}" for x in faltan]
    L.append("")
    out.mkdir(parents=True, exist_ok=True)
    (out / "README.md").write_text("\n".join(L) + "\n")
    log(f"\n{len(hechas)} figuras en {out}")
    if faltan:
        log(f"{len(faltan)} no generadas, por falta de datos; ver su README")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
