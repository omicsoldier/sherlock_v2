#!/usr/bin/env python3
"""Las características que gobiernan la actividad de Cas13a, en los 34 aptos.

Fu et al. 2025 (doi:10.1021/acs.jcim.4c02438) entrenan una red de dos ramas que
supera a los modelos basados solo en secuencia, y con SHAP e Integrated
Gradients identifican qué pesa: la composición de la secuencia, el tipo y la
frecuencia de los desajustes, y la región del sitio flanqueante del
protoespaciador. Su código no se pudo traer a esta sesión, de modo que aquí no
se ejecuta su modelo ni se finge hacerlo; lo que se hace es medir esas tres
familias de características en cada candidato y ponerlas junto a la actividad
que predice ADAPT, para ver si las dos lecturas apuntan al mismo sitio.

El valor está en los desacuerdos: una guía que ADAPT puntúa alto y cuyas
características dicen lo contrario es una guía que conviene mirar antes de
pedirla, y el panel lleva alternativas para eso (D52).

    python workflow/30_activity_features.py [--config RUTA]
"""
from __future__ import annotations

import argparse
import csv
import statistics as st
import sys
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import die, log, revcomp, stage_dir, load_config  # noqa: E402

# Las regiones funcionales del spacer, de Leski et al. 2023 (PMID 37081092).
REGIONES = {
    "interruptor HEPN (5-8)": range(5, 9),
    "semilla central (8-16)": range(8, 17),
}
# Un PFS de G desfavorece el corte en LwaCas13a (Abudayyeh et al. 2017).
PFS_MALO = "G"


def composicion(s: str) -> Dict[str, float]:
    """Composición del spacer: lo primero que pesa en el modelo de Fu."""
    n = len(s) or 1
    d = {b: 100 * s.count(b) / n for b in "ACGU"}
    d["purinas"] = d["A"] + d["G"]
    # Tramo de una sola base más largo: un poli-U largo termina la
    # transcripción de T7 antes de tiempo y un poli-A aparea consigo mismo.
    mejor = act = 1
    for a, b in zip(s, s[1:]):
        act = act + 1 if a == b else 1
        mejor = max(mejor, act)
    d["homopolimero"] = mejor if s else 0
    return d


def desajustes(spacer_dna: str, seqs: List[str]) -> Dict[str, object]:
    """Tipo y frecuencia de los desajustes frente a la población blanco.

    Lo que el modelo de Fu pondera no es solo cuántos desajustes hay, sino de
    qué tipo son y dónde caen. Aquí se miden contra las secuencias del propio
    gen: un candidato con desajustes frente a su blanco pierde señal justo en
    los aislados que peor cubre.
    """
    probe = revcomp(spacer_dna)
    L = len(probe)
    cuentas: Dict[str, int] = {}
    posiciones: List[int] = []
    perfectos = 0
    for s in seqs:
        mejor = None
        for i in range(len(s) - L + 1):
            trozo = s[i:i + L]
            d = [(j, probe[j], trozo[j]) for j in range(L)
                 if probe[j] != trozo[j]]
            if mejor is None or len(d) < len(mejor):
                mejor = d
                if not d:
                    break
        if mejor is None:
            continue
        if not mejor:
            perfectos += 1
            continue
        for j, a, b in mejor:
            # posición en el spacer, contada desde su extremo 5'
            posiciones.append(L - j)
            cuentas[f"{a}>{b}"] = cuentas.get(f"{a}>{b}", 0) + 1
    out: Dict[str, object] = {
        "secuencias_sin_desajuste_pct":
            f"{100 * perfectos / len(seqs):.2f}" if seqs else "",
        "desajustes_totales": len(posiciones),
    }
    if cuentas:
        top = sorted(cuentas.items(), key=lambda x: -x[1])[:3]
        out["tipos_mas_frecuentes"] = "; ".join(f"{k} x{v}" for k, v in top)
    else:
        out["tipos_mas_frecuentes"] = "ninguno"
    if posiciones:
        out["desajuste_mediana_pos"] = round(st.median(posiciones), 1)
        tocadas = [n for n, r in REGIONES.items()
                   if any(p in r for p in posiciones)]
        out["regiones_criticas_tocadas"] = "; ".join(tocadas) or "ninguna"
    else:
        out["desajuste_mediana_pos"] = ""
        out["regiones_criticas_tocadas"] = "ninguna"
    return out


def leer(p: Path, sep: str = "\t") -> List[dict]:
    if not p.is_file():
        return []
    with open(p, newline="") as fh:
        return list(csv.DictReader(fh, delimiter=sep))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=None)
    args = ap.parse_args()
    cfg = load_config(args.config)
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "30_activity")

    esp = leer(data / "08_specificity" / "specificity.tsv")
    if not esp:
        die("falta data/08_specificity/specificity.tsv: ejecuta el módulo 08")
    alt = {(r["gen"], r["rango"]): r
           for r in leer(data / "09_report" / "alternativas.tsv")}
    tgt = {(r["gene"], r["rango"]): r
           for r in leer(data / "06_design" / "targets.tsv")}
    minm = int(cfg["report"]["min_margen_spacer"])

    # las secuencias de cada gen, para medir desajustes contra la población
    cds: Dict[str, List[str]] = {}
    for g in {r["gene"] for r in esp}:
        f = data / "03_cds" / f"{g}.fasta"
        if not f.is_file():
            continue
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
        cds[g] = [s.upper() for s in seqs]

    filas = []
    log("Características de actividad de los candidatos aptos\n")
    for r in esp:
        if r["veredicto"] == "RIESGO":
            continue
        mm = r.get("spacer_min_desajustes", "")
        if not mm.lstrip("-").isdigit() or int(mm) < minm:
            continue
        gen, rango = r["gene"], r["rango"]
        t = tgt.get((gen, rango), {})
        # el blanco es lo que ADAPT escribe; el spacer es su complemento
        # reverso (D01), y es el spacer lo que se mide
        blanco = (t.get("secuencia_blanco") or "").upper()
        if not blanco:
            continue
        spacer = revcomp(blanco)
        comp = composicion(spacer.replace("T", "U"))
        des = desajustes(spacer, cds.get(gen, []))
        a = alt.get((gen, rango), {})
        pfs = (r.get("pfs_1") or t.get("pfs_1") or "").upper()
        filas.append({
            "gen": gen, "rango": rango,
            "en_el_panel": a.get("en_el_panel", ""),
            "actividad_adapt": t.get("actividad_esperada", ""),
            "gc_pct": f"{comp['G'] + comp['C']:.1f}",
            "purinas_pct": f"{comp['purinas']:.1f}",
            "homopolimero": comp["homopolimero"],
            "pfs": pfs or "?",
            "pfs_desfavorable": "si" if pfs == PFS_MALO else "no",
            **des,
        })

    if not filas:
        die("no hay candidatos aptos que medir")

    filas.sort(key=lambda x: (x["gen"], int(x["rango"])))
    campos = list(filas[0].keys())
    with open(out / "caracteristicas.tsv", "w", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                           fieldnames=campos)
        w.writeheader()
        w.writerows(filas)

    log(f"  {len(filas)} candidatos medidos")
    malos = [f for f in filas if f["pfs_desfavorable"] == "si"]
    log(f"  PFS desfavorable (G): {len(malos)}")
    homo = [f for f in filas if int(f["homopolimero"]) >= 5]
    if homo:
        log(f"  homopolímero de 5 o más: {len(homo)}")
        for f in homo:
            log(f"    {f['gen']} r{f['rango']}: {f['homopolimero']} bases"
                + ("  (en el panel)" if f["en_el_panel"] == "si" else ""))
    crit = [f for f in filas if f["regiones_criticas_tocadas"] != "ninguna"]
    if crit:
        log(f"  con desajustes en regiones críticas: {len(crit)}")
    log(f"\n  escrito {out / 'caracteristicas.tsv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
