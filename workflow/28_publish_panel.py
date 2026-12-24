#!/usr/bin/env python3
"""Publica el panel: los oligos, en el repositorio, para que se puedan usar.

Hasta D61 este repositorio no publicaba ninguna secuencia: llevaba el código, las
decisiones y las cifras, y los oligos se quedaban en `data/`, que no se versiona.
El equipo decidió publicarlos, de modo que este módulo los escribe en
`docs/panel/`, que sí se versiona, en dos formas: un TSV para pedirlos a síntesis
y un documento legible con lo que hace falta saber de cada uno.

Lo que se publica es el **diseño**: los oligos del panel y los candidatos
alternativos de cada gen. Los genomas descargados y los ficheros intermedios
siguen fuera, porque ocupan gigabytes y se reconstruyen ejecutando el pipeline.

    python workflow/28_publish_panel.py [--config RUTA]
"""
from __future__ import annotations

import argparse
import csv
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load_config, log, repo_root, stage_dir  # noqa: E402

ORDEN = {"crRNA": 0, "crRNA_canal2": 1, "crrna_coctel": 2,
         "partidor_fw_T7": 3, "partidor_fw_T7_canal2": 4,
         "partidor_rv": 5, "partidor_rv_canal2": 6}
QUE_ES = {
    "crRNA": "guide RNA: direct repeat + 28 nt spacer",
    "crRNA_canal2": "guide RNA of the gene's second channel",
    "crrna_coctel": "second guide RNA of the channel, same amplicon",
    "partidor_fw_T7": "forward primer, carries the T7 promoter",
    "partidor_fw_T7_canal2": "forward primer of the second channel, with T7",
    "partidor_rv": "reverse primer",
    "partidor_rv_canal2": "reverse primer of the second channel",
}


def leer(p: Path) -> list:
    if not p.is_file():
        return []
    with open(p, newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=None)
    args = ap.parse_args()
    cfg = load_config(args.config)
    data = stage_dir(cfg, "")

    sint = leer(data / "09_report" / "sintesis.tsv")
    if not sint:
        log("no hay panel que publicar: ejecuta antes el módulo 09")
        log("no se toca docs/panel/")
        return 0
    alt = leer(data / "09_report" / "alternativas.tsv")
    esc = {r["gen"]: r for r in leer(data / "17_refseq_scale" / "cobertura.tsv")
           if ":" not in r["gen"]}

    out = repo_root() / "docs" / "panel"
    out.mkdir(parents=True, exist_ok=True)

    # --- el TSV, para pedir a síntesis ---
    filas = sorted(sint, key=lambda r: (r["gen"], ORDEN.get(r["tipo"], 9)))
    campos = ["gen", "tipo", "nombre", "secuencia", "largo", "quimica"]
    with open(out / "oligos.tsv", "w", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                           fieldnames=campos)
        w.writeheader()
        w.writerows([{k: r.get(k, "") for k in campos} for r in filas])

    # --- el documento legible ---
    L: list = []
    A = L.append
    A("# The panel")
    A("")
    A(f"*{cfg['organism']['name']}* · {len(sint)} oligos · published "
      f"{date.today()}")
    A("")
    A("These are the oligos the pipeline designed, as they would be ordered. "
      "Every figure next to them is measured, and the reasoning behind each "
      "choice is in [DECISIONS.md](../DECISIONS.md); the reports in "
      "[reports/](../reports/) say how they were validated.")
    A("")
    A("The crRNA are written as RNA, 5'→3', direct repeat followed by spacer. "
      "The spacer is the reverse complement of its target, which is what makes "
      "it hybridise with the transcript (D01). Forward primers carry the T7 "
      "promoter at their 5' end, so the amplicon can be transcribed before "
      "Cas13a sees it (D12). Where a channel lists two primers of one kind, "
      "both go into the same reaction: the population splits between two "
      "variants at that position and each primer covers one (D15).")
    A("")
    A("Before ordering, read §*Before ordering synthesis* in "
      "[reports/design_report.md](../reports/design_report.md). The direct "
      "repeat in particular carries one G more than any natural *L. wadei* "
      "repeat, and that affects every crRNA at once (D08).")
    A("")

    for gen in sorted({r["gen"] for r in sint}):
        papel = (cfg["genes"].get(gen, {}) or {}).get("descripcion", "")
        A(f"## {gen}")
        A("")
        linea = f"*{papel}*" if papel else ""
        if gen in esc:
            linea += (f" · {esc[gen]['cobertura_pct']} % of "
                      f"{esc[gen]['genomas_con_el_gen']} RefSeq genomes "
                      f"carrying the gene")
        if linea:
            A(linea.strip(" ·"))
            A("")
        A("| Oligo | What it is | Length | Chemistry | Sequence |")
        A("|---|---|---|---|---|")
        for r in sorted([x for x in sint if x["gen"] == gen],
                        key=lambda r: ORDEN.get(r["tipo"], 9)):
            A(f"| `{r['nombre']}` | {QUE_ES.get(r['tipo'], r['tipo'])} | "
              f"{r['largo']} | {r['quimica']} | `{r['secuencia']}` |")
        A("")

    if alt:
        A("## Alternatives, if one does not perform")
        A("")
        A("Every candidate that passes the panel's hard filters, in the order "
          "the selection criterion ranks them. The first of each gene is the "
          "one above; the rest are what to order if it underperforms at the "
          "bench. The caveat column is not decoration — a deformed hairpin is "
          "a guide that may never load (D52).")
        A("")
        A("| Gene | Order | Rank | Design coverage | At scale | Margin | "
          "To keep in mind | crRNA |")
        A("|---|---|---|---|---|---|---|---|")
        for r in alt:
            marca = " **←**" if r["en_el_panel"] == "si" else ""
            A(f"| *{r['gen']}* | {r['orden']}º{marca} | {r['rango']} | "
              f"{r['cobertura_diseno']} | {r['cobertura_escala_pct']} % | "
              f"{r['margen']} | {r['a_tener_en_cuenta']} | "
              f"`{r['crRNA']}` |")
        A("")
        A("Primers for each alternative are in "
          "[alternatives.tsv](alternatives.tsv).")
        A("")

    A("## How to cite")
    A("")
    A("If you use this panel, cite the repository and the project it belongs "
      "to; both are in the main [README](../../README.md). The design is "
      "computational: it has not been validated at the bench, and the limit of "
      "detection, sensitivity and specificity are unknown until it is.")
    A("")
    (out / "README.md").write_text("\n".join(L) + "\n")

    if alt:
        campos_alt = list(alt[0].keys())
        with open(out / "alternatives.tsv", "w", newline="") as fh:
            w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                               fieldnames=campos_alt)
            w.writeheader()
            w.writerows(alt)

    log(f"publicados {len(sint)} oligos en {out}")
    log("  oligos.tsv · README.md" + ("  · alternatives.tsv" if alt else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
