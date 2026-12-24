#!/usr/bin/env python3
"""Módulo 10: crRNA discriminante del ribotipo 027, sobre tcdC.

Este diseño no lo produce ADAPT. Su modelo busca guías de máxima actividad
sobre lo conservado; aquí hace falta lo contrario: una guía centrada en un
sitio que *varía* entre dos grupos, construida según la regla que Gootenberg
et al. 2017 establecieron para Cas13a (doi:10.1126/science.aam9321):

    "Cas13a detection achieves maximal specificity while maintaining on-target
    sensitivity when a mutation is in position 3 of the spacer and the
    synthetic mismatch is in position 5"

Es decir, el sitio discriminante va en la posición 3 del spacer y se añade a
mano un segundo desajuste en la posición 5, que no corresponde a ninguno de los
dos alelos naturales. Ese desajuste artificial desestabiliza el dúplex lo justo
para que el alelo correcto (un desajuste en total) active la enzima y el
incorrecto (dos) no. Ver D05 y D20.

Dos requisitos que el módulo impone y que el diseño pan-específico no tiene:

  - El sitio discriminante debe quedar en la región INTERIOR del amplicón. Si
    cae bajo la huella de un partidor, el amplicón lleva la secuencia del
    partidor sintético y la diferencia desaparece (D21).
  - El amplicón debe formarse en AMBOS grupos. Quien discrimina es el crRNA,
    no la amplificación: si los partidores solo funcionan en 027, un negativo
    no se distingue de un fallo de la reacción.

Uso:
  python3 workflow/10_discriminant.py [--gene tcdC] [--grupo clade2_RT027]
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path
from typing import Dict, List, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (die, load_config, log, mismatches, read_fasta, revcomp,
                    stage_dir)

# Desajuste sintético: transversión, que desestabiliza más que una transición.
TRANSVERSION = {"A": "C", "C": "A", "G": "T", "T": "G"}



# Regiones del spacer que el modelo de LwaCas13a de Leski et al. 2023 señala
# como las que más pesan en que haya señal o no (doi:10.1038/s41598-023-33494-4).
# Numeradas 1-28 en dirección 5' a 3', como en ese trabajo.
REGIONES = {
    "interruptor HEPN (5-8)": range(5, 9),
    "semilla central (8-16)": range(8, 17),
    "primera mitad (1-14)": range(1, 15),
    "último cuarto (21-28)": range(21, 29),
}


def rasgos_leski(posiciones: List[int]) -> Dict[str, object]:
    """Los descriptores del clasificador RuleFit de Leski et al. 2023.

    Son, por orden de importancia en ese trabajo: el número de desajustes, el
    rango intercuartílico de sus posiciones —14 significa distribución
    uniforme a lo largo del spacer, y apartarse de 14 significa que están
    agrupados—, la posición del más cercano al extremo 5' y la distancia
    entre los dos extremos. El cuarto descriptor, la identidad del nucleótido
    en el primer sitio flanqueante del protoespaciador, se calcula aparte
    porque depende del blanco y no del spacer.

    No se predice actividad: el modelo no está publicado en forma utilizable y
    está entrenado sobre un virus. Lo que se hace es dejar escritos los
    descriptores con los que se mediría, y en qué regiones críticas caen los
    desajustes.
    """
    pos = sorted(posiciones)
    n = len(pos)
    out: Dict[str, object] = {
        "leski_n": n,
        "leski_min": min(pos) if pos else "",
        "leski_range": (max(pos) - min(pos)) if n > 1 else 0,
    }
    if n > 1:
        import statistics as st
        q = st.quantiles(pos, n=4, method="inclusive")
        out["leski_iqr"] = round(q[2] - q[0], 2)
    else:
        out["leski_iqr"] = ""
    tocadas = [nombre for nombre, r in REGIONES.items()
               if any(x in r for x in pos)]
    out["leski_regiones"] = "; ".join(tocadas) if tocadas else "ninguna"
    # Tres desajustes seguidos en la semilla: en el trabajo citado ningún par
    # con esa configuración dio señal.
    seguidos = any(pos[i] + 1 == pos[i + 1] and pos[i + 1] + 1 == pos[i + 2]
                   and all(8 <= pos[i + k] <= 16 for k in range(3))
                   for i in range(len(pos) - 2))
    out["leski_tres_seguidos_en_semilla"] = "si" if seguidos else "no"
    return out

def to_rna(s: str) -> str:
    return s.upper().replace("T", "U")


def cargar(data: Path, gene: str, grupo: str) -> Tuple[List[str], List[str], str]:
    """Separa las secuencias del gen en el grupo blanco y el resto."""
    fa = data / "03_cds" / f"{gene}.fasta"
    if not fa.exists():
        die(f"falta {fa}; ejecuta antes el módulo 03")
    dentro, fuera = [], []
    for n, s in read_fasta(fa).items():
        (dentro if f"|{grupo}" in n else fuera).append(s.upper())
    if not dentro:
        die(f"ninguna secuencia del grupo {grupo} en {fa}")
    return dentro, fuera, ""


def sitios(dentro: List[str], fuera: List[str], ref: str,
           min_frac: float = 0.95) -> List[dict]:
    """Posiciones de la referencia donde los dos grupos difieren de forma
    consistente. Se mide sobre las secuencias sin alinear, buscando el
    contexto literal, para no depender de cómo el alineador repartió los
    huecos: en tcdC eso importa, porque hay una duplicación en tándem."""
    fuera_j = "\x00".join(fuera)
    dentro_j = "\x00".join(dentro)
    out = []
    w = 14          # contexto a cada lado
    for p in range(w, len(ref) - w):
        base = ref[p]
        izq, der = ref[p - w:p], ref[p + 1:p + 1 + w]
        # ¿el contexto con la base de la referencia aparece en cada grupo?
        con = izq + base + der
        n_dentro = dentro_j.count(con)
        n_fuera = fuera_j.count(con)
        if n_dentro < min_frac * len(dentro) or n_fuera > (1 - min_frac) * len(fuera):
            continue
        # ¿y con qué base aparece en el otro grupo?
        alt = None
        for b in "ACGT":
            if b == base:
                continue
            if fuera_j.count(izq + b + der) >= min_frac * len(fuera):
                alt = b
                break
        if alt:
            out.append({"pos": p + 1, "base_blanco": base, "base_otros": alt,
                        "n_dentro": n_dentro, "n_fuera_alt": fuera_j.count(izq + alt + der)})
    return out


def partidor_ok(seq: str, gc_lo: float, gc_hi: float) -> bool:
    gc = (seq.count("G") + seq.count("C")) / len(seq)
    if not gc_lo <= gc <= gc_hi:
        return False
    if "TTTTT" in seq or "AAAAA" in seq or "GGGG" in seq:
        return False
    return True


def buscar_partidores(ref: str, sitio: int, dentro: List[str], fuera: List[str],
                      largo: int, margen: int, max_amp: int,
                      gc: Tuple[float, float]) -> Tuple[dict, dict] | None:
    """Partidores conservados en ambos grupos que dejen el sitio por dentro."""
    todas = dentro + fuera
    def conservado(s: str) -> int:
        return sum(1 for x in todas if s in x)
    objetivo = 0.95 * len(todas)
    izq = der = None
    # izquierdo: termina al menos `margen` nt antes del sitio
    for fin in range(sitio - margen, max(largo, sitio - max_amp // 2), -1):
        s = ref[fin - largo:fin]
        if len(s) < largo or not partidor_ok(s, *gc):
            continue
        if conservado(s) >= objetivo:
            izq = {"seq": s, "ini": fin - largo + 1, "fin": fin}
            break
    # derecho: empieza al menos `margen` nt después
    for ini in range(sitio + margen, min(len(ref) - largo, sitio + max_amp // 2)):
        s = ref[ini - 1:ini - 1 + largo]
        if len(s) < largo or not partidor_ok(s, *gc):
            continue
        if conservado(s) >= objetivo:
            der = {"seq": s, "ini": ini, "fin": ini + largo - 1}
            break
    if not izq or not der:
        return None
    return izq, der


def construir_spacer(ref: str, sitio: int, largo: int) -> Tuple[str, str, int]:
    """Spacer con el sitio en la posición 3, y su versión con el desajuste
    sintético en la posición 5. Devuelve (natural, con desajuste, inicio de la
    ventana del blanco en la referencia).

    El spacer es el complemento reverso del blanco. Para que el sitio quede en
    la posición 3 contando desde el 5' del spacer, en la ventana del blanco
    tiene que estar en la posición (largo - 3 + 1) desde su propio 5'.
    """
    pos_en_ventana = largo - 3        # índice 0 dentro de la ventana
    ini = sitio - 1 - pos_en_ventana  # índice 0 en la referencia
    if ini < 0 or ini + largo > len(ref):
        return "", "", -1
    ventana = ref[ini:ini + largo]
    spacer = revcomp(ventana)
    # comprobación: el sitio debe haber quedado en la posición 3
    assert spacer[2] == revcomp(ref[sitio - 1]), "el sitio no quedó en la posición 3"
    mm = list(spacer)
    mm[4] = TRANSVERSION[mm[4]]       # posición 5, índice 4
    return spacer, "".join(mm), ini + 1


def desajustes(a: str, b: str) -> int:
    """Desajustes entre dos secuencias del mismo largo.

    Delega en common.mismatches, que falla si los largos no coinciden. Antes era
    un zip suelto: con largos distintos devolvía un conteo parcial sin avisar, y
    estos dos números son los que sostienen la discriminación de alelos del
    RT027. Un recuento corto daría por discriminante un crRNA que no lo es (D49).
    """
    return mismatches(a, b)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--gene", default="tcdC")
    ap.add_argument("--grupo", default="clade2_RT027")
    args = ap.parse_args()

    cfg = load_config()
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "10_discriminant")
    largo = int(cfg["design"]["guide_length"])
    p_largo = int(cfg["design"]["primer_length"])
    gc = tuple(cfg["design"]["primer_gc_bounds"])

    dentro, fuera, _ = cargar(data, args.gene, args.grupo)
    ref_acc = cfg["align"]["reference"]
    seqs = read_fasta(data / "03_cds" / f"{args.gene}.fasta")
    ref = next((s.upper() for n, s in seqs.items() if n.startswith(ref_acc)), None)
    if ref is None:
        die(f"la referencia {ref_acc} no está entre las secuencias de {args.gene}")

    log(f"{args.gene}: {len(dentro)} del grupo {args.grupo}, {len(fuera)} del resto")
    log(f"referencia {ref_acc}: {len(ref)} nt\n")

    cand = sitios(dentro, fuera, ref)
    log(f"Sitios discriminantes consistentes: {len(cand)}")
    for s in cand:
        log(f"  posición {s['pos']:>4}: '{s['base_blanco']}' en {s['n_dentro']}/{len(dentro)} "
            f"del grupo, '{s['base_otros']}' en {s['n_fuera_alt']}/{len(fuera)} del resto")

    filas = []
    for s in cand:
        nat, mmv, ini = construir_spacer(ref, s["pos"], largo)
        if not nat:
            log(f"\n  posición {s['pos']}: sin espacio para un spacer de {largo} nt")
            continue
        pr = buscar_partidores(ref, s["pos"], dentro, fuera, p_largo,
                               margen=largo + 4,
                               max_amp=int(cfg["design"]["max_target_length"]),
                               gc=gc)
        if pr is None:
            log(f"\n  posición {s['pos']}: no se hallaron partidores conservados "
                f"que la dejen por dentro")
            continue
        izq, der = pr
        # --- verificaciones ---
        blanco = ref[ini - 1:ini - 1 + largo]
        # el alelo del otro grupo en la misma ventana
        otro = list(blanco)
        otro[largo - 3] = s["base_otros"]
        otro = "".join(otro)
        d_nat_blanco = desajustes(mmv, revcomp(blanco))
        d_nat_otro = desajustes(mmv, revcomp(otro))
        # cobertura del amplicón en cada grupo
        amp_dentro = sum(1 for x in dentro if izq["seq"] in x and der["seq"] in x)
        amp_fuera = sum(1 for x in fuera if izq["seq"] in x and der["seq"] in x)
        # ¿el blanco natural aparece de verdad en cada grupo?
        b_dentro = sum(1 for x in dentro if blanco in x)
        b_fuera = sum(1 for x in fuera if blanco in x)
        o_fuera = sum(1 for x in fuera if otro in x)
        # Posición del desajuste sintético y del nucleótido que distingue los
        # alelos, ambas sobre el spacer y numeradas desde su extremo 5',
        # como en el trabajo citado.
        spacer_nat = revcomp(blanco)
        difs = [i + 1 for i, (a, b) in enumerate(zip(spacer_nat, mmv, strict=True))
                if a != b]
        pos_sintetico = difs[0] if difs else 0
        # El nucleótido que distingue los alelos se coloca en largo-3 contando
        # desde el inicio del protoespaciador, que al invertirlo y complementarlo
        # cae en la posición 3 del spacer.
        pos_discriminante = 3
        # PFS #1: el nucleótido del blanco contiguo al extremo 3' del
        # protoespaciador. LwaCas13a prefiere que no sea G.
        pfs1 = ref[ini - 1 + largo:ini + largo] or "?"

        filas.append({
            "gen": args.gene, "sitio": s["pos"],
            "base_grupo": s["base_blanco"], "base_resto": s["base_otros"],
            "spacer_natural": nat, "spacer_con_desajuste": mmv,
            "desajustes_vs_blanco": d_nat_blanco,
            "desajustes_vs_otro_alelo": d_nat_otro,
            "ventana_blanco_ini": ini,
            "blanco_en_grupo": f"{b_dentro}/{len(dentro)}",
            "blanco_en_resto": f"{b_fuera}/{len(fuera)}",
            "alelo_resto_en_resto": f"{o_fuera}/{len(fuera)}",
            "amplicon_en_grupo": f"{amp_dentro}/{len(dentro)}",
            "amplicon_en_resto": f"{amp_fuera}/{len(fuera)}",
            "amplicon_ini": izq["ini"], "amplicon_fin": der["fin"],
            "amplicon_largo": der["fin"] - izq["ini"] + 1,
            "primer_fw": izq["seq"], "primer_rv": revcomp(der["seq"]),
            "sitio_interior": "si" if izq["fin"] < s["pos"] < der["ini"] else "NO",
            # Descriptores del modelo de LwaCas13a de Leski et al. 2023, para
            # los dos casos que importan: frente a su propio alelo, donde solo
            # está el desajuste sintético y la señal debe conservarse, y frente
            # al otro, donde se suma el natural y la señal debe desaparecer.
            **{f"blanco_{k}": v for k, v in
               rasgos_leski([pos_sintetico]).items()},
            **{f"otro_{k}": v for k, v in
               rasgos_leski(sorted({pos_sintetico, pos_discriminante})).items()},
            "pfs_1": pfs1,
        })

    if not filas:
        die("ningún sitio discriminante admite un diseño completo")

    path = out / "discriminant.tsv"
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)

    log(f"\nDiseños discriminantes: {path}\n")
    log(f"{'sitio':>6}{'alelos':>9}{'mm blanco':>11}{'mm otro':>9}"
        f"{'amplicón grupo':>16}{'amplicón resto':>16}{'interior':>10}")
    for f in filas:
        log(f"{f['sitio']:>6}{f['base_grupo']+'/'+f['base_resto']:>9}"
            f"{f['desajustes_vs_blanco']:>11}{f['desajustes_vs_otro_alelo']:>9}"
            f"{f['amplicon_en_grupo']:>16}{f['amplicon_en_resto']:>16}"
            f"{f['sitio_interior']:>10}")
    log("\nUn diseño sirve si: un desajuste frente a su propio alelo (el "
        "sintético), dos frente al otro, el sitio queda en el interior y el "
        "amplicón se forma en los dos grupos.")

    # Descriptores del modelo de LwaCas13a, y el aviso que traen. No invalidan
    # el diseño: la posición 5 es la que prescribe Gootenberg y la que está
    # validada para discriminar un solo nucleótido.
    for f in filas:
        log(f"\nDescriptores de Leski et al. 2023 para el sitio {f['sitio']}:")
        log(f"  frente a su propio alelo:  n={f['blanco_leski_n']}, "
            f"5' más próximo en la posición {f['blanco_leski_min']}")
        log(f"  frente al otro alelo:      n={f['otro_leski_n']}, "
            f"5' más próximo en la posición {f['otro_leski_min']}, "
            f"IQR {f['otro_leski_iqr']} frente a los 14 de una distribución "
            f"uniforme: desajustes agrupados")
        log(f"  PFS #1: {f['pfs_1']}"
            + ("  (favorable: LwaCas13a prefiere que no sea G)"
               if f['pfs_1'] != 'G' else "  (G, el nucleótido menos favorable)"))
        if "interruptor HEPN" in str(f.get("blanco_leski_regiones", "")):
            log("  Aviso: el desajuste sintético cae en la región 5-8, que ese "
                "trabajo identifica como el interruptor de la nucleasa HEPN, "
                "la que induce el corte colateral. Implica que el diseño "
                "rebaja también la señal de su propio blanco, no solo la del "
                "otro alelo; cuánto, lo dice un experimento (D40).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
