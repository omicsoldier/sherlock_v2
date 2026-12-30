#!/usr/bin/env python3
"""La accesibilidad del sitio en el RNA que Cas13a ve de verdad.

Tres cosas distintas que es fácil confundir:

- El módulo 05 mide con RNAplfold si el sitio está accesible **dentro del gen
  completo**: en tcdB, 7.101 nt. Es el criterio con el que se eligieron los
  candidatos.
- El módulo 34 mide el ΔG de plegamiento del amplicón entero **como ADN**, con
  los parámetros de Mathews 2004 para ADN, que es lo correcto para el producto
  de la RPA.
- Nadie mide si el sitio del crRNA está accesible **dentro del transcrito**.

Y ese tercero es el que decide si hay señal. La reacción es RT → RPA → T7 →
Cas13a: la T7 transcribe el amplicón y nada más, así que la molécula a la que el
crRNA se tiene que unir es un RNA de uno o dos centenares de nucleótidos, no un
tramo de un transcrito de 7 kb. Un sitio que el módulo 05 vio abierto en el
contexto del gen puede quedar secuestrado en una horquilla cuando el único RNA
presente es el amplicón, y entonces el diseño es correcto sobre el papel y el
tubo no da señal.

    python3 workflow/40_transcript_accessibility.py [--config RUTA]

Va después del módulo 09: necesita el panel y los límites de cada amplicón.
"""
from __future__ import annotations

import argparse
import csv
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (die, leer_tsv, load_config, log, read_fasta,  # noqa: E402
                    revcomp, stage_dir)


# La semilla central del spacer, posiciones 9-16 (Leski 2023, Molina Vargas
# 2024), que es lo que de verdad limita la unión.
#
# ORTÓLOGO: esas posiciones se caracterizaron en LbuCas13a — Molina Vargas 2024
# lo dice en su propio resumen — y este ensayo usa LwaCas13a, el de
# pC013-huLwCas13a. Son ortólogos distintos de Cas13a y nadie ha publicado que
# el mapa de posiciones sensibles se transfiera entre ellos: el pipeline lo
# asume y el banco puede desmentirlo (D160).
_SEMILLA = range(9, 17)


def plfold(seq: str, probe: int, workdir: Path) -> List[Optional[float]]:
    """Probabilidad de que cada tramo de `probe` nt esté sin aparear.

    Sin -W ni -L: el transcrito es corto y se pliega entero, que es justo lo que
    se quiere medir. Imponer una ventana aquí reintroduciría el supuesto del
    módulo 05, que es el que este módulo existe para comprobar."""
    cmd = ["RNAplfold", "-u", str(probe)]
    r = subprocess.run(cmd, input=f">t\n{seq}\n", cwd=workdir,
                       capture_output=True, text=True)
    if r.returncode != 0:
        die(f"RNAplfold falló: {r.stderr.strip()[:200]}")
    lunp = workdir / "t_lunp"
    if not lunp.is_file():
        die(f"RNAplfold no produjo {lunp.name}")
    vals: List[Optional[float]] = [None] * (len(seq) + 1)
    for ln in lunp.read_text().splitlines():
        if ln.startswith("#"):
            continue
        campos = ln.split("\t")
        try:
            i = int(campos[0])
        except (ValueError, IndexError):
            continue
        if len(campos) > probe:
            v = campos[probe].strip()
            if v not in ("NA", ""):
                vals[i] = float(v)
    return vals


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config")
    args = ap.parse_args()

    cfg = load_config(Path(args.config) if args.config else None)
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "40_transcript_accessibility")
    dr = cfg["oligos"]["direct_repeat"].replace("U", "T").upper()

    f_ol = data / "07_oligos" / "oligos.tsv"
    if not f_ol.is_file():
        die(f"falta {f_ol}: ejecuta antes el módulo 07")
    f_sint = data / "09_report" / "sintesis.tsv"
    if not f_sint.is_file():
        die(f"falta {f_sint}: ejecuta antes el módulo 09")

    # El sitio de cada crRNA del panel, en la hebra del genoma.
    sitios: Dict[str, str] = {}
    for r in leer_tsv(f_sint):
        if r.get("tipo") in ("crRNA", "crRNA_canal2", "crrna_coctel"):
            seq = r["secuencia"].upper().replace("U", "T")
            spacer = seq[len(dr):] if seq.startswith(dr) else seq
            clave = r["gen"] if r["tipo"] == "crRNA" else f"{r['gen']}:{r['tipo']}"
            sitios[clave] = revcomp(spacer)
    if not sitios:
        die(f"ningún crRNA en {f_sint}")

    # Lo que el módulo 05 midió para el mismo sitio, dentro del gen entero. Sin
    # esto el número de este módulo no significa nada: una probabilidad de que
    # 28 nt consecutivos estén libres es pequeña en cualquier RNA, y lo único
    # que importa es si el transcrito corto la empeora o la mejora.
    en_el_gen: Dict[str, float] = {}
    for g in sorted({k.split(":")[0] for k in sitios}):
        f05 = data / "05_accessibility" / f"{g}.windows.tsv"
        if not f05.is_file():
            continue
        for r in leer_tsv(f05):
            sec = (r.get("secuencia") or "").upper()
            v = r.get("prob_desapareado")
            if not sec or v in ("", "NA", None):
                continue
            for clave, sitio in sitios.items():
                if clave.split(":")[0] == g and sec == sitio:
                    en_el_gen[clave] = float(v)

    refs: Dict[str, str] = {}
    filas: List[dict] = []
    log("Accesibilidad del sitio dentro del transcrito del amplicón\n")

    for r in leer_tsv(f_ol):
        gen = r.get("gene") or r.get("gen")
        try:
            i = int(r["amplicon_ref_inicio"]) - 1
            j = int(r["amplicon_ref_fin"])
        except (KeyError, ValueError):
            continue
        if gen not in refs:
            fa = data / "03_cds" / f"{gen}.fasta"
            if not fa.is_file():
                continue
            seqs = read_fasta(fa)
            ref_acc = cfg["align"]["reference"]
            refs[gen] = next((v.upper() for k, v in seqs.items()
                              if k.startswith(ref_acc)), "")
        ref = refs.get(gen, "")
        if not ref or not (0 <= i < j <= len(ref)):
            continue
        amplicon = ref[i:j]
        if len(amplicon) < 40:
            continue

        # ¿Qué sitio del panel cae en este amplicón?
        dentro = [(k, s) for k, s in sitios.items()
                  if k.split(":")[0] == gen and s in amplicon]
        if not dentro:
            continue

        with tempfile.TemporaryDirectory() as tmp:
            largo = len(dentro[0][1])
            vals = plfold(amplicon.replace("T", "U"), largo, Path(tmp))
            # Y sobre la semilla sola. La probabilidad de que los 28 nt estén
            # desapareados a la vez es minúscula en cualquier ARN —mediana de
            # 0,0004 en estos amplicones—, así que las razones salían calculadas
            # sobre cifras de 1e-6 donde manda el redondeo, y un 0.000000 decía
            # "por debajo del redondeo", no "inaccesible". Lo que limita la unión
            # de Cas13a es la semilla central, no los 28 nt: Leski 2023
            # (PMID 37081092) y Molina Vargas 2024 (doi:10.1093/nar/gkad1132),
            # que son las mismas referencias que el pipeline ya usa para las
            # regiones del spacer (D140).
            vals_sem = plfold(amplicon.replace("T", "U"), len(_SEMILLA),
                              Path(tmp))

        for clave, sitio in dentro:
            p = amplicon.find(sitio)
            fin = p + len(sitio)
            abierto = vals[fin] if fin < len(vals) else None
            # La semilla ocupa las posiciones 9-16 del spacer, que en el blanco
            # caen contadas desde el otro extremo.
            fin_sem = p + (largo - _SEMILLA.start + 1)
            sem = vals_sem[fin_sem] if 0 <= fin_sem < len(vals_sem) else None
            gen_v = en_el_gen.get(clave)
            razon = ""
            if abierto is not None and gen_v:
                razon = f"{abierto / gen_v:.1f}x" if gen_v > 0 else "inf"
            filas.append({
                "sonda": clave,
                "rango": r.get("rango", ""),
                "amplicon_nt": len(amplicon),
                "sitio_en_el_amplicon": p + 1,
                "p_sin_aparear_en_el_gen": (f"{gen_v:.6f}" if gen_v is not None else "NA"),
                "p_sin_aparear_en_el_transcrito": (f"{abierto:.6f}" if abierto is not None else "NA"),
                "razon_transcrito_entre_gen": razon,
                "p_semilla_en_el_transcrito": (f"{sem:.4f}" if sem is not None
                                               else "NA"),
            })
            marca = ""
            if abierto is not None and gen_v and abierto < gen_v:
                marca = "  <- MENOS accesible en el transcrito que en el gen"
            v = f"{abierto:.6f}" if abierto is not None else "NA"
            g_txt = f"{gen_v:.6f}" if gen_v is not None else "NA"
            s_txt = f"{sem:.4f}" if sem is not None else "  NA  "
            log(f"  {clave:<22} semilla {s_txt}   "
                f"28 nt: gen {g_txt} -> transcrito {v}{marca}")

    if not filas:
        die("ningún sitio del panel cayó dentro de un amplicón con límites "
            "legibles en 07_oligos/oligos.tsv")

    dest = out / "accesibilidad_transcrito.tsv"
    with dest.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]), delimiter="\t")
        w.writeheader()
        w.writerows(filas)

    pares = [(float(f["p_sin_aparear_en_el_gen"]),
              float(f["p_sin_aparear_en_el_transcrito"]), f["sonda"])
             for f in filas
             if "NA" not in (f["p_sin_aparear_en_el_gen"],
                             f["p_sin_aparear_en_el_transcrito"])]
    if not pares:
        log("\nNinguna sonda pudo compararse con el módulo 05: este módulo no "
            "afirma nada sobre el panel. La probabilidad de que 28 nt seguidos "
            "estén libres es pequeña en cualquier RNA, así que el valor suelto "
            "no se puede leer sin su referencia.")
    else:
        peores = [s for g, t, s in pares if t < g]
        log(f"\n{len(pares)} sitios comparables entre el gen y su transcrito.")
        if peores:
            log(f"ATENCIÓN: {len(peores)} menos accesibles en el transcrito que "
                f"en el gen: {', '.join(peores)}. El diseño los eligió por su "
                "accesibilidad en el gen, y el RNA que de verdad se forma es "
                "otro.")
        else:
            log("Todos iguales o más accesibles en el transcrito que en el gen. "
                "Tiene sentido: un RNA de un centenar de nucleótidos tiene menos "
                "pareja posible que el mismo tramo dentro de varios miles, así "
                "que el amplicón corto libera el sitio en vez de secuestrarlo. "
                "La preocupación que motivó este módulo no se confirma, y ahora "
                "está medida en vez de supuesta.")
    log(f"\n  {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
