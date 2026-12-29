#!/usr/bin/env python3
"""Contrasta los partidores del panel con lo que propone PrimedRPA.

Los partidores del panel vienen de ADAPT y el módulo 07 los audita contra las
reglas de RPA del manual de TwistDx. PrimedRPA (Higgins et al. 2019) es la
herramienta que usa el campo para lo mismo, y tiene datos de banco detrás
(Hallur et al. 2025: 18,58 copias al 95 % por probit). Que las dos coincidan no
prueba nada por sí solo; que discrepen señala una regla que una aplica y la otra
no, y eso conviene resolverlo antes de sintetizar y no después.

Este módulo no rediseña nada. Compara, y deja por escrito en qué coinciden y en
qué no. PrimedRPA se ejecuta aparte, porque necesita pandas 1.x:

    conda create -n prpa -c bioconda -c conda-forge python=3.10 "pandas<2" primedrpa
    PrimedRPA --RunID P_<gen> --InputFile <gen>.aln.fasta --InputFileType MAS \
        --PrimerLength 32 --AmpliconSizeLimit 200 --MinGC 20 --MaxGC 70 \
        --NucleotideRepeatLimit 6 --ProbeRequired NO --BackgroundCheck NO

    python workflow/29_primedrpa_crosscheck.py --sets CARPETA [--config RUTA]
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import die, log, revcomp, stage_dir, load_config  # noqa: E402

T7_CORE = "TAATACGACTCACTATAG"


def gc(s: str) -> float:
    return 100 * (s.count("G") + s.count("C")) / len(s) if s else 0.0


def homopolimero(s: str) -> int:
    mejor = act = 1
    for a, b in zip(s, s[1:]):
        act = act + 1 if a == b else 1
        mejor = max(mejor, act)
    return mejor if s else 0


def dimer_pct(a: str, b: str) -> float:
    """El criterio de dimerización de PrimedRPA: el mayor porcentaje de bases
    apareadas entre dos oligos en cualquier desplazamiento.

    Reimplementado aquí para medir los partidores del panel con la misma vara.
    Calibrado contra las cifras que la propia herramienta publica en sus
    conjuntos: coincide exactamente en una tercera parte y sobreestima hasta
    6,2 puntos en el resto, 3,4 de media. Por tanto una cifra de aquí se lee
    como cota superior, no como la de PrimedRPA.
    """
    comp = {"A": "T", "T": "A", "G": "C", "C": "G"}
    mejor = 0.0
    rb = b[::-1]
    for off in range(-(len(rb) - 1), len(a)):
        par = tot = 0
        for i, x in enumerate(a):
            j = i - off
            if 0 <= j < len(rb):
                tot += 1
                if comp.get(x) == rb[j]:
                    par += 1
        if tot:
            mejor = max(mejor, 100 * par / max(len(a), len(b)))
    return mejor


def cuerpo_fw(s: str) -> str:
    """El partidor sin el promotor T7, que es lo comparable."""
    return s.split(T7_CORE)[-1] if T7_CORE in s else s


def leer_sets(p: Path) -> List[dict]:
    if not p.is_file():
        return []
    with open(p, newline="") as fh:
        return list(csv.DictReader(fh))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sets", type=Path, required=True,
                    help="carpeta con los <prefijo>_<gen>_Output_Sets.csv")
    ap.add_argument("--prefijos", default="P,L38",
                    help="prefijos de las corridas, separados por coma: el "
                         "panel usa dos largos de partidor y hace falta una "
                         "corrida de PrimedRPA por cada uno")
    ap.add_argument("--config", type=Path, default=None)
    args = ap.parse_args()
    cfg = load_config(args.config)
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "29_primedrpa")

    f_pan = data / "09_report" / "sintesis.tsv"
    if not f_pan.is_file():
        die("falta data/09_report/sintesis.tsv: ejecuta antes el módulo 09")
    panel = list(csv.DictReader(open(f_pan), delimiter="\t"))

    nuestros: Dict[str, dict] = {}
    for r in panel:
        if "partidor" not in r["tipo"]:
            continue
        g = nuestros.setdefault(r["gen"], {"fw": [], "rv": []})
        g["fw" if "fw" in r["tipo"] else "rv"].append(r["secuencia"].upper())

    filas = []
    log("Contraste de los partidores del panel con PrimedRPA\n")
    for gen in sorted(nuestros):
        sets = []
        for pref in args.prefijos.split(","):
            sets += leer_sets(args.sets / f"{pref.strip()}_{gen}"
                              "_Output_Sets.csv")
        if not sets:
            log(f"  {gen}: sin salida de PrimedRPA, se omite")
            continue
        fw_p = {s["Forward Primer (FP)"].upper() for s in sets}
        rv_p = {s["Reverse Primer (RP)"].upper() for s in sets}
        amps = [int(s["Amplicon Size"]) for s in sets if s["Amplicon Size"]]

        nfw = [cuerpo_fw(x) for x in nuestros[gen]["fw"]]
        nrv = nuestros[gen]["rv"]

        # ¿Propone PrimedRPA alguno de los nuestros, exacto o solapando?
        def solapa(mio: str, suyos: set) -> str:
            if mio in suyos:
                return "idéntico"
            for s in suyos:
                if mio in s or s in mio:
                    return "contenido"
                # 20 nt compartidos: misma región, distinto recorte
                if any(mio[i:i + 20] in s for i in range(len(mio) - 19)):
                    return "misma región"
            return "no"

        # dimerización dentro del canal, consigo mismo y con los demás
        todos = nfw + nrv
        peor_dimer = max(
            (dimer_pct(x, y) for i, x in enumerate(todos) for y in todos[i:]),
            default=0.0)
        # y la peor que PrimedRPA acepta en este gen, para comparar
        suya = max((float(s_["Max Dimerisation Percentage Score"])
                    for s_ in sets
                    if s_.get("Max Dimerisation Percentage Score")),
                   default=0.0)

        for etiqueta, mios, suyos in (("fw", nfw, fw_p), ("rv", nrv, rv_p)):
            for m in mios:
                # el reverso del panel se compara tal cual y en complemento,
                # porque las dos herramientas no lo escriben en la misma hebra
                v = solapa(m, suyos)
                if v == "no" and etiqueta == "rv":
                    v = solapa(revcomp(m), suyos)
                # Por qué no coincide, si no coincide. Un "no" a secas no
                # distingue un partidor que PrimedRPA rechazaría de uno que
                # nunca pudo mirar: se le pasa --PrimerLength 32, así que un
                # forward de 38 nt queda fuera de su búsqueda por construcción,
                # y el panel usa dos largos. Sin esta columna, 13 de 13 "no lo
                # propone" se lee como una alarma cuando en su mayor parte es
                # una comparación que no se hizo (D157).
                largos = {len(x) for ss in sets for x in ss}
                if v != "no":
                    motivo = ""
                elif largos and len(m) not in largos:
                    motivo = (f"longitud {len(m)} nt fuera de la búsqueda de "
                              f"PrimedRPA ({'/'.join(str(x) for x in sorted(largos))} nt)")
                else:
                    motivo = ("mismo largo, otra posición: de "
                              f"{len(sets)} conjuntos ninguno usa este sitio")
                filas.append({
                    "motivo_si_no_coincide": motivo,
                    "gen": gen, "partidor": etiqueta, "largo": len(m),
                    "gc_pct": f"{gc(m):.1f}", "homopolimero": homopolimero(m),
                    "primedrpa_lo_propone": v,
                    "conjuntos_primedrpa": len(sets),
                    "amplicon_min_primedrpa": min(amps) if amps else "",
                    "amplicon_max_primedrpa": max(amps) if amps else "",
                    "dimer_pct_canal": f"{peor_dimer:.1f}",
                    "dimer_pct_max_que_primedrpa_acepta": f"{suya:.1f}",
                })

    if not filas:
        die("no hay nada que contrastar: ¿se ejecutó PrimedRPA?")

    campos = list(filas[0].keys())
    with open(out / "contraste.tsv", "w", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                           fieldnames=campos)
        w.writeheader()
        w.writerows(filas)

    cuenta: Dict[str, int] = {}
    for f in filas:
        cuenta[f["primedrpa_lo_propone"]] = \
            cuenta.get(f["primedrpa_lo_propone"], 0) + 1
    log(f"  {len(filas)} partidores contrastados")
    for k in ("idéntico", "contenido", "misma región", "no"):
        if k in cuenta:
            log(f"    {k}: {cuenta[k]}")
    altos = sorted({(f["gen"], f["dimer_pct_canal"],
                     f["dimer_pct_max_que_primedrpa_acepta"]) for f in filas},
                   key=lambda x: -float(x[1]))
    peores = [a for a in altos if float(a[1]) > float(a[2] or 0)]
    if peores:
        log("\n  AVISO: canales con más dimerización que la que PrimedRPA "
            "acepta en ese gen")
        log("  (medida propia, cota superior: sobreestima hasta 6 puntos)")
        for g, mio, suyo in peores:
            log(f"    {g}: {mio} % frente a {suyo} %")
        log("  En un genoma al 28,9 % de GC los tramos poli-A y poli-T hacen "
            "esto difícil de evitar,")
        log("  pero conviene saberlo antes de sintetizar, no después (D36).")

    log(f"\n  escrito {out / 'contraste.tsv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
