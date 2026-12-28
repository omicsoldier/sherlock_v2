#!/usr/bin/env python3
"""Las comprobaciones que son de Cas13a y no de PCR.

El módulo 34 trae la matriz de dímeros que pide AOAC Appendix Q, pero esa guía
está escrita para PCR: su criterio duro es el apareamiento en el extremo 3' del
partidor, porque es de ahí de donde extiende la polimerasa. En un ensayo SHERLOCK
hay tres cosas que ese marco no mira y que sí deciden si el ensayo funciona.

**1. El reportero.** Cas13a corta en trans cualquier RNA del tubo una vez
activada, y el reportero de este sistema es poli-U. Un spacer rico en A
hibridaría con él y lo cortaría **en cis**, dando señal sin diana: un falso
positivo que la actividad colateral no explica y que ningún análisis de partidores
detecta.

**2. El direct repeat compartido.** Los once crRNA llevan los mismos 36 nt. Si
esos nucleótidos se aparean entre moléculas en vez de plegarse cada uno sobre sí
mismo, juntar crRNA en un tubo hace que se secuestren mutuamente.

**3. La concentración, que es lo que decide si 1 y 2 importan.** Comparar la
energía de un dímero con la suma de los monómeros plegados **siempre** favorece
al dímero: dos moléculas juntas tienen más nucleótidos disponibles para aparearse
que separadas. Hacerlo así da que los 55 pares de crRNA del panel "prefieren
dimerizar", lo cual es un artefacto del método y no un hallazgo. Lo que hay que
calcular es la fracción de equilibrio a la concentración del ensayo, que para
SHERLOCK son decenas de nanomolar.

    python workflow/35_crrna_interference.py [--config RUTA] [--nm 45]
"""
from __future__ import annotations

import argparse
import csv
import subprocess
import sys
import tempfile
from itertools import combinations
from pathlib import Path
from typing import Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import die, leer_tsv, log, stage_dir, load_config  # noqa: E402

# El reportero canónico de LwaCas13a en SHERLOCK: poli-U corto con fluoróforo y
# apagador. Lo que importa aquí es el tramo de U, no las modificaciones.
REPORTERO_U = 5


def tramo(seq: str, base: str) -> int:
    mejor = act = 0
    for b in seq:
        act = act + 1 if b == base else 0
        mejor = max(mejor, act)
    return mejor


def fold(s: str) -> float:
    r = subprocess.run(["RNAfold", "--noPS"], input=s,
                       capture_output=True, text=True)
    ln = [x for x in r.stdout.strip().splitlines() if "(" in x]
    return float(ln[-1].rsplit("(", 1)[1].rstrip(")").strip()) if ln else 0.0


def fraccion_dimero(a: str, b: str, molar: float) -> Optional[Tuple[float, float]]:
    """Fracción de monómero y de dímero en el equilibrio, a esa concentración."""
    with tempfile.TemporaryDirectory() as d:
        c = Path(d) / "c.txt"
        c.write_text(f"{molar} {molar}\n")
        r = subprocess.run(
            ["RNAcofold", "--noPS", "-c", "-f", str(c)],
            input=f"{a}&{b}\n", capture_output=True, text=True, cwd=d)
    for ln in r.stdout.strip().splitlines():
        p = ln.split()
        if len(p) >= 7:
            try:
                vals = [float(x) for x in p[:7]]
            except ValueError:
                continue
            ab, aa, bb, ma, mb = vals[2], vals[3], vals[4], vals[5], vals[6]
            return ma + mb, ab + aa + bb
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--nm", type=float, default=45.0,
                    help="concentración de cada crRNA en nanomolar (SHERLOCK "
                         "trabaja entre 22,5 y 45)")
    ap.add_argument("--config", type=Path, default=None)
    args = ap.parse_args()
    cfg = load_config(args.config)
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "35_crrna_interference")
    dr = cfg["oligos"]["direct_repeat"].upper()
    molar = args.nm * 1e-9

    sint = leer_tsv(data / "09_report" / "sintesis.tsv")
    if not sint:
        die("falta data/09_report/sintesis.tsv: ejecuta antes el módulo 09")
    guias = [r for r in sint
             if "crRNA" in r["tipo"] or "crrna" in r["tipo"]]
    if not guias:
        die("no hay crRNA en el panel")

    # --- 1. riesgo de cortar el reportero en cis ---
    filas_rep = []
    for r in guias:
        sp = r["secuencia"].upper()[len(dr):]
        a_seg = tramo(sp, "A")
        filas_rep.append({
            "oligo": r["nombre"], "gen": r["gen"],
            "a_consecutivas": a_seg,
            "a_pct": f"{100 * sp.count('A') / len(sp):.0f}",
            "aparearia_reportero_polyU": "si" if a_seg >= REPORTERO_U else "no",
        })
    with open(out / "reportero.tsv", "w", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                           fieldnames=list(filas_rep[0].keys()))
        w.writeheader()
        w.writerows(filas_rep)

    riesgo = [f for f in filas_rep
              if f["aparearia_reportero_polyU"] == "si"]
    log(f"1. Corte en cis del reportero poli-U de {REPORTERO_U} nt")
    log(f"   spacers con {REPORTERO_U} o más A seguidas: {len(riesgo)} de "
        f"{len(filas_rep)}")
    if riesgo:
        for f in riesgo:
            log(f"     {f['oligo']}: {f['a_consecutivas']} A seguidas")
    else:
        peor = max(filas_rep, key=lambda f: f["a_consecutivas"])
        log(f"   el peor es {peor['oligo']} con {peor['a_consecutivas']}, "
            f"por debajo del umbral")

    # --- 2 y 3. dimerización a la concentración del ensayo ---
    log(f"\n2. Dimerización a {args.nm:.0f} nM de cada crRNA")
    fr = fraccion_dimero(dr, dr, molar)
    if fr:
        log(f"   el direct repeat consigo mismo: {fr[1] * 100:.3f} % dímero")
    filas_par = []
    for a, b in combinations(guias, 2):
        sa, sb = a["secuencia"].upper(), b["secuencia"].upper()
        f = fraccion_dimero(sa, sb, molar)
        if not f:
            continue
        filas_par.append({
            "oligo_a": a["nombre"], "oligo_b": b["nombre"],
            "mismo_canal": "si" if a["gen"] == b["gen"] else "no",
            "monomero_pct": f"{f[0] * 100:.3f}",
            "dimero_pct": f"{f[1] * 100:.3f}",
        })
    if filas_par:
        with open(out / "pares_crrna.tsv", "w", newline="") as fh:
            w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                               fieldnames=list(filas_par[0].keys()))
            w.writeheader()
            w.writerows(sorted(filas_par,
                               key=lambda x: -float(x["dimero_pct"])))
        peor = max(filas_par, key=lambda x: float(x["dimero_pct"]))
        altos = [f for f in filas_par if float(f["dimero_pct"]) >= 1.0]
        log(f"   pares de crRNA evaluados: {len(filas_par)}")
        log(f"   el peor: {peor['oligo_a']} + {peor['oligo_b']}, "
            f"{peor['dimero_pct']} % dímero")
        log(f"   pares con 1 % o más de dímero: {len(altos)}")

        # Cuando un oligo sale en casi todos los pares malos, el problema es él y
        # no la combinación: cambiarlo arregla la lista entera, mientras que leer
        # los pares de uno en uno no lleva a ninguna parte. En la máquina del
        # proyecto tcdC_crRNA_b encabezaba los ocho peores, con todos los demás
        # crRNA, entre el 24,8 y el 27,4 % (D128).
        if altos:
            from collections import Counter
            cuenta = Counter()
            for f in altos:
                cuenta[f["oligo_a"]] += 1
                cuenta[f["oligo_b"]] += 1
            reincidentes = [(o, n) for o, n in cuenta.most_common()
                            if n >= max(3, len(altos) // 3)]
            if reincidentes:
                log("")
                log("   oligos que aparecen en varios de esos pares:")
                for o, n in reincidentes:
                    log(f"     {o:<20} en {n} de {len(altos)}")
                # Cuántos pares desaparecen al quitar cada uno, que es la
                # pregunta que se hace quien va a encargar los oligos. Y si dos
                # empatan, se nombran los dos: la versión anterior señalaba al
                # primero que devolvía el contador, así que con tcdA_crRNA_b y
                # tcdC_crRNA_b a 10 de 19 cada uno recomendaba cambiar uno solo,
                # y cambiar uno solo no arregla la lista (D129).
                tope = reincidentes[0][1]
                cabeza = [o for o, n in reincidentes if n == tope]
                if tope >= len(altos) // 2:
                    quien = " y ".join(cabeza)
                    verbo = "dimerizan" if len(cabeza) > 1 else "dimeriza"
                    log(f"   -> {quien} {verbo} con casi todo lo demás: el "
                        "problema son esos oligos y no los pares")
                    juntos = {f"{f['oligo_a']}|{f['oligo_b']}" for f in altos
                              if f["oligo_a"] in cabeza or f["oligo_b"] in cabeza}
                    log(f"      quitando {'los dos' if len(cabeza) > 1 else 'ese'}"
                        f" se van {len(juntos)} de los {len(altos)} pares")
        if not altos:
            log("   -> a la concentración del ensayo nada dimeriza de forma "
                "apreciable")

    log(f"\n  escrito {out / 'pares_crrna.tsv'} y {out / 'reportero.tsv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
