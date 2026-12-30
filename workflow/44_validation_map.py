#!/usr/bin/env python3
"""El mapa que hace falta para validar el panel antes de sintetizarlo.

Las figuras del módulo 25 dicen dónde cae cada candidato dentro de su gen. Para
validar un diseño hace falta otra cosa: el amplicón a escala, con sus
coordenadas en el CDS, y dentro los tres elementos que se encargan —el partidor
forward con su promotor T7, el sitio del crRNA y el partidor reverse—, más la
secuencia del amplicón con esos tres tramos marcados sobre las bases.

Es lo que permite comprobar a mano que el crRNA cae entre los partidores, que el
spacer es el complemento reverso de su sitio y que las coordenadas cuadran con
el gen de referencia (D156).

    python3 workflow/44_validation_map.py
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import die, leer_tsv, load_config, log, revcomp, stage_dir  # noqa: E402

plt.rcParams.update({
    "figure.dpi": 110,
    "savefig.dpi": 600,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.04,
    "font.size": 7,
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "svg.fonttype": "none",
})

ANCHO_2COL = 7.20
# Okabe-Ito, la misma del módulo 25, validada para daltonismo.
C_FW = "#0072B2"      # partidor forward
C_SITIO = "#D55E00"   # sitio del crRNA
C_RV = "#009E73"      # partidor reverse
C_T7 = "#999999"      # el promotor, que no hibrida con el gen
C_AMP = "#F0F0F0"
C_TEXTO = "#1A1A1A"
C_SUAVE = "#5A5A5A"


def main() -> int:
    cfg = load_config()
    data = stage_dir(cfg, "")
    out = Path(cfg.get("paths", {}).get("docs", "docs")) / "figures"
    out.mkdir(parents=True, exist_ok=True)
    t7 = str(cfg["oligos"].get("t7_promoter", "")).upper()
    dr_rna = str(cfg["oligos"]["direct_repeat"]).upper().replace("T", "U")

    log("Mapa de validación del panel\n")

    sint = leer_tsv(data / "09_report" / "sintesis.tsv")
    ol = leer_tsv(data / "07_oligos" / "oligos.tsv")
    if not sint or not ol:
        die("hacen falta los módulos 07 y 09")

    # El diseño elegido de cada canal, reconocido por su spacer: el nombre del
    # oligo no sirve de clave, como enseñaron D145 y D146.
    dr = str(cfg["oligos"]["direct_repeat"]).replace("U", "T").upper()
    elegidos: Dict[str, str] = {}
    for r in sint:
        if "crrna" not in (r.get("tipo") or "").lower():
            continue
        if (r.get("tipo") or "").lower() != "crrna":
            continue
        seq = (r.get("secuencia") or "").upper().replace("U", "T")
        sp = seq[len(dr):] if seq.startswith(dr) else seq
        elegidos[sp] = r.get("gen", "?")

    filas: List[dict] = []
    for r in ol:
        sp = (r.get("spacer_dna") or "").upper()
        if sp not in elegidos:
            continue
        try:
            ini = int(r["amplicon_ref_inicio"])
            fin = int(r["amplicon_ref_fin"])
        except (KeyError, ValueError):
            continue
        # Un partidor puede venir con varias variantes separadas por espacio,
        # como el reverse de tcdB, que trae dos. Tomar la cadena entera daba un
        # "primer rv 65 nt" imposible en la figura, cuando los partidores son de
        # 32: se dibuja la primera variante y se anota cuántas hay (D156).
        fw_all = (r.get("primer_fw_T7") or "").upper().split()
        rv_all = (r.get("primer_rv") or "").upper().split()
        fw = fw_all[0] if fw_all else ""
        rv = rv_all[0] if rv_all else ""
        fw_sin = fw[len(t7):] if fw.startswith(t7) else fw
        try:
            off = int(r["pos_ref_inicio"]) - ini
        except (KeyError, ValueError):
            off = -1
        if not 0 <= off <= (fin - ini + 1) - len(sp):
            log(f"  aviso: {r.get('gene')} rango {r.get('rango')}: el sitio "
                f"no cae dentro de su amplicón (offset {off}); se omite")
            continue
        # El PFS: la base que sigue al protospacer en 3'. LwaCas13a prefiere que
        # no sea G, y es una comprobación propia de Cas13a que quien valide el
        # diseño debe poder ver. Se lee del CDS de referencia, que es donde está
        # la respuesta, en vez de deducirla (D156).
        pfs = "?"
        fa = data / "03_cds" / f"{r.get('gene', '')}.fasta"
        if fa.is_file():
            ref, leyendo = [], False
            for ln in fa.read_text().splitlines():
                if ln.startswith(">"):
                    if leyendo:
                        break
                    leyendo = True
                elif leyendo:
                    ref.append(ln.strip())
            refseq = "".join(ref).upper()
            sitio = revcomp(sp)
            k = refseq.find(sitio)
            if k >= 0 and k + len(sitio) < len(refseq):
                pfs = refseq[k + len(sitio)]
        filas.append({
            "pfs": pfs,
            "off": off,
            "gen": r.get("gene", "?"), "rango": r.get("rango", ""),
            "ini": ini, "fin": fin, "largo": fin - ini + 1,
            "fw": fw_sin, "t7": t7, "rv": rv,
            "n_fw": len(fw_all), "n_rv": len(rv_all),
            "spacer": sp, "sitio": revcomp(sp),
            "cobertura": r.get("cobertura_0mm", ""),
        })
    if not filas:
        die("no se pudo emparejar ningún diseño del panel")
    filas.sort(key=lambda f: f["gen"])
    log(f"canales del panel: {len(filas)}")

    n = len(filas)
    # 1,72 por panel: cada uno lleva el título, la barra del amplicón, tres
    # líneas de secuencia y el pie, y con 1,38 las separaciones de 0,20 en
    # coordenadas de datos valían unos 6 pt, así que el texto se apretaba.
    fig, axes = plt.subplots(n, 1, figsize=(ANCHO_2COL, 1.72 * n + 0.5))
    if n == 1:
        axes = [axes]

    for ax, f in zip(axes, filas, strict=True):
        L = f["largo"]
        ax.set_xlim(-0.055 * L, L * 1.005)
        ax.set_ylim(-1.74, 1.30)
        ax.axis("off")

        # el amplicón, a escala
        ax.add_patch(FancyBboxPatch(
            (0, -0.10), L, 0.40,
            boxstyle="round,pad=0.22,rounding_size=0.9",
            linewidth=0.5, edgecolor="#C8C8C8", facecolor=C_AMP, zorder=1))

        # La posición del sitio dentro del amplicón es exacta, no hay que
        # estimarla: el módulo 07 guarda la del sitio en el CDS y la del inicio
        # del amplicón, y la resta es el offset.
        p_fw = 0
        p_rv = L - len(f["rv"])
        p_sitio = f["off"]

        # ¿El sitio del crRNA pisa la huella de un partidor? Ningún módulo lo
        # comprobaba, y la figura lo enseñó: tcdC rango 1 comparte un nucleótido
        # con su forward. Con un amplicón de 93 nt y 32+28+32 = 92 el margen es
        # de una sola base, así que el solape aparece en cuanto el sitio se
        # corre un nucleótido. Se marca en la figura, que es donde se valida
        # (D156).
        sol_fw = max(0, len(f["fw"]) - p_sitio)
        sol_rv = max(0, (p_sitio + len(f["sitio"])) - p_rv)
        if sol_fw or sol_rv:
            cual = "forward" if sol_fw else "reverse"
            ax.text(L / 2, 0.80,
                    f"the crRNA site shares {max(sol_fw, sol_rv)} nt with the "
                    f"{cual} primer footprint",
                    fontsize=5.8, color="#CC79A7", ha="center", va="center",
                    style="italic", zorder=5)

        for x0, largo, color, etq in (
                (p_fw, len(f["fw"]), C_FW, "primer fw"),
                (p_sitio, len(f["sitio"]), C_SITIO, "crRNA site"),
                (p_rv, len(f["rv"]), C_RV,
                 "primer rv" + (f" ({f['n_rv']} variants)"
                                if f["n_rv"] > 1 else ""))):
            ax.add_patch(Rectangle((x0, -0.10), largo, 0.40,
                                   facecolor=color, edgecolor="none",
                                   zorder=3, alpha=0.88))
            ax.text(x0 + largo / 2, 0.52, f"{etq}  {largo} nt", fontsize=5.8,
                    ha="center", va="bottom", color=color, zorder=4)

        # el promotor T7, fuera del gen, colgando a la izquierda
        ax.add_patch(Rectangle((-0.052 * L, -0.10), 0.048 * L, 0.40,
                               facecolor=C_T7, edgecolor="none", zorder=3))
        ax.text(-0.028 * L, 0.52, "T7", fontsize=5.8, ha="center",
                va="bottom", color=C_T7)

        ax.text(0, 1.02, f"{f['gen']}  (rank {f['rango']})", fontsize=8,
                fontweight="bold", color=C_TEXTO, style="italic", va="center")
        ax.text(L, 1.02,
                f"CDS {f['ini']:,}–{f['fin']:,} · {L} nt · "
                f"coverage {f['cobertura']}",
                fontsize=6.2, color=C_SUAVE, ha="right", va="center")

        # El crRNA completo, que es lo que se encarga a síntesis: el direct
        # repeat de LwaCas13a y luego el spacer. Sin el repeat delante no es un
        # crRNA, es un oligo suelto, y quien valide tiene que verlo entero.
        ax.text(0, -0.68, "crRNA (RNA)  5'-", fontsize=6,
                family="monospace", color=C_SUAVE, va="center")
        ax.text(0.145 * L, -0.68, dr_rna, fontsize=6, family="monospace",
                color=C_T7, va="center")
        ax.text(0.145 * L + 0.355 * L, -0.68,
                f["spacer"].replace("T", "U") + "-3'", fontsize=6,
                family="monospace", color=C_SITIO, va="center")
        ax.text(0.145 * L, -0.92, "direct repeat, 36 nt", fontsize=5.2,
                color=C_T7, va="center")
        ax.text(0.145 * L + 0.355 * L, -0.92, "spacer, 28 nt", fontsize=5.2,
                color=C_SITIO, va="center")

        ax.text(0, -1.24, "site on gene  5'-" + f["sitio"] + "-3'",
                fontsize=6, family="monospace", color=C_SUAVE, va="center")
        ax.text(0, -1.54,
                "the spacer is the reverse complement of the site  ·  "
                f"PFS {f['pfs']}" + ("  (G is unfavourable for LwaCas13a)"
                                     if f["pfs"] == "G" else "  (not G: ok)"),
                fontsize=5.6, color=C_SUAVE, style="italic", va="center")

    fig.tight_layout(h_pad=1.9)
    for ext in ("pdf", "png"):
        fig.savefig(out / f"fig10_validation_map.{ext}")
    plt.close(fig)
    log(f"\n  escrito {out / 'fig10_validation_map.pdf'} y .png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
