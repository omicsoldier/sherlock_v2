#!/usr/bin/env python3
"""Puntúa los candidatos con el modelo de dos ramas de Fu et al. 2025.

Fu et al. 2025 (doi:10.1021/acs.jcim.4c02438) publican la arquitectura y los
datos, no los pesos, de modo que el modelo hay que entrenarlo antes de usarlo.
Este módulo no lo entrena: consume los pesos de un entrenamiento ya hecho y las
dos codificaciones que producen los propios scripts de los autores, y escribe la
actividad predicha de cada candidato junto a la que predice ADAPT.

Un aviso que conviene leer antes que las cifras: **los datos de entrenamiento de
Fu salen de Metsky et al. 2022**, que es el mismo trabajo del que sale el
predictor de ADAPT. Las dos puntuaciones no son dos fuentes independientes de
evidencia; son la misma evidencia leída con dos arquitecturas. Que coincidan no
confirma nada por partida doble, y donde discrepan lo que se ve es la diferencia
entre los modelos, no entre dos experimentos.

Preparación, fuera de este repositorio porque usa código de terceros:

    git clone https://github.com/Drjiashun/Dual-Branch-Neural-Network_Cas13a
    # extraer data/LwaCas13a_Regression_Data.rar
    python code/LwaCas13a_Regression_Model.py      # guarda los pesos
    # codificar nuestras guías con sus dos scripts, tal cual

    python workflow/31_fu_activity.py --predicciones RUTA.csv [--config RUTA]
"""
from __future__ import annotations

import argparse
import csv
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import die, log, stage_dir, load_config  # noqa: E402


def leer(p: Path, sep: str = "\t") -> list:
    if not p.is_file():
        return []
    with open(p, newline="") as fh:
        return list(csv.DictReader(fh, delimiter=sep))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--predicciones", type=Path, required=True,
                    help="CSV con gen, rango y actividad_fu")
    ap.add_argument("--pearson-validacion", type=float, default=None,
                    help="correlación del modelo en validación, para dejarla "
                         "escrita junto a las predicciones")
    ap.add_argument("--epocas", type=int, default=None,
                    help="épocas entrenadas, por la misma razón")
    ap.add_argument("--config", type=Path, default=None)
    args = ap.parse_args()
    cfg = load_config(args.config)
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "31_fu_activity")

    fu = {(r["gen"], r["rango"]): float(r["actividad_fu"])
          for r in leer(args.predicciones, ",")}
    if not fu:
        die(f"sin predicciones en {args.predicciones}")

    tgt = {(r["gene"], r["rango"]): r
           for r in leer(data / "06_design" / "targets.tsv")}
    alt = {(r["gen"], r["rango"]): r
           for r in leer(data / "09_report" / "alternativas.tsv")}
    car = {(r["gen"], r["rango"]): r
           for r in leer(data / "30_activity" / "caracteristicas.tsv")}

    filas = []
    for (gen, rango), act in fu.items():
        t = tgt.get((gen, rango), {})
        a = alt.get((gen, rango), {})
        c = car.get((gen, rango), {})
        filas.append({
            "gen": gen, "rango": rango,
            "en_el_panel": a.get("en_el_panel", ""),
            "actividad_fu": round(act, 4),
            "actividad_adapt": t.get("actividad_esperada", ""),
            "homopolimero": c.get("homopolimero", ""),
            "cobertura_escala_pct": a.get("cobertura_escala_pct", ""),
            "margen": a.get("margen", ""),
        })
    filas.sort(key=lambda x: (x["gen"], int(x["rango"])))

    # ¿ordenan igual las dos puntuaciones? Spearman a mano, sin dependencias
    pares = [(f["actividad_fu"], float(f["actividad_adapt"]))
             for f in filas if f["actividad_adapt"]]
    rho = ""
    if len(pares) > 2:
        def rangos(v):
            orden = sorted(range(len(v)), key=lambda i: v[i])
            r = [0.0] * len(v)
            for pos, i in enumerate(orden):
                r[i] = pos + 1
            return r
        rf, ra = rangos([p[0] for p in pares]), rangos([p[1] for p in pares])
        n = len(pares)
        d2 = sum((x - y) ** 2 for x, y in zip(rf, ra))
        rho = round(1 - 6 * d2 / (n * (n * n - 1)), 3)

    campos = list(filas[0].keys())
    with open(out / "actividad_fu.tsv", "w", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                           fieldnames=campos)
        w.writeheader()
        w.writerows(filas)

    nota = out / "modelo.txt"
    with open(nota, "w") as fh:
        fh.write("Modelo de dos ramas de Fu et al. 2025, entrenado aquí "
                 "porque los autores publican arquitectura y datos, no "
                 "pesos.\n")
        if args.epocas:
            fh.write(f"Épocas entrenadas: {args.epocas}\n")
        if args.pearson_validacion:
            fh.write(f"Pearson en validación: {args.pearson_validacion}\n")
        fh.write("Datos de entrenamiento: Metsky et al. 2022, los mismos de "
                 "los que sale el predictor de ADAPT.\n")
        fh.write("Por tanto las dos puntuaciones no son evidencia "
                 "independiente.\n")

    log(f"  {len(filas)} candidatos puntuados")
    if rho != "":
        log(f"  Spearman entre Fu y ADAPT: {rho}")
        if abs(rho) < 0.3:
            log("    las dos puntuaciones ordenan los candidatos de forma "
                "muy distinta")
    panel = [f for f in filas if f["en_el_panel"] == "si"]
    if panel:
        log("\n  los del panel, por actividad de Fu:")
        for f in sorted(panel, key=lambda x: -x["actividad_fu"]):
            mejores = [g for g in filas if g["gen"] == f["gen"]
                       and g["actividad_fu"] > f["actividad_fu"]]
            marca = (f"  <- {len(mejores)} de su gen puntúan más alto"
                     if mejores else "  <- el más alto de su gen")
            log(f"    {f['gen']:<6} r{f['rango']:<3} {f['actividad_fu']:>8}"
                f"{marca}")
    med = st.median([f["actividad_fu"] for f in filas])
    log(f"\n  mediana del conjunto: {round(med, 4)}")
    log(f"  escrito {out / 'actividad_fu.tsv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
