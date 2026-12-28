#!/usr/bin/env python3
"""¿Depende el panel del ribotipo 027, o cubre los linajes por igual?

El-Sayed Ahmed et al. 2026 (doi:10.3389/fcimb.2026.1992944) sostienen que el
organismo al que se enfrenta hoy la clínica difiere del que impulsó las epidemias
de ribotipo 027: el ST11 y su sublinaje RT078 circulan entre ganado y humanos,
los clados crípticos alcanzan umbrales de divergencia a nivel de especie, y la
enfermedad de origen comunitario es alrededor de un tercio de los casos. Un panel
afinado sobre el linaje de ayer serviría peor de lo que sus cifras globales
sugieren.

Este módulo lo comprueba: desglosa la cobertura de cada crRNA por clado, en vez
de darla agregada. Una cifra global del 99 % puede esconder un clado entero sin
cubrir si ese clado es pequeño, y es justo el clado divergente el que importa
aquí.

    python workflow/32_clade_coverage.py [--config RUTA]
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Dict

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import die, log, revcomp, stage_dir, load_config  # noqa: E402


def cds_por_accession(f: Path) -> Dict[str, str]:
    """Las secuencias de un gen, indexadas por la accession de su ensamblado."""
    seqs: Dict[str, str] = {}
    acc, buf = None, []
    for ln in open(f):
        if ln.startswith(">"):
            if acc and buf:
                seqs[acc] = "".join(buf).upper()
            buf = []
            m = re.search(r"(GC[AF]_\d+\.\d+)", ln)
            acc = m.group(1) if m else ln[1:].strip().split()[0]
        else:
            buf.append(ln.strip())
    if acc and buf:
        seqs[acc] = "".join(buf).upper()
    return seqs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=None)
    args = ap.parse_args()
    cfg = load_config(args.config)
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "32_clade_coverage")

    f_tip = data / "02_typing" / "typing.tsv"
    f_sint = data / "09_report" / "sintesis.tsv"
    for f in (f_tip, f_sint):
        if not f.is_file():
            die(f"falta {f.relative_to(data.parent)}: ejecuta antes su módulo")

    clado = {r["accession"]: r.get("clade", "?")
             for r in csv.DictReader(open(f_tip), delimiter="\t")}
    dr = cfg["oligos"]["direct_repeat"].upper().replace("U", "T")
    guias = [r for r in csv.DictReader(open(f_sint), delimiter="\t")
             if "crRNA" in r["tipo"] or "crrna" in r["tipo"]]

    filas = []
    log("Cobertura del panel por clado\n")
    for g in guias:
        gen = g["gen"]
        f_cds = data / "03_cds" / f"{gen}.fasta"
        if not f_cds.is_file():
            continue
        sp = g["secuencia"].upper().replace("U", "T")
        sp = sp[len(dr):] if sp.startswith(dr) else sp
        blanco = revcomp(sp)
        seqs = cds_por_accession(f_cds)
        hit, tot = Counter(), Counter()
        for acc, s in seqs.items():
            cl = clado.get(acc, "?")
            tot[cl] += 1
            if blanco in s:
                hit[cl] += 1
        for cl in sorted(tot):
            filas.append({
                "gen": gen, "oligo": g["nombre"], "clado": cl,
                "con_el_gen": tot[cl], "detectados": hit[cl],
                "cobertura_pct": f"{100 * hit[cl] / tot[cl]:.2f}",
            })

    if not filas:
        die("no se pudo medir ninguna cobertura")

    campos = list(filas[0].keys())
    with open(out / "cobertura_por_clado.tsv", "w", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                           fieldnames=campos)
        w.writeheader()
        w.writerows(filas)

    clados = sorted({f["clado"] for f in filas if f["clado"] != "ausente"})
    for gen in sorted({f["gen"] for f in filas}):
        linea = f"  {gen:<7}"
        for cl in clados:
            r = [f for f in filas if f["gen"] == gen and f["clado"] == cl]
            if r and int(r[0]["con_el_gen"]):
                n = sum(int(x["detectados"]) for x in r)
                d = sum(int(x["con_el_gen"]) for x in r)
                corto = cl.replace("clade1_", "").replace("clade2_", "")
                linea += f"  {corto} {100 * n / d:5.1f} %"
        log(linea)

    # lo que importa: ¿algún clado queda por debajo del resto?
    # "ausente" se excluye de las dos cuentas, no solo de una. Antes salía como
    # "peor cobertura de un clado: cdtA en ausente, 75.00 %" y acto seguido
    # "ningún clado por debajo del 95 %", porque el aviso lo descartaba y el
    # mínimo no. Y ese 75 % eran 3 genomas de 4: el porcentaje daba empaque de
    # medición a un solo genoma (D125).
    cuentan = [f for f in filas if f["clado"] != "ausente"]
    peor = min(cuentan, key=lambda f: float(f["cobertura_pct"]))
    n_peor = peor.get("detectados") or peor.get("con_sitio") or "?"
    d_peor = peor.get("con_el_gen") or "?"
    log(f"\n  peor cobertura de un clado: {peor['gen']} en {peor['clado']}, "
        f"{peor['cobertura_pct']} % ({n_peor}/{d_peor})")

    # Un porcentaje sobre pocos genomas no mide nada, y conviene decirlo donde se
    # lee, no en una nota al pie.
    flojos = []
    for f in cuentan:
        try:
            if int(f.get("con_el_gen") or 0) < 10:
                flojos.append(f)
        except (TypeError, ValueError):
            pass
    if flojos:
        log(f"  {len(flojos)} de {len(cuentan)} estratos tienen menos de 10 "
            "genomas, así que su porcentaje no distingue un fallo de un genoma "
            "suelto")

    bajos = [f for f in cuentan if float(f["cobertura_pct"]) < 95]
    if bajos:
        log("  AVISO: clados por debajo del 95 %")
        for f in bajos:
            log(f"    {f['gen']} / {f['clado']}: {f['cobertura_pct']} %")
    else:
        log("  ningún clado por debajo del 95 %: el panel no está afinado "
            "sobre un linaje")
    log(f"\n  escrito {out / 'cobertura_por_clado.tsv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
