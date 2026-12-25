#!/usr/bin/env python3
"""Pasa nuestros candidatos al CSV de entrada que esperan los codificadores de Fu.

Columnas, en el orden que leen sus dos scripts, con la etiqueta en la posición 8
porque el codificador one-hot la toma por índice (data.iloc[:, 8]):

    guide_seq, target_at_guide, target_before, target_after,
    guide_target_hamming_dist, ..., out_logk_measurement

El contexto es de 20 nt a cada lado: el embedding tiene 68 posiciones y el
modelo usa el corte [10:58], es decir 10 + 28 + 10. La etiqueta se rellena con 0
porque es lo que vamos a predecir, no algo que sepamos.
"""
import csv
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BASE = Path(os.environ.get("FU_WORKDIR", "fu_work")).resolve()
sys.path.insert(0, str(REPO / "workflow"))
from common import revcomp  # noqa: E402

CTX = 20


def cds_de(gen: str):
    f = REPO / "data" / "03_cds" / f"{gen}.fasta"
    seqs, buf = [], []
    for ln in open(f):
        if ln.startswith(">"):
            if buf:
                seqs.append("".join(buf))
            buf = []
        else:
            buf.append(ln.strip())
    if buf:
        seqs.append("".join(buf))
    return [s.upper() for s in seqs]


def main() -> int:
    t = list(csv.DictReader(
        open(REPO / "data" / "06_design" / "targets.tsv"), delimiter="\t"))
    esp = {(r["gene"], r["rango"]): r for r in csv.DictReader(
        open(REPO / "data" / "08_specificity" / "specificity.tsv"),
        delimiter="\t")}
    import yaml
    cfg = yaml.safe_load(open(REPO / "config" / "config.yaml"))
    minm = int(cfg["report"]["min_margen_spacer"])

    cache = {}
    filas, saltados = [], []
    for r in t:
        gen, rango = r["gene"], r["rango"]
        e = esp.get((gen, rango))
        if not e or e["veredicto"] == "RIESGO":
            continue
        mm = e.get("spacer_min_desajustes", "")
        if not mm.lstrip("-").isdigit() or int(mm) < minm:
            continue
        blanco = r["secuencia_blanco"].upper()
        if gen not in cache:
            cache[gen] = cds_de(gen)
        ref = next((s for s in cache[gen] if blanco in s), None)
        if ref is None:
            saltados.append(f"{gen} r{rango}: el blanco no está en ningún CDS")
            continue
        i = ref.find(blanco)
        antes = ref[max(0, i - CTX):i].rjust(CTX, "A")
        desp = ref[i + len(blanco):i + len(blanco) + CTX].ljust(CTX, "A")
        if len(antes) != CTX or len(desp) != CTX:
            saltados.append(f"{gen} r{rango}: contexto insuficiente")
            continue
        # la guía es el complemento reverso del blanco, pero el modelo las
        # compara posición a posición en la misma orientación, que es como las
        # escribe Metsky: guide_seq alineada con target_at_guide
        guia = blanco  # guía perfecta: sin desajustes frente a su propio blanco
        ham = sum(1 for a, b in zip(guia, blanco) if a != b)
        filas.append({
            "guide_seq": guia,
            "target_at_guide": blanco,
            "target_before": antes,
            "target_after": desp,
            "guide_target_hamming_dist": ham,
            "relleno_5": 0, "relleno_6": 0, "relleno_7": 0,
            "out_logk_measurement": 0.0,
            "gen": gen, "rango": rango,
        })

    out = BASE / "nuestras_guias.csv"
    campos = ["guide_seq", "target_at_guide", "target_before", "target_after",
              "guide_target_hamming_dist", "relleno_5", "relleno_6",
              "relleno_7", "out_logk_measurement", "gen", "rango"]
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=campos, lineterminator="\n")
        w.writeheader()
        w.writerows(filas)
    print(f"{len(filas)} candidatos escritos en {out}")
    print(f"  columna 8 (índice) = {campos[8]}  <- la etiqueta que lee el "
          "codificador")
    for s in saltados:
        print(f"  saltado: {s}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
