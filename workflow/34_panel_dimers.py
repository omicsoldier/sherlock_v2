#!/usr/bin/env python3
"""La matriz de dímeros de todo el panel, no oligo por oligo.

AOAC Appendix Q (doi:10.1093/jaoacint/qsaa045) es la única guía formal de diseño
in silico que existe para ensayos moleculares, y pide tres cosas que este
pipeline no hacía: comprobar **todas** las interacciones posibles entre los
oligos del panel, calcular la hibridación cruzada de cada partidor contra cada
amplicón, y verificar que el control positivo sea compatible con los singleplex.
Hasta aquí solo se arrastraba el porcentaje de dimerización por partidor que da
PrimedRPA, que es una cifra por oligo y no dice nada de lo que pasa cuando los 24
comparten un tubo.

Dos decisiones de método que cambian el resultado:

- **Parámetros de DNA para los partidores.** Con los de RNA, que son los de
  ViennaRNA por defecto, un par del panel da -10,00 kcal/mol y con los de DNA
  -7,20: un 39 % de sobreestimación. Los crRNA sí son RNA y van con los suyos.
- **Lo que importa no es la energía sino dónde cae el apareamiento.** Appendix Q
  lo dice de otro modo: "un desajuste de dos bases en el extremo 3' del partidor
  hará fracasar la PCR". Un dímero fuerte en mitad del oligo consume partidor; uno
  débil que ocupe el extremo 3' impide la extensión. Por eso cada par se reporta
  con su energía Y con si toca los últimos 3 nt de algún partidor.

Las parejas crRNA-partidor se miden, pero son híbridos RNA-DNA y ViennaRNA no los
modela: su energía queda marcada como no fiable y solo se usa la geometría.

    python workflow/34_panel_dimers.py [--config RUTA] [--umbral -9.0]
"""
from __future__ import annotations

import argparse
import csv
import re
import subprocess
import sys
from itertools import combinations_with_replacement
from pathlib import Path
from typing import List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import die, leer_tsv, log, stage_dir, load_config  # noqa: E402

def _par_dna() -> Optional[Path]:
    """Dónde está la tabla termodinámica de ADN de ViennaRNA, si está.

    Estaba fijada a `/opt/mm/envs/sherlock/...`, que es el contenedor donde se
    escribió el módulo. En cualquier otra máquina el fichero no existe, así que
    `is_file()` daba falso y RNAduplex calculaba oligos de ADN con los parámetros
    de ARN **sin decir una palabra**: en la máquina del proyecto gluD_fw1 consigo
    mismo salía a -27,60 kcal/mol donde con la tabla correcta son -17,90, y la
    lista de dímeros críticos pasaba de 2 a 36. Un módulo que decide si los oligos
    conviven en el tubo no puede calcular con la tabla equivocada en silencio
    (D127).
    """
    import os
    import shutil
    rel = "share/ViennaRNA/dna_mathews2004.par"
    cands = []
    # Junto al RNAduplex que se va a usar, que es lo que de verdad importa.
    exe = shutil.which("RNAduplex")
    if exe:
        cands.append(Path(exe).resolve().parent.parent / rel)
    for base in (os.environ.get("CONDA_PREFIX"), "/opt/mm/envs/sherlock",
                 "/usr", "/usr/local"):
        if base:
            cands.append(Path(base) / rel)
    home = Path.home()
    for env in ("miniconda3", "anaconda3", "micromamba"):
        cands.append(home / env / "envs/sherlock" / rel)
    for c in cands:
        if c.is_file():
            return c
    return None


PAR_DNA = _par_dna()
NT_3P = 3          # cuántas bases del extremo 3' cuentan como "el extremo"


def duplex(a: str, b: str, dna: bool) -> Optional[Tuple[float, str, str]]:
    """Energía y coordenadas del mejor dúplex entre dos oligos."""
    cmd = ["RNAduplex"]
    if dna and PAR_DNA is not None:
        cmd += ["-P", str(PAR_DNA)]
    r = subprocess.run(cmd, input=f"{a}\n{b}\n", capture_output=True, text=True)
    ln = [x for x in r.stdout.strip().splitlines() if "(" in x]
    if not ln:
        return None
    m = re.match(r"(\S+)\s+(\d+),(\d+)\s*:\s*(\d+),(\d+)\s*\(\s*(-?[\d.]+)\)",
                 ln[-1].strip())
    if not m:
        return None
    ini_a, fin_a, ini_b, fin_b = (int(m.group(i)) for i in (2, 3, 4, 5))
    return float(m.group(6)), f"{ini_a}-{fin_a}", f"{ini_b}-{fin_b}"


def toca_3p(coord: str, largo: int) -> bool:
    """¿El apareamiento alcanza los últimos NT_3P nucleótidos del oligo?"""
    try:
        fin = int(coord.split("-")[1])
    except (IndexError, ValueError):
        return False
    return fin > largo - NT_3P


def _en_el_t7(oligo: dict, region: str, t7: str) -> bool:
    """True si la región apareada de este oligo queda dentro del promotor T7.

    Solo se aplica a los partidores forward, que son los que lo llevan. La región
    viene como "inicio-fin" en base 1 sobre la secuencia del oligo.
    """
    if not t7 or oligo.get("clase") != "fw":
        return False
    if not oligo["seq"].upper().startswith(t7):
        return False
    try:
        ini, fin = (int(v) for v in str(region).split("-")[:2])
    except (ValueError, TypeError):
        return False
    return fin <= len(t7)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--umbral", type=float, default=-9.0,
                    help="energía a partir de la cual un dímero se reporta")
    ap.add_argument("--config", type=Path, default=None)
    args = ap.parse_args()
    cfg = load_config(args.config)
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "34_panel_dimers")

    sint = leer_tsv(data / "09_report" / "sintesis.tsv")
    if not sint:
        die("falta data/09_report/sintesis.tsv: ejecuta antes el módulo 09")

    # todos los oligos del panel, con su química
    oligos: List[dict] = []
    for r in sint:
        es_crrna = "crRNA" in r["tipo"] or "crrna" in r["tipo"]
        oligos.append({"nombre": r["nombre"], "gen": r["gen"],
                       "seq": r["secuencia"].upper(),
                       "quimica": "RNA" if es_crrna else "DNA",
                       "clase": "crRNA" if es_crrna else (
                           "fw" if "fw" in r["tipo"] else "rv")})
    # y el reportero, que comparte tubo con todo
    rep = cfg.get("oligos", {}).get("reportero")
    if rep:
        oligos.append({"nombre": "reportero", "gen": "-", "seq": rep.upper(),
                       "quimica": "RNA", "clase": "reportero"})
    formato = str(cfg.get("proyecto", {}).get("formato", "multiplex")).lower()
    log(f"Oligos en la matriz: {len(oligos)}   ·   formato: {formato}")
    # Sin esta línea, una máquina sin la tabla de ADN calcula con la de ARN y
    # nada lo indica. Las cifras cambian casi al doble, así que el aviso va
    # arriba, donde se leen.
    if PAR_DNA is None:
        log("")
        log("  AVISO: no se encontró dna_mathews2004.par, así que los dúplex de")
        log("  ADN se calculan con los parámetros de ARN. Las energías salen")
        log("  bastante más negativas de lo que corresponde y no son comparables")
        log("  con las de una máquina que sí tenga la tabla. Instálala con")
        log("  `conda install -c bioconda viennarna` en el entorno sherlock.")
    else:
        log(f"  tabla de ADN: {PAR_DNA}")
    if formato == "singleplex":
        log("  en singleplex solo coexisten los oligos de un mismo canal, más el")
        log("  reportero, que va en todos: los pares entre canales distintos se")
        log("  marcan pero no cuentan como hallazgo (D112).")

    t7 = str(cfg["oligos"].get("t7_promoter", "")).upper()

    def coexisten(a: dict, b: dict) -> bool:
        """Si los dos oligos llegan a encontrarse en algún tubo."""
        if formato != "singleplex":
            return True
        # El reportero comparte tubo con todo; el resto, solo dentro de su gen.
        return (a["gen"] == b["gen"] or "-" in (a["gen"], b["gen"]))

    filas = []
    for x, y in combinations_with_replacement(oligos, 2):
        dna = x["quimica"] == "DNA" and y["quimica"] == "DNA"
        hibrido = x["quimica"] != y["quimica"]
        d = duplex(x["seq"], y["seq"], dna)
        if not d:
            continue
        dg, ca, cb = d
        t3 = ((x["clase"] in ("fw", "rv") and toca_3p(ca, len(x["seq"])))
              or (y["clase"] in ("fw", "rv") and toca_3p(cb, len(y["seq"]))))
        juntos = coexisten(x, y)
        # ¿El apareamiento cae en el promotor T7 que todos los forward llevan?
        # Los seis fw comparten sus primeros 28 nt, así que cualquier pareja de
        # ellos hibrida por construcción y no por su diseño. Sin distinguirlo, la
        # lista de críticos salía con 36 entradas de las que 11 eran ese artefacto
        # y nada decía cuáles. El T7 es obligatorio en RT-RPA, de modo que esos
        # pares no se arreglan cambiando un partidor: o se acepta el formato o se
        # cambia el formato (D126).
        en_t7 = _en_el_t7(x, ca, t7) and _en_el_t7(y, cb, t7)
        filas.append({
            "oligo_a": x["nombre"], "oligo_b": y["nombre"],
            "mismo_canal": "si" if x["gen"] == y["gen"] else "no",
            "coexisten": "si" if juntos else "no",
            "dg_kcal_mol": f"{dg:.2f}",
            "energia_fiable": "no (híbrido RNA-DNA)" if hibrido else "si",
            "toca_extremo_3p": "si" if t3 else "no",
            "apareamiento_en_el_T7": "si" if en_t7 else "no",
            "region_a": ca, "region_b": cb,
        })

    campos = list(filas[0].keys())
    with open(out / "dimeros.tsv", "w", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                           fieldnames=campos)
        w.writeheader()
        w.writerows(sorted(filas, key=lambda f: float(f["dg_kcal_mol"])))

    # --- el plegado de cada amplicón ---
    ol = leer_tsv(data / "07_oligos" / "oligos.tsv")
    # el amplicón se reconstruye del CDS de referencia con las coordenadas que
    # el módulo 07 guarda; no hay una columna con su secuencia
    refs: dict = {}

    def cds_ref(gen: str) -> str:
        if gen not in refs:
            f = data / "03_cds" / f"{gen}.fasta"
            seqs, buf = [], []
            if f.is_file():
                for ln in open(f):
                    if ln.startswith(">"):
                        if buf:
                            seqs.append("".join(buf))
                        buf = []
                    else:
                        buf.append(ln.strip())
                if buf:
                    seqs.append("".join(buf))
            refs[gen] = max(seqs, key=len).upper() if seqs else ""
        return refs[gen]

    amp = []
    for r in ol:
        ref = cds_ref(r["gene"])
        try:
            i = int(r["amplicon_ref_inicio"]) - 1
            j = int(r["amplicon_ref_fin"])
        except (KeyError, ValueError):
            continue
        s = ref[i:j].upper() if ref and 0 <= i < j <= len(ref) else ""
        if len(s) < 40:
            continue
        p = subprocess.run(["RNAfold", "--noPS", "-P", str(PAR_DNA)]
                           if PAR_DNA.is_file() else ["RNAfold", "--noPS"],
                           input=s, capture_output=True, text=True)
        lns = [x for x in p.stdout.strip().splitlines() if "(" in x]
        if not lns:
            continue
        dg = float(lns[-1].rsplit("(", 1)[1].rstrip(")").strip())
        amp.append({"gen": r["gene"], "rango": r["rango"], "largo": len(s),
                    "dg_plegado": f"{dg:.2f}",
                    "dg_por_100nt": f"{100 * dg / len(s):.2f}"})
    if amp:
        with open(out / "amplicones.tsv", "w", newline="") as fh:
            w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                               fieldnames=list(amp[0].keys()))
            w.writeheader()
            w.writerows(amp)

    # --- lo que hay que mirar ---
    fiables = [f for f in filas if f["energia_fiable"] == "si"]
    duros = [f for f in fiables if f["toca_extremo_3p"] == "si"]
    fuertes = [f for f in fiables
               if float(f["dg_kcal_mol"]) <= args.umbral]
    log(f"  pares evaluados: {len(filas)} ({len(fiables)} con energía fiable)")
    log(f"  más fuertes que {args.umbral} kcal/mol: {len(fuertes)}")
    log(f"  que tocan un extremo 3' de partidor: {len(duros)}")
    # Un dímero duro entre oligos que nunca comparten tubo no es un hallazgo:
    # se queda en el fichero pero no se cuenta (D112).
    criticos = [f for f in duros if float(f["dg_kcal_mol"]) <= args.umbral
                and f["coexisten"] == "si"]
    descartados = [f for f in duros if float(f["dg_kcal_mol"]) <= args.umbral
                   and f["coexisten"] == "no"]
    if descartados:
        log(f"  {len(descartados)} par(es) duro(s) entre canales que no "
            "coexisten en singleplex: quedan en el fichero, no cuentan")
    if criticos:
        log("\n  CRÍTICOS (fuertes y en el extremo 3'):")
        for f in sorted(criticos, key=lambda x: float(x["dg_kcal_mol"])):
            log(f"    {f['oligo_a']:<16} + {f['oligo_b']:<16} "
                f"{f['dg_kcal_mol']:>7} kcal/mol  canal "
                f"{'mismo' if f['mismo_canal']=='si' else 'distinto'}")
    else:
        log("\n  ningún par es fuerte Y toca un extremo 3' a la vez")
    if amp:
        peor = min(amp, key=lambda a: float(a["dg_plegado"]))
        log(f"\n  amplicón más estructurado: {peor['gen']} r{peor['rango']}, "
            f"{peor['dg_plegado']} kcal/mol en {peor['largo']} nt")
    log(f"\n  escrito {out / 'dimeros.tsv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
