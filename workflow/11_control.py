#!/usr/bin/env python3
"""Módulo 11: control interno sobre el 16S.

El 16S está en el compromiso del proyecto y el artículo original de SHERLOCK lo
usa para distinguir especies bacterianas en esta misma plataforma, con
partidores universales en los flancos conservados y discriminación en la región
variable (Gootenberg et al. 2017, doi:10.1126/science.aam9321). Ver D04.

Dos particularidades que este gen tiene y los anteriores no:

  - Hay varias copias por genoma, doce en CD630Derm, y no tienen por qué ser
    idénticas. Una ventana que sirva debe estar en TODAS las copias: si no, el
    resultado depende de cuál se amplifique (D22).
  - Es el gen más conservado entre especies, así que el riesgo no son los
    homólogos de toxinas sino los parientes próximos del propio género.

Uso:
  python3 workflow/11_control.py [--probe 28]
"""
from __future__ import annotations

import argparse
import csv
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (die, extract, find_assemblies, load_config, log, read_fasta,
                    revcomp, stage_dir, Feature)

PROD = re.compile(r"product=([^;]*)")


# Rango de longitud aceptable para una copia de 16S. Medido sobre las 3547
# copias anotadas del conjunto: mediana 1503 nt y el 98,9 % entre 1450 y 1550.
# El límite inferior se baja a 1350 y no a 1400 porque barrnap predice los
# extremos con Infernal y recorta unos nucleótidos: hay copias legítimas de
# 1398 y 1399 nt que un umbral de 1400 descartaría por uno o dos. A 1350 siguen
# fuera los fragmentos reales, que en los casos vistos no pasan de 1186 nt.
LARGO_MIN_16S = 1350
LARGO_MAX_16S = 1700


def copias_barrnap(fna: Path, seqs: Dict[str, str]) -> List[str]:
    """Copias de 16S predichas con barrnap, para genomas sin rRNA anotado.

    Hay 13 ensamblados del conjunto cuyo GFF no trae ninguna anotación de 16S
    aunque la secuencia sí lo contiene; siete son aislados chilenos depositados
    en GenBank. barrnap (Seemann) los localiza con los modelos de covarianza de
    Rfam, que es lo que usan los anotadores completos para rRNA.

    Devuelve lista vacía si barrnap no está instalado: es un respaldo, no un
    requisito, y el módulo funciona sin él con los genomas ya anotados.
    """
    if not shutil.which("barrnap"):
        return []
    try:
        pr = subprocess.run(["barrnap", "--kingdom", "bac", "--quiet", str(fna)],
                            capture_output=True, text=True, timeout=600)
    except (subprocess.TimeoutExpired, OSError):
        return []
    if pr.returncode != 0:
        return []
    out = []
    for line in pr.stdout.splitlines():
        if line.startswith("#"):
            continue
        f = line.rstrip("\n").split("\t")
        if len(f) < 9 or f[2] != "rRNA" or "16S" not in f[8]:
            continue
        feat = Feature(seqid=f[0], kind=f[2], start=int(f[3]), end=int(f[4]),
                       strand=f[6], attrs={"product": "16S ribosomal RNA"})
        sq = extract(seqs, feat)
        if sq and LARGO_MIN_16S <= len(sq) <= LARGO_MAX_16S:
            out.append(sq.upper())
    return out


def fragmentos_16s(fna: Path, seqs: Dict[str, str]) -> List[str]:
    """Trozos de 16S de cualquier longitud, para VERIFICAR, no para diseñar.

    En un ensamblado fragmentado las repeticiones de rRNA colapsan y el 16S
    queda partido entre contigs: se ven trozos de 500 a 700 nt en lugar de una
    copia de 1500. Esos trozos no sirven para medir conservación —falsearían
    el recuento de copias— pero sí para responder una pregunta distinta: si el
    sitio del crRNA está presente en ese aislado.
    """
    if not shutil.which("barrnap"):
        return []
    try:
        pr = subprocess.run(["barrnap", "--kingdom", "bac", "--quiet", str(fna)],
                            capture_output=True, text=True, timeout=600)
    except (subprocess.TimeoutExpired, OSError):
        return []
    out = []
    for line in pr.stdout.splitlines():
        if line.startswith("#"):
            continue
        f = line.rstrip("\n").split("\t")
        if len(f) < 9 or f[2] != "rRNA" or "16S" not in f[8]:
            continue
        feat = Feature(seqid=f[0], kind=f[2], start=int(f[3]), end=int(f[4]),
                       strand=f[6], attrs={"product": "16S ribosomal RNA"})
        sq = extract(seqs, feat)
        if sq:
            out.append(sq.upper())
    return out


def copias_16s(gff: Path, seqs: Dict[str, str]) -> List[str]:
    """Todas las copias del 16S de un genoma, en su orientación génica."""
    out = []
    for line in open(gff):
        if line.startswith("#"):
            continue
        f = line.rstrip("\n").split("\t")
        if len(f) < 9 or f[2] != "rRNA":
            continue
        m = PROD.search(f[8])
        if not m or "16S ribosomal RNA" not in m.group(1):
            continue
        feat = Feature(seqid=f[0], kind=f[2], start=int(f[3]), end=int(f[4]),
                       strand=f[6], attrs={"product": m.group(1)})
        s = extract(seqs, feat)
        if s and LARGO_MIN_16S <= len(s) <= LARGO_MAX_16S:   # descarta fragmentos
            out.append(s.upper())
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--probe", type=int, default=28)
    ap.add_argument("--max-genomas", type=int, default=0,
                    help="limita el número de genomas, para pruebas")
    args = ap.parse_args()

    cfg = load_config()
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "11_control")
    k = args.probe

    asms = find_assemblies(data / "01_download")
    accs = sorted(asms)
    if args.max_genomas:
        accs = accs[:args.max_genomas]
    log(f"Genomas: {len(accs)}")

    # --- 1. extraer todas las copias ---
    por_genoma: Dict[str, List[str]] = {}
    n_copias = Counter()
    n_rescatados = 0
    rescatados: List[str] = []
    for i, acc in enumerate(accs, 1):
        a = asms[acc]
        try:
            seqs_g = read_fasta(a.fna)
            cps = copias_16s(a.gff, seqs_g)
            if not cps:
                # Sin 16S anotado: se intenta predecirlo. Las copias así
                # obtenidas se marcan para que quede claro de dónde salen.
                cps = copias_barrnap(a.fna, seqs_g)
                if cps:
                    n_rescatados += 1
                    rescatados.append(a.accession)
        except Exception as exc:
            log(f"  {acc}: no se pudo leer ({exc})")
            continue
        if cps:
            por_genoma[acc] = cps
        n_copias[len(cps)] += 1
        if i % 60 == 0:
            log(f"  {i}/{len(accs)}...")
    if n_rescatados:
        log(f"  rescatados con barrnap: {n_rescatados} genomas sin 16S anotado "
            f"({', '.join(rescatados[:5])}"
            f"{', ...' if len(rescatados) > 5 else ''})")
    elif not shutil.which("barrnap"):
        log("  barrnap no está instalado: los genomas sin 16S anotado quedan "
            "fuera (ver D32)")
    log(f"  genomas con 16S: {len(por_genoma)}/{len(accs)}")
    log(f"  copias por genoma: {dict(sorted(n_copias.items()))}")

    todas = [c for cps in por_genoma.values() for c in cps]
    log(f"  copias en total: {len(todas)}")

    # --- 2. heterogeneidad dentro de cada genoma ---
    heter = sum(1 for cps in por_genoma.values() if len(set(cps)) > 1)
    log(f"\nGenomas cuyas copias NO son todas idénticas: {heter}/{len(por_genoma)}")
    if heter:
        ejemplo = next(cps for cps in por_genoma.values() if len(set(cps)) > 1)
        log(f"  ejemplo: {len(ejemplo)} copias, {len(set(ejemplo))} variantes distintas")

    # --- 3. ventanas que detectan a cada aislado ---
    # El criterio no es estar en todas las copias, que no lo cumple ninguna
    # ventana: con el 16S basta con que cada genoma tenga AL MENOS UNA copia
    # que la lleve, porque es esa copia la que dará señal. Lo que sí hay que
    # exigir después es que los partidores estén en esa misma copia (D22).
    if not por_genoma:
        die("no hay copias de 16S que analizar: ejecuta antes el módulo 01 "
            "(y comprueba que barrnap encontró el gen)")
    base = por_genoma[sorted(por_genoma)[0]][0]
    cand = {base[i:i + k] for i in range(len(base) - k + 1) if "N" not in base[i:i + k]}
    log(f"\nVentanas de {k} nt en la primera copia: {len(cand)}")
    for cps in por_genoma.values():
        unidas = "\x00".join(cps)
        cand = {w for w in cand if w in unidas}
        if not cand:
            die("ninguna ventana aparece en todos los genomas, ni siquiera en "
                "una copia de cada uno")
    log(f"  en al menos una copia de los {len(por_genoma)} genomas: {len(cand)}")
    # cuántas copias la llevan, como indicador de la señal esperada
    frac = {}
    for w in cand:
        frac[w] = sum(1 for c in todas if w in c)
    universales = [w for w in cand if frac[w] == len(todas)]
    log(f"  de ellas, en las {len(todas)} copias: {len(universales)}")

    # --- 4. descartar las que aparecen en otras especies ---
    excl = data / "08_specificity" / "exclusion.fasta"
    if not excl.exists():
        die("falta la base de exclusión; ejecuta antes el módulo 08")
    ex = "\x00".join(s.upper() for s in read_fasta(excl).values())
    ex_rc = revcomp(ex.replace("\x00", "N"))
    especificas = [w for w in sorted(cand) if w not in ex and w not in ex_rc]
    log(f"  y ausentes en las especies de exclusión: {len(especificas)}")
    if not especificas:
        die("ninguna ventana conservada es específica; revisa D04")

    # --- 5. filtros de oligo ---
    def apto(w: str) -> bool:
        gc = (w.count("G") + w.count("C")) / len(w)
        return 0.30 <= gc <= 0.70 and "TTTT" not in w and "GGGG" not in w \
            and not w.startswith("G")
    finales = [w for w in especificas if apto(w)]
    log(f"  tras los filtros de GC, homopolímeros y G inicial: {len(finales)}")

    # --- 6. posición en la referencia y verificación ---
    ref_acc = cfg["align"]["reference"]
    ref_cps = por_genoma.get(ref_acc) or por_genoma[sorted(por_genoma)[0]]
    ref = ref_cps[0]
    filas = []
    for w in finales:
        p = ref.find(w)
        n_cop = sum(1 for c in todas if w in c)
        filas.append({
            "secuencia_blanco": w,
            "spacer": revcomp(w),
            "pos_en_16S": p + 1 if p >= 0 else "",
            "gc": round((w.count("G") + w.count("C")) / len(w), 3),
            "copias_que_la_llevan": f"{n_cop}/{len(todas)}",
            "frac_copias": round(n_cop / len(todas), 3),
            "genomas_con_alguna_copia": sum(
                1 for cps in por_genoma.values() if any(w in c for c in cps)),
            "genomas": f"{len(por_genoma)}/{len(por_genoma)}",
            "en_exclusion": "no",
        })
    filas.sort(key=lambda r: (r["pos_en_16S"] if r["pos_en_16S"] != "" else 9999))

    # --- 7. partidores que acompañen al crRNA EN LA MISMA COPIA ---
    # Si el sitio del crRNA y los partidores están en copias distintas, lo que
    # se amplifica no es lo que se reconoce. Por eso la comprobación se hace
    # copia a copia, no genoma a genoma (D22).
    p_largo = int(cfg["design"]["primer_length"])
    gc_lo, gc_hi = cfg["design"]["primer_gc_bounds"]
    max_amp = int(cfg["design"]["max_target_length"])

    def ok_primer(w: str) -> bool:
        g = (w.count("G") + w.count("C")) / len(w)
        return gc_lo <= g <= gc_hi and "TTTTT" not in w and "GGGG" not in w

    log("\nBuscando partidores en la misma copia que el blanco...")
    mejores = sorted(filas, key=lambda r: -r["frac_copias"])[:25]
    completos = []
    for r in mejores:
        w = r["secuencia_blanco"]
        pos = ref.find(w)
        if pos < 0:
            continue
        izq = der = None
        for fin in range(pos, max(p_largo, pos - max_amp // 2), -1):
            c = ref[fin - p_largo:fin]
            if len(c) == p_largo and ok_primer(c):
                izq = (c, fin - p_largo + 1, fin)
                break
        for ini in range(pos + k, min(len(ref) - p_largo, pos + max_amp)):
            c = ref[ini:ini + p_largo]
            if len(c) == p_largo and ok_primer(c):
                der = (c, ini + 1, ini + p_largo)
                break
        if not izq or not der:
            continue
        # genomas en los que alguna copia lleva los tres elementos
        g_ok = sum(1 for cps in por_genoma.values()
                   if any(w in c and izq[0] in c and der[0] in c for c in cps))
        # copias completas, y copias de exclusión que llevarían el amplicón
        c_ok = sum(1 for c in todas if w in c and izq[0] in c and der[0] in c)
        amp_ex = (izq[0] in ex or revcomp(izq[0]) in ex) and \
                 (der[0] in ex or revcomp(der[0]) in ex)
        r.update({
            "primer_fw": izq[0], "primer_rv": revcomp(der[0]),
            "amplicon_ini": izq[1], "amplicon_fin": der[2],
            "amplicon_largo": der[2] - izq[1] + 1,
            "genomas_completos": f"{g_ok}/{len(por_genoma)}",
            "copias_completas": f"{c_ok}/{len(todas)}",
            "partidores_en_exclusion": "si" if amp_ex else "no",
        })
        completos.append(r)
    log(f"  diseños completos: {len(completos)} de {len(mejores)} evaluados")
    if completos:
        log(f"\n{'pos':>5}{'amplicón':>10}{'genomas':>12}{'copias':>13}"
            f"{'part. universales':>19}")
        for r in sorted(completos, key=lambda x: -int(x['genomas_completos'].split('/')[0]))[:8]:
            log(f"{str(r['pos_en_16S']):>5}{r['amplicon_largo']:>10}"
                f"{r['genomas_completos']:>12}{r['copias_completas']:>13}"
                f"{r['partidores_en_exclusion']:>19}")
        filas = completos + [f for f in filas if "primer_fw" not in f]

    path = out / "control_16S.tsv"
    with open(path, "w", newline="") as fh:
        campos = []
        for f in filas:
            for c in f:
                if c not in campos:
                    campos.append(c)
        w_ = csv.DictWriter(fh, delimiter="\t", fieldnames=campos, restval="")
        w_.writeheader()
        w_.writerows(filas)
    log(f"\nCandidatos de control: {path}")
    log(f"\n{'pos en 16S':>11}{'GC':>7}{'copias':>14}")
    for r in filas[:12]:
        log(f"{str(r['pos_en_16S']):>11}{r['gc']:>7}{r['copias_que_la_llevan']:>14}")
    if len(filas) > 12:
        log(f"  ... y {len(filas) - 12} más")
    log(f"\nTodas están en al menos una copia de cada uno de los "
        f"{len(por_genoma)} genomas y en ninguna especie de exclusión.")
    log(f"En las {len(todas)} copias sin excepción: "
        f"{sum(1 for r in filas if r['frac_copias'] == 1.0)} de {len(filas)}.")

    # --- verificación sobre los genomas sin copia completa ---
    # Son ensamblados fragmentados donde el 16S queda partido entre contigs.
    # No entran en el diseño, pero sus trozos sirven para saber si el sitio del
    # crRNA está presente en esos aislados, que es lo que de verdad importa
    # para la cobertura del control.
    sin_copia = [a for a in accs if a not in por_genoma]
    con_primers = [r for r in filas if r.get("primer_fw")]
    if sin_copia and con_primers:
        mejor = max(con_primers,
                    key=lambda r: int(str(r["genomas_completos"]).split("/")[0]))
        blanco = str(mejor["secuencia_blanco"]).upper()
        n_blanco = 0
        for acc in sin_copia:
            a = asms.get(acc)
            if not a:
                continue
            try:
                frs = fragmentos_16s(a.fna, read_fasta(a.fna))
            except Exception:
                continue
            if any(blanco in x for x in frs):
                n_blanco += 1
        log(f"\nGenomas sin una copia completa de 16S: {len(sin_copia)}. "
            f"En {n_blanco} de ellos el sitio del crRNA sí está presente, "
            f"en fragmentos cortados por el ensamblado.")
        log(f"Cobertura efectiva del sitio: "
            f"{len(por_genoma) + n_blanco}/{len(accs)} genomas.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
