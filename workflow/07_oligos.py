#!/usr/bin/env python3
"""Módulo 07 — Verificación independiente y ensamblaje de los oligos.

Vuelve a comprobar cada diseño del módulo 06 sin dar por buena ninguna de sus
conclusiones, mide la cobertura real contra todas las secuencias del gen y
construye los oligos tal como se encargarían a síntesis.

Las dos comprobaciones que bastan para invalidar un diseño entero son
obligatorias aquí: un fallo detiene la ejecución en lugar de aparecer como
advertencia en un informe: un diseño que no hibrida no es un diseño.

Además se simula el ensayo de extremo a extremo: se reconstruye el amplicón
RT-RPA, se deriva el transcrito que produciría la T7 desde el partidor forward y
se comprueba que el spacer hibrida con ese transcrito. Es la comprobación que
detecta de inmediato un spacer invertido o un molde mal construido.

Uso:
    python workflow/07_oligos.py [--config RUTA]
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (best_match, die, load_config, log, read_fasta, repo_root,
                    revcomp,
                    stage_dir)


def to_rna(dna: str) -> str:
    return dna.replace("T", "U")


def to_dna(rna: str) -> str:
    return rna.replace("U", "T")


def gc_frac(seq: str) -> float:
    """Fracción de G+C de la parte que hibrida, sin contar el promotor T7."""
    seq = seq.upper()
    return (seq.count("G") + seq.count("C")) / len(seq) if seq else 0.0


def homopolimero(seq: str) -> int:
    """Longitud del tramo de una sola base más largo.

    En un genoma al 28,9 % de GC los tramos poli-A y poli-T son frecuentes.
    Ninguna de las herramientas de diseño de partidores RPA al uso los filtra
    por defecto, de modo que la comprobación se hace aquí. Un tramo largo
    favorece el deslizamiento de la polimerasa y el apareamiento fuera de
    registro; se avisa a partir de cinco bases iguales (D36).
    """
    mejor = act = 1
    for a, b in zip(seq.upper(), seq.upper()[1:]):
        act = act + 1 if a == b else 1
        mejor = max(mejor, act)
    return mejor if seq else 0


def coverage(spacer: str, seqs: List[str], max_mm: int = 1) -> Dict[str, int]:
    """Cuántas secuencias detectaría el spacer, por número de desajustes.

    El spacer hibrida con el transcrito, de modo que lo que debe aparecer en la
    secuencia en sentido del mRNA es su complemento reverso.
    """
    probe = revcomp(spacer)
    counts = {f"mm{i}": 0 for i in range(max_mm + 1)}
    for s in seqs:
        d, _ = best_match(probe, s)
        for i in range(max_mm + 1):
            if d <= i:
                counts[f"mm{i}"] += 1
    return counts


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=None)
    args = ap.parse_args()

    cfg = load_config(args.config)
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "07_oligos")
    t7 = cfg["oligos"]["t7_promoter"].upper()
    dr = cfg["oligos"]["direct_repeat"].upper()
    ref_acc = cfg["align"]["reference"]

    src = data / "06_design" / "targets.tsv"
    if not src.is_file():
        die(f"Falta {src}. Ejecuta el módulo 06 primero.")
    with open(src, newline="") as fh:
        targets = list(csv.DictReader(fh, delimiter="\t"))
    log(f"Diseños a verificar: {len(targets)}")

    # Secuencias por gen, para medir cobertura de verdad.
    genes = sorted({t["gene"] for t in targets})
    pool: Dict[str, List[str]] = {}
    refs: Dict[str, str] = {}
    for gene in genes:
        seqs = read_fasta(data / "03_cds" / f"{gene}.fasta")
        pool[gene] = list(seqs.values())
        refs[gene] = next(s for n, s in seqs.items() if n.startswith(ref_acc))

    # --- el direct repeat es el oligo común a todos los crRNA: un error aquí
    # los inutiliza todos. Se contrasta su núcleo con las repeticiones
    # naturales de L. wadei (D08). No es fatal: la secuencia la fija el
    # protocolo y la decisión de cambiarla es del equipo.
    cat_path = cfg["oligos"].get("direct_repeat_catalogo")
    if cat_path:
        cat = repo_root() / cat_path
        if cat.exists():
            nat = [l.split("\t")[0].strip() for l in open(cat)
                   if l.strip() and not l.startswith("#")]
            dr_dna = to_dna(dr).upper()
            nucleo = dr_dna.lstrip("G")
            nucleo = "G" + nucleo if nucleo else dr_dna
            if nucleo in nat:
                log(f"  direct repeat: núcleo de {len(nucleo)} nt presente "
                    f"en las repeticiones naturales de L. wadei")
            else:
                # Nota, no aviso. Este mensaje pedía revisar D08 antes de
                # sintetizar, y D169 revisó justamente eso y resolvió al revés:
                # el repeat del proyecto es el que el grupo publicó funcionando
                # (Calderón et al. 2024), así que no coincidir con el array
                # natural de L. wadei es un dato curioso, no un motivo de
                # alarma. Dejar el texto anterior habría puesto al pipeline a
                # contradecir su propia decisión vigente cada vez que corre.
                cercanas = sorted(
                    nat, key=lambda x: abs(len(x) - len(nucleo)))[:1]
                log(f"  direct repeat: núcleo de {len(nucleo)} nt, que no está "
                    f"entre las repeticiones naturales de L. wadei")
                log(f"    en uso:    {nucleo}")
                for c in cercanas:
                    log(f"    natural:   {c}  ({len(c)} nt)")
                log("    Es el del proyecto y el del ensayo publicado por el "
                    "grupo (D169): esperado, no un problema.")

    rows: List[dict] = []
    fatal: List[str] = []
    for t in targets:
        gene = t["gene"]
        spacer = t["spacer"].upper()
        guide = t["secuencia_blanco"].upper()
        tag = f"{gene} rango {t['rango']}.{t['guia_n']}"
        # Un extremo puede llevar varios partidores, que se mezclan en la
        # reacción y cubren la población en conjunto (ver D15).
        fws = [x.upper() for x in t["primer_fw"].split(";") if x]
        rvs = [x.upper() for x in t["primer_rv"].split(";") if x]

        # Ningún partidor puede ser inútil: cada uno debe existir en algún
        # aislado real, o se estaría mandando a sintetizar un oligo que no
        # hibrida con nada.
        huerfanos = [x for x in fws + rvs
                     if not any(x in s for s in pool[gene])]
        if huerfanos:
            fatal.append(f"{tag}: {len(huerfanos)} de {len(fws) + len(rvs)} "
                         f"partidores no aparecen en ningún aislado")

        # Secuencia testigo: un aislado real que lleve el blanco de la guía y
        # alguna combinación de partidores del conjunto. No se usa la
        # referencia, porque ADAPT puede haber diseñado para otra variante
        # (ver D14).
        ref = fw_target = rv_target = None
        for cand_fw in fws:
            for cand_rv in rvs:
                hit = next((x for x in pool[gene] if guide in x
                            and cand_fw in x and cand_rv in x), None)
                if hit is not None:
                    ref, fw_target, rv_target = hit, cand_fw, cand_rv
                    break
            if ref is not None:
                break
        if ref is None:
            fatal.append(f"{tag}: ninguna combinación de partidores aparece "
                         f"junto a la guía en un mismo aislado")
            continue

        # 1. Orientación: lo que debe aparecer en el mRNA es el RC del spacer.
        hibrida = revcomp(spacer) in ref
        invertido = spacer in ref and not hibrida
        if not hibrida:
            fatal.append(f"{tag}: el spacer no hibrida con la referencia")
        if invertido:
            fatal.append(f"{tag}: el spacer está invertido")

        # 2. El spacer debe caer dentro del amplicón, sin solapar los partidores.
        # ADAPT informa ambos partidores en el sentido del blanco, igual que
        # las guías. El forward se sintetiza tal cual; el reverso, como su
        # complemento reverso (ver D12).
        # Amplicón reconstruido sobre la referencia buscando los partidores:
        # no se reutiliza ninguna coordenada del módulo 06.
        i_fw = ref.find(fw_target)
        i_rv = ref.find(rv_target)
        if i_fw < 0 or i_rv < 0:
            fatal.append(f"{tag}: los partidores no se localizan en la referencia")
            continue
        amp_ini, amp_fin = i_fw + 1, i_rv + len(rv_target)
        amplicon = ref[amp_ini - 1:amp_fin]
        g_ini = ref.find(revcomp(spacer)) + 1
        g_fin = g_ini + len(spacer) - 1
        # El spacer debe quedar estrictamente entre ambos partidores.
        dentro = (i_fw + len(fw_target)) < g_ini and g_fin <= i_rv
        if not dentro:
            fatal.append(f"{tag}: el spacer no queda dentro del amplicón")

        # 3. Simulación: el transcrito de la T7 desde el partidor forward.
        transcrito = to_rna(amplicon)
        hibrida_transcrito = to_rna(revcomp(spacer)) in transcrito
        if not hibrida_transcrito:
            fatal.append(f"{tag}: el spacer no hibrida con el transcrito del amplicón")

        # 4. Cobertura real sobre todas las secuencias del gen.
        cov = coverage(spacer, pool[gene])
        n = len(pool[gene])

        # Cobertura del amplicón: en cuántos aislados la guía queda flanqueada
        # por alguna combinación del conjunto. Con varios partidores es mayor
        # que la de uno solo, que es justo la razón de llevarlos todos.
        cob_amp = 0
        for s_i in pool[gene]:
            gi_ = s_i.find(revcomp(spacer))
            if gi_ < 0:
                continue
            ok = False
            for a in fws:
                ia = s_i.find(a)
                if ia < 0 or ia + len(a) > gi_:
                    continue
                for b in rvs:
                    ib = s_i.find(b, gi_ + len(spacer))
                    if ib >= 0:
                        ok = True
                        break
                if ok:
                    break
            if ok:
                cob_amp += 1

        crrna = to_rna(dr) + to_rna(spacer)
        todos_primers = [x for x in fws] + [revcomp(x) for x in rvs]
        gcs = [gc_frac(x) for x in todos_primers]
        # El spacer cuenta aquí. Antes solo se miraban los partidores, así que
        # cdtB r2 llegó al panel con seis U seguidas y la tabla publicada decía
        # de él únicamente "1 primer with low GC". No hay evidencia de que eso
        # reduzca la actividad de Cas13a, y ADAPT no lo penaliza; el riesgo
        # conocido está en la síntesis del oligo, y quien lo encarga debe
        # saberlo (D122).
        homos = [homopolimero(x) for x in todos_primers]
        homo_spacer = homopolimero(spacer)

        rows.append({
            "gene": gene,
            "rango": t["rango"],
            "guia_n": t["guia_n"],
            "actividad_esperada": t["actividad_esperada"],
            "pos_ref_inicio": t["pos_ref_inicio"],
            "amplicon_largo": amp_fin - amp_ini + 1,
            "spacer_dna": spacer,
            "crRNA": crrna,
            "crRNA_largo": len(crrna),
            "primer_fw_T7": " ".join(t7 + x for x in fws),
            "primer_rv": " ".join(revcomp(x) for x in rvs),
            "n_primer_fw": len(fws),
            "n_primer_rv": len(rvs),
            "cobertura_amplicon": f"{cob_amp}/{n}",
            "amplicon_ref_inicio": amp_ini,
            "amplicon_ref_fin": amp_fin,
            "cobertura_0mm": f"{cov['mm0']}/{n}",
            "cobertura_0mm_pct": round(100 * cov["mm0"] / n, 2),
            "cobertura_1mm_pct": round(100 * cov["mm1"] / n, 2),
            "hibrida": "si" if hibrida else "no",
            "invertido": "si" if invertido else "no",
            "dentro_amplicon": "si" if dentro else "no",
            "hibrida_transcrito": "si" if hibrida_transcrito else "no",
            # Composición de los partidores. No invalidan el diseño: en un
            # organismo al 28,9 % de GC, exigir el mínimo que recomiendan los
            # fabricantes (30 %) dejaría sin partidores a buena parte del
            # genoma. Se miden y se avisan para que el laboratorio lo sepa
            # antes de encargarlos (D36).
            "gc_min_primer": round(min(gcs), 3) if gcs else "",
            "gc_max_primer": round(max(gcs), 3) if gcs else "",
            "primers_gc_bajo_30": sum(1 for g in gcs if g < 0.30),
            "homopolimero_max": max(homos) if homos else 0,
            "homopolimero_spacer": homo_spacer,
        })

    path = out / "oligos.tsv"
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    log(f"\nOligos: {path}")
    # Ordenado por cobertura y no por actividad. El orden de esta tabla no es el
    # de selección —eso lo deciden los módulos 08, 09 y 17—, pero poner la
    # actividad arriba invita a leer la primera fila como la mejor, y la
    # actividad de ADAPT no entra en el ranking a propósito (§3 de
    # DESIGN_RULES). Con tcdB eso era un error esperando a ocurrir: su rango 2
    # es el segundo por actividad y cubre 74 de 274 (D97).
    log(f"\n{'gen':<7}{'rango':>6}{'cobertura 0mm':>15}{'actividad':>11}{'amplicón':>10}")
    log("(ordenado por cobertura; la actividad de ADAPT no decide el panel)")
    for r in sorted(rows, key=lambda r: (
            r["gene"],
            -(int(str(r["cobertura_0mm"]).split("/")[0])
              / max(1, int(str(r["cobertura_0mm"]).split("/")[1])))
            if "/" in str(r["cobertura_0mm"]) else 0.0,
            -float(r["actividad_esperada"]))):
        log(f"{r['gene']:<7}{r['rango']:>6}{str(r['cobertura_0mm']):>15}"
            f"{float(r['actividad_esperada']):>11.3f}"
            f"{r['amplicon_largo']:>10}")

    if fatal:
        log("\nCOMPROBACIONES FALLIDAS:")
        for f in fatal:
            log(f"  {f}")
        die(f"{len(fatal)} diseños no superan la verificación. No se continúa.")
    log(f"\nLos {len(rows)} diseños superan las cuatro comprobaciones.")

    # Avisos de composición: no invalidan nada, informan.
    bajos = [r for r in rows if r.get("primers_gc_bajo_30")]
    homo = [r for r in rows if (r.get("homopolimero_max") or 0) >= 5]
    if bajos or homo:
        log("\nComposición de los partidores (avisos, no descartes):")
        if bajos:
            log(f"  {len(bajos)}/{len(rows)} diseños llevan algún partidor por "
                f"debajo del 30 % de GC que recomiendan los fabricantes. "
                f"El genoma está al 28,9 %, así que es esperable (D36).")
        if homo:
            log(f"  {len(homo)}/{len(rows)} diseños llevan un homopolímero de "
                f"5 bases o más en algún partidor.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
