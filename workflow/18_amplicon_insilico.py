#!/usr/bin/env python3
"""Amplificación in silico del panel, y dímeros entre sus oligos.

El módulo 08 comprueba que **cada oligo por separado** no se parezca a nada de
la base de exclusión. Eso no basta: una RPA amplifica cuando **dos** partidores
caen en el mismo molde, enfrentados y a una distancia que la polimerasa puede
recorrer. Dos oligos que individualmente parecen inocuos pueden formar entre
ellos un amplicón en un organismo que no es el blanco.

Este módulo busca exactamente eso. Y comprueba lo contrario: que los oligos del
panel no se emparejen entre sí formando dímeros que consuman reactivo.

**Por qué no se usa isPcr.** Es la herramienta habitual para esto, pero simula
una PCR: exige coincidencia casi exacta en el extremo 3' porque es lo que la Taq
necesita para extender. La RPA trabaja con recombinasa, tolera más desajustes y
no depende de esa coincidencia terminal, de modo que isPcr daría una respuesta
optimista. Se usa BLAST con los parámetros del módulo 08 y se imponen después
las condiciones geométricas, que es lo que la reacción exige de verdad.

Uso:
    python3 workflow/18_amplicon_insilico.py [--max-amplicon 1000]
"""
from __future__ import annotations

import argparse
import csv
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).parent))
import common
from common import log, revcomp

# Identidad mínima de un sitio de partidor para considerarlo utilizable. La RPA
# tolera desajustes, así que el umbral es más laxo que el de una PCR.
MIN_IDENT = 80.0
MIN_COBERTURA = 0.75


def oligos_del_panel(data: Path) -> Dict[str, Dict[str, List[str]]]:
    """Del panel: por gen, las variantes de cada partidor, sin el promotor."""
    cfg = common.load_config()
    t7 = cfg["oligos"]["t7_promoter"].upper()
    out: Dict[str, Dict[str, List[str]]] = {}
    for r in csv.DictReader(
            open(data / "09_report" / "sintesis.tsv"), delimiter="\t"):
        tipo = r.get("tipo", "")
        if "partidor" not in tipo:
            continue
        seq = r["secuencia"].upper().replace("U", "T")
        if t7 in seq:
            seq = seq.split(t7)[-1]
        lado = "fw" if "fw" in tipo else "rv"
        out.setdefault(r["gen"], {}).setdefault(lado, []).append(seq)
    return out


def dimeros(oligos: Dict[str, str]) -> List[dict]:
    """Energía de los dímeros entre todos los pares de oligos del panel.

    Usa primer3, que es la biblioteca de referencia para esto. No hay umbral de
    ΔG validado para RPA —las reglas publicadas son de PCR—, de modo que no se
    descarta nada: se ordenan los pares por energía y se avisa de los más
    estables, para que el laboratorio sepa cuáles vigilar si una reacción
    produce señal sin molde.
    """
    try:
        import primer3
    except ImportError:
        log("  primer3-py no está instalado: se omite el análisis de dímeros")
        return []
    nombres = sorted(oligos)
    filas = []
    for i, a in enumerate(nombres):
        for b in nombres[i:]:
            r = primer3.calc_heterodimer(oligos[a], oligos[b], output_structure=False)
            filas.append({
                "oligo_a": a, "oligo_b": b,
                "tipo": "consigo mismo" if a == b else "entre dos",
                "dg_kcal_mol": round(r.dg / 1000.0, 2) if r.structure_found else "",
                "tm_c": round(r.tm, 1) if r.structure_found else "",
            })
    filas.sort(key=lambda x: (x["dg_kcal_mol"] if x["dg_kcal_mol"] != "" else 0))
    return filas


def sitios_crrna(data: Path) -> Dict[str, str]:
    """Por gen, el sitio que el crRNA del panel reconoce, en DNA."""
    cfg = common.load_config()
    dr = cfg["oligos"]["direct_repeat"].replace("U", "T").upper()
    out: Dict[str, str] = {}
    for r in csv.DictReader(
            open(data / "09_report" / "sintesis.tsv"), delimiter="\t"):
        if r.get("tipo") == "crRNA":
            seq = r["secuencia"].upper().replace("U", "T")
            out[r["gen"]] = revcomp(seq[len(dr):] if seq.startswith(dr) else seq)
    return out


def secuencias_de(data: Path, quiero: set) -> Dict[str, str]:
    """Lee del FASTA de exclusión solo las secuencias pedidas."""
    f = data / "08_specificity" / "exclusion.fasta"
    out: Dict[str, str] = {}
    if not f.exists():
        return out
    cur, buf = None, []
    for l in open(f):
        if l.startswith(">"):
            if cur in quiero:
                out[cur] = "".join(buf).upper()
            cur = l[1:].strip().split()[0]
            buf = []
        else:
            buf.append(l.strip())
    if cur in quiero:
        out[cur] = "".join(buf).upper()
    return out


def min_desajustes(texto: str, sonda: str) -> int:
    """Desajustes de la mejor coincidencia de la sonda en las dos hebras."""
    L = len(sonda)
    mejor = L
    for hebra in (texto, revcomp(texto)):
        for i in range(len(hebra) - L + 1):
            d = sum(1 for a, b in zip(hebra[i:i + L], sonda, strict=True) if a != b)
            if d < mejor:
                mejor = d
                if d == 0:
                    return 0
    return mejor


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--max-amplicon", type=int, default=None,
                    help="separación máxima entre partidores; por defecto, la "
                         "del config (max_spurious_amplicon)")
    args = ap.parse_args()

    cfg = common.load_config()
    if args.max_amplicon is None:
        args.max_amplicon = int(cfg["specificity"]["max_spurious_amplicon"])
    data = Path(cfg["paths"]["data"])
    out = data / "18_amplicon_insilico"
    out.mkdir(parents=True, exist_ok=True)
    db = data / "08_specificity" / "exclusion"

    log("Amplificación in silico del panel contra la base de exclusión\n")
    if not (db.with_suffix(".nin").exists() or Path(str(db) + ".nin").exists()):
        log(f"No existe la base de exclusión en {db}.")
        log("Ejecuta antes: python3 workflow/08_specificity.py")
        return 1

    panel = oligos_del_panel(data)
    log(f"panel: {len(panel)} genes, "
        f"{sum(len(v) for g in panel.values() for v in g.values())} partidores\n")

    # Un solo BLAST con todos los partidores.
    consulta = out / "partidores.fasta"
    nombres: Dict[str, str] = {}
    with open(consulta, "w") as fh:
        for gen, lados in sorted(panel.items()):
            for lado, variantes in sorted(lados.items()):
                for k, seq in enumerate(variantes, 1):
                    nom = f"{gen}_{lado}{k}"
                    nombres[nom] = seq
                    fh.write(f">{nom}\n{seq}\n")

    tsv = out / "blast.tsv"
    cmd = ["blastn", "-task", "blastn-short", "-query", str(consulta),
           "-db", str(db), "-outfmt",
           "6 qseqid sseqid pident length qlen sstart send sstrand",
           "-evalue", "1000", "-word_size", "7", "-max_target_seqs", "5000",
           "-num_threads", str(cfg.get("threads", 4))]
    log("  buscando los sitios de los partidores…")
    with open(tsv, "w") as fh:
        r = subprocess.run(cmd, stdout=fh, stderr=subprocess.PIPE, text=True)
    if r.returncode != 0:
        log(f"  blastn falló: {r.stderr[:300]}")
        return 1

    # Agrupar los sitios por secuencia de la base, conservando hebra y posición.
    sitios: Dict[str, List[dict]] = defaultdict(list)
    n_hits = 0
    for l in open(tsv):
        q, s, pid, ln, qlen, ini, fin, hebra = l.rstrip("\n").split("\t")
        if float(pid) < MIN_IDENT:
            continue
        if int(ln) < MIN_COBERTURA * int(qlen):
            continue
        n_hits += 1
        gen, lado = q.rsplit("_", 1)
        sitios[s].append({
            "oligo": q, "gen": gen, "lado": lado[:2],
            "ini": min(int(ini), int(fin)), "fin": max(int(ini), int(fin)),
            "hebra": hebra, "pident": float(pid),
        })
    log(f"  {n_hits} sitios con al menos {MIN_IDENT:.0f} % de identidad, "
        f"en {len(sitios)} secuencias\n")

    # Un amplicón necesita dos sitios enfrentados: uno en la hebra directa
    # apuntando hacia la derecha y otro en la inversa apuntando hacia la
    # izquierda, a menos de MAX_AMPLICON de distancia.
    amplicones: List[dict] = []
    for seq, hs in sitios.items():
        plus = [h for h in hs if h["hebra"] == "plus"]
        minus = [h for h in hs if h["hebra"] == "minus"]
        for a in plus:
            for b in minus:
                largo = b["fin"] - a["ini"] + 1
                if 0 < largo <= args.max_amplicon:
                    amplicones.append({
                        "secuencia": seq,
                        "oligo_1": a["oligo"], "oligo_2": b["oligo"],
                        "mismo_gen": "si" if a["gen"] == b["gen"] else "no",
                        "par_del_diseno": "si" if (a["gen"] == b["gen"]
                                                   and a["lado"] != b["lado"])
                                          else "no",
                        "largo": largo,
                        "ident_1": a["pident"], "ident_2": b["pident"],
                    })
    amplicones.sort(key=lambda x: (-max(x["ident_1"], x["ident_2"]), x["largo"]))

    propios = [a for a in amplicones if a["par_del_diseno"] == "si"]
    cruzados = [a for a in amplicones if a["par_del_diseno"] == "no"]
    log(f"Amplicones posibles en organismos que no son el blanco: "
        f"{len(amplicones)}")
    log(f"  del par previsto por el diseño (fw con su rv):  {len(propios)}")
    log(f"  entre oligos de distinto gen o del mismo lado:  {len(cruzados)}")
    if amplicones:
        log("\n  los más parecidos:")
        log(f"  {'oligos':<26}{'largo':>7}{'ident':>8}  secuencia")
        for a in amplicones[:8]:
            log(f"  {a['oligo_1'] + ' + ' + a['oligo_2']:<26}{a['largo']:>7}"
                f"{max(a['ident_1'], a['ident_2']):>7.1f}%  "
                f"{a['secuencia'][:46]}")

    # Para cada amplicón del par previsto, la pregunta que decide si importa:
    # ¿reconocería el crRNA ese amplicón? La RPA es la primera capa y el crRNA
    # la segunda, y un falso positivo necesita que fallen las dos. Si el sitio
    # del crRNA tiene cuatro desajustes o más en ese organismo, no hay señal:
    # la discriminación de Cas13a opera con uno o dos (Gootenberg) y el modelo
    # de Leski se entrena sobre cero a cuatro (D41).
    if propios:
        log("\n¿Daría señal alguno de esos amplicones? Desajustes del crRNA:")
        sitios_cr = sitios_crrna(data)
        seqs = secuencias_de(data, {a["secuencia"] for a in propios})
        for a in propios:
            gen = a["oligo_1"].rsplit("_", 1)[0]
            sitio = sitios_cr.get(gen)
            dest = seqs.get(a["secuencia"], "")
            if not sitio or not dest:
                continue
            d = min_desajustes(dest, sitio)
            a["desajustes_crRNA"] = d
            veredicto = ("sin señal: Cas13a no corta con tantos desajustes"
                         if d >= 4 else
                         "RIESGO: pocos desajustes, podría dar señal")
            log(f"  {gen:<6} en {a['secuencia'][:40]:<42}"
                f"{d} desajustes  → {veredicto}")

    with open(out / "amplicones.tsv", "w", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                           fieldnames=["secuencia", "oligo_1", "oligo_2",
                                       "mismo_gen", "par_del_diseno", "largo",
                                       "ident_1", "ident_2",
                                       "desajustes_crRNA"],
                           extrasaction="ignore", restval="")
        w.writeheader()
        w.writerows(amplicones)

    # Dímeros entre los oligos del panel.
    log("\nDímeros entre los oligos del panel (primer3):")
    dim = dimeros(nombres)
    if dim:
        with open(out / "dimeros.tsv", "w", newline="") as fh:
            w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                               fieldnames=list(dim[0].keys()))
            w.writeheader()
            w.writerows(dim)
        log(f"  {len(dim)} pares evaluados. Los cinco más estables:")
        log(f"  {'par':<30}{'ΔG (kcal/mol)':>15}{'Tm (°C)':>10}")
        for d in dim[:5]:
            log(f"  {d['oligo_a'] + ' / ' + d['oligo_b']:<30}"
                f"{str(d['dg_kcal_mol']):>15}{str(d['tm_c']):>10}")
        log("  No hay umbral de ΔG validado para RPA: no se descarta ninguno.")

    log(f"\nescrito en {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
