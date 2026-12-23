#!/usr/bin/env python3
"""¿Se pliega bien el crRNA completo?

El crRNA no es una secuencia cualquiera: el direct repeat forma una horquilla
que la enzima reconoce para cargar la guía, y el spacer tiene que quedar
disponible para aparearse con el RNA diana. Si al unir ambos el spacer se
aparea con el repeat, o consigo mismo, el crRNA puede no cargarse o no
reconocer su blanco, por mucho que el spacer sea perfecto sobre el papel.

El pipeline no comprobaba esto en ningún punto. El módulo 05 mide la
accesibilidad del RNA DIANA, que es otra cosa: allí se pregunta si el sitio del
transcrito está libre; aquí, si la propia guía está bien formada.

Qué mide, con RNAfold (Lorenz et al. 2011, doi:10.1186/1748-7188-6-26):

  1. La horquilla del repeat. Se pliega el repeat solo, para tener su
     estructura de referencia, y se compara con la que adopta dentro del crRNA
     completo. Lo que importa no es que la energía cambie, sino que las
     posiciones apareadas sigan apareadas.

  2. El spacer libre. Cuántas de sus 28 bases quedan sin aparear en el crRNA
     completo. Un spacer muy plegado sobre sí mismo compite con el apareamiento
     a la diana.

  3. Apareamientos cruzados entre spacer y repeat, que son los que deforman la
     horquilla.

No decide nada por sí solo: ordena los candidatos por un criterio que antes no
se miraba y avisa de los que conviene mirar dos veces antes de sintetizar.
"""
import argparse
import csv
import subprocess
import sys
from pathlib import Path

from common import die, load_config, log, stage_dir


def fold(seq):
    """Estructura de mínima energía, en notación de paréntesis."""
    pr = subprocess.run(["RNAfold", "--noPS"], input=seq + "\n",
                        capture_output=True, text=True, timeout=120)
    if pr.returncode != 0:
        die(f"RNAfold falló: {pr.stderr.strip()}")
    lineas = pr.stdout.strip().splitlines()
    if len(lineas) < 2:
        die(f"RNAfold devolvió algo inesperado: {pr.stdout!r}")
    est = lineas[1].rsplit(" (", 1)[0].strip()
    try:
        e = float(lineas[1].rsplit("(", 1)[1].rstrip(")").strip())
    except (IndexError, ValueError):
        e = 0.0
    return est, e


def pares(est):
    """Las parejas de bases de una estructura, como diccionario i->j."""
    pila, out = [], {}
    for i, c in enumerate(est):
        if c == "(":
            pila.append(i)
        elif c == ")":
            if pila:
                j = pila.pop()
                out[j] = i
                out[i] = j
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config")
    args = ap.parse_args()
    cfg = load_config(args.config) if args.config else load_config()
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "13_folding")
    dr = cfg["oligos"]["direct_repeat"].upper().replace("T", "U")

    # la horquilla del repeat solo: la referencia contra la que se compara
    est_dr, e_dr = fold(dr)
    p_dr = pares(est_dr)
    apareadas_dr = {i for i in range(len(dr)) if i in p_dr}
    log(f"direct repeat solo ({len(dr)} nt), ΔG = {e_dr:.2f} kcal/mol")
    log(f"  {est_dr}")
    log(f"  {len(apareadas_dr)} de {len(dr)} bases apareadas\n")

    f_ol = data / "07_oligos" / "oligos.tsv"
    if not f_ol.exists():
        die("falta data/07_oligos/oligos.tsv: ejecuta antes 07_oligos.py")

    filas = []
    for r in csv.DictReader(open(f_ol), delimiter="\t"):
        crrna = r["crRNA"].upper().replace("T", "U")
        if not crrna.startswith(dr):
            log(f"{r['gene']} rango {r['rango']}: el crRNA no empieza por el "
                f"repeat configurado; se omite")
            continue
        spacer = crrna[len(dr):]
        est, e = fold(crrna)
        p = pares(est)

        # 1. ¿la horquilla del repeat sobrevive?
        conservadas = sum(1 for i in apareadas_dr
                          if i in p and p[i] == p_dr[i])
        frac_horquilla = conservadas / len(apareadas_dr) if apareadas_dr else 0

        # 2. ¿cuánto del spacer queda libre?
        ini_sp = len(dr)
        libres = sum(1 for i in range(ini_sp, len(crrna)) if i not in p)
        frac_libre = libres / len(spacer) if spacer else 0

        # 3. apareamientos entre spacer y repeat
        cruzados = sum(1 for i in range(ini_sp, len(crrna))
                       if i in p and p[i] < ini_sp)

        avisos = []
        if frac_horquilla < 0.8:
            avisos.append(f"la horquilla del repeat se deforma "
                          f"({frac_horquilla*100:.0f}% conservada)")
        if cruzados > 0:
            avisos.append(f"{cruzados} bases del spacer se aparean con el repeat")
        if frac_libre < 0.5:
            avisos.append(f"solo el {frac_libre*100:.0f}% del spacer queda libre")

        filas.append({
            "gene": r["gene"], "rango": r["rango"],
            "dG_crRNA": f"{e:.2f}",
            "horquilla_conservada": f"{frac_horquilla:.3f}",
            "spacer_libre": f"{frac_libre:.3f}",
            "spacer_libre_nt": libres,
            "cruzados_spacer_repeat": cruzados,
            "avisos": "; ".join(avisos),
            "veredicto": "revisar" if avisos else "ok",
            "estructura": est})

    if not filas:
        die("no se evaluó ningún crRNA")

    f_out = out / "folding.tsv"
    campos = list(filas[0].keys())
    with open(f_out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=campos, delimiter="\t")
        w.writeheader()
        w.writerows(filas)

    print()
    print(f"{'gen':<7} {'rango':>5} {'ΔG':>8} {'horquilla':>10} "
          f"{'spacer libre':>13} {'cruces':>7}  veredicto")
    for f in sorted(filas, key=lambda x: (x["gene"], int(x["rango"]))):
        print(f"{f['gene']:<7} {f['rango']:>5} {f['dG_crRNA']:>8} "
              f"{float(f['horquilla_conservada'])*100:>9.0f}% "
              f"{f['spacer_libre_nt']:>8}/28 nt "
              f"{f['cruzados_spacer_repeat']:>7}  {f['veredicto']}")
        if f["avisos"]:
            print(f"        {f['avisos']}")
    n_mal = sum(1 for f in filas if f["veredicto"] == "revisar")
    print(f"\n{len(filas)} crRNA evaluados, {n_mal} para revisar")
    print(f"escrito en {f_out}")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    raise SystemExit(main())
