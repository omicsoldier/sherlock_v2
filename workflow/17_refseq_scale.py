#!/usr/bin/env python3
"""Validación del panel a escala de todo RefSeq.

El pipeline diseña sobre 329 genomas y valida sobre 150 más (módulo 14). Este
módulo lleva la validación a **todos los ensamblados de RefSeq** de la especie
que pasan un filtro de calidad, que son unos 3.500: diez veces el conjunto de
diseño.

No rediseña nada. Pregunta una sola cosa, que es la que importa antes de
sintetizar: **¿el panel que ya existe sigue acertando cuando se le enseña diez
veces más diversidad de la que vio?**

Para responderla no hace falta anotación. Basta buscar en cada genoma la
secuencia del sitio blanco, en las dos hebras. Eso permite distinguir los dos
motivos por los que un genoma puede no dar señal, que no son lo mismo:

- **el gen no está** —cepa no toxigénica, o que perdió el locus binario—, en cuyo
  caso no hay nada que detectar y el genoma no cuenta como fallo;
- **el gen está pero el sitio cambió**, que sí es un fallo del diseño.

Se separan mirando si los partidores del mismo diseño están presentes: si están
y el sitio del crRNA no, el gen está y el sitio cambió.

Uso:
    python3 workflow/17_refseq_scale.py [--lote 200] [--limite N]
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).parent))
import common
from common import die, log, revcomp

API = ("https://api.ncbi.nlm.nih.gov/datasets/v2alpha/genome/taxon/1496/"
       "dataset_report?filters.assembly_source=refseq&page_size=1000")

# Filtro de calidad. Son los mismos umbrales que usa el módulo 01 para informar
# (D35), aplicados aquí como criterio de entrada: a esta escala hay ensamblados
# de vigilancia cuya fragmentación partiría un gen en dos contigs y contaría
# como fallo del diseño algo que es un defecto del ensamblado.
MIN_COMPLETITUD = 95.0
MAX_CONTAMINACION = 5.0


def catalogo(cache: Path) -> List[dict]:
    """Lista de RefSeq con sus métricas de calidad, cacheada en disco."""
    if cache.exists():
        return json.loads(cache.read_text())
    out: List[dict] = []
    tok = None
    while True:
        url = API + (f"&page_token={tok}" if tok else "")
        with urllib.request.urlopen(url, timeout=180) as r:
            d = json.load(r)
        for g in d.get("reports", []):
            ck = g.get("checkm_info") or {}
            ani = (g.get("average_nucleotide_identity") or {}).get(
                "taxonomy_check_status")
            out.append({
                "acc": g.get("accession"),
                "completitud": ck.get("completeness"),
                "contaminacion": ck.get("contamination"),
                "ani": ani,
                "nivel": (g.get("assembly_info") or {}).get("assembly_level"),
            })
        tok = d.get("next_page_token")
        if not tok:
            break
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(out))
    return out


def de_calidad(g: dict) -> bool:
    c, k, a = g.get("completitud"), g.get("contaminacion"), g.get("ani")
    return (c is not None and c >= MIN_COMPLETITUD
            and k is not None and k <= MAX_CONTAMINACION
            and a == "OK")


def sondas_del_panel(data: Path) -> Dict[str, Dict[str, str]]:
    """Del panel: por gen, el sitio del crRNA y un partidor, en DNA."""
    import csv
    f_sint = data / "09_report" / "sintesis.tsv"
    if not f_sint.is_file():
        die("falta data/09_report/sintesis.tsv: ejecuta antes el módulo 09")
    sint = list(csv.DictReader(open(f_sint), delimiter="\t"))
    cfg = common.load_config()
    dr = cfg["oligos"]["direct_repeat"].replace("U", "T").upper()
    t7 = cfg["oligos"].get("t7_promoter", "TAATACGACTCACTATAG").upper()

    sondas: Dict[str, Dict[str, str]] = {}
    for r in sint:
        gen = r["gen"]
        seq = r["secuencia"].upper().replace("U", "T")
        d = sondas.setdefault(gen, {})
        if r.get("tipo") == "crRNA":
            # El spacer es el complemento reverso del sitio en el RNA, de modo
            # que el sitio tal cual está en el genoma es su revcomp.
            spacer = seq[len(dr):] if seq.startswith(dr) else seq
            d["sitio"] = revcomp(spacer)
        elif r.get("tipo") == "crRNA_canal2":
            # Segundo canal: su propio amplicón y sus propios partidores, así
            # que se mide como una sonda aparte del gen, no como cóctel. Sin
            # esto el módulo volvería a medir un panel que no es el que se
            # sintetiza, que es el error de D48 (D50).
            spacer = seq[len(dr):] if seq.startswith(dr) else seq
            sondas[f"{gen}:canal2"] = {"sitio": revcomp(spacer)}
        elif r.get("tipo") == "partidor_fw_T7_canal2":
            sondas.setdefault(f"{gen}:canal2", {})["partidor"] = (
                seq.split(t7)[-1] if t7 in seq else seq)
        elif r.get("tipo") == "partidor_rv_canal2":
            sondas.setdefault(f"{gen}:canal2", {})["partidor_rv"] = seq
        elif r.get("tipo") == "crrna_coctel":
            # El segundo crRNA del cóctel, aparte. Se mide junto al primero para
            # saber qué añade de verdad a esta escala, sin mezclarlo con él: la
            # cobertura del panel que se sintetiza es la de los dos juntos, pero
            # conviene ver cuánto pone cada uno (D48).
            spacer = seq[len(dr):] if seq.startswith(dr) else seq
            d.setdefault("sitios_coctel", []).append(revcomp(spacer))
        elif r.get("tipo") == "partidor_fw_T7":
            d["partidor"] = seq.split(t7)[-1] if t7 in seq else seq
        elif r.get("tipo") == "partidor_rv":
            # Hace falta también el reverso: un amplicón necesita los dos, y
            # con uno solo se declaraba presente un gen que no está (D46).
            d["partidor_rv"] = seq
    return sondas


def busca(texto: str, sonda: str) -> bool:
    return sonda in texto or revcomp(sonda) in texto


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--lote", type=int, default=200)
    ap.add_argument("--limite", type=int, default=0,
                    help="probar solo los primeros N (0 = todos)")
    ap.add_argument("--candidatos", action="store_true",
                    help="medir todos los diseños del módulo 07, no solo el "
                         "panel, para ver si alguno cubre mejor a esta escala")
    args = ap.parse_args()

    cfg = common.load_config()
    data = Path(cfg["paths"]["data"])
    out = data / "17_refseq_scale"
    out.mkdir(parents=True, exist_ok=True)
    tmp = out / "_descarga"

    log("Validación del panel contra todo RefSeq\n")

    cat = catalogo(out / "catalogo.json")
    buenos = [g for g in cat if de_calidad(g)]
    log(f"RefSeq de la especie:        {len(cat)}")
    log(f"pasan el filtro de calidad:  {len(buenos)}"
        f"  (completitud >= {MIN_COMPLETITUD}, "
        f"contaminación <= {MAX_CONTAMINACION}, ANI OK)")

    # Los que el pipeline ya usó, para no contarlos como validación nueva.
    ya = set()
    for sub in ("01_download", "14_holdout"):
        d = data / sub
        if d.exists():
            ya |= {p.name for p in d.rglob("GC[AF]_*") if p.is_dir()}
    accs = [g["acc"] for g in buenos if g["acc"] not in ya]
    if args.limite:
        accs = accs[:args.limite]
    log(f"ya usados por el pipeline:   {len(ya)}")
    log(f"a comprobar aquí:            {len(accs)}\n")

    sondas = sondas_del_panel(data)
    if args.candidatos:
        # Cada diseño del módulo 07 entra como una sonda propia, con el
        # partidor del gen para saber si el gen está. Así una sola pasada
        # dice qué cobertura tendría cada alternativa a esta escala.
        import csv as _c
        base = dict(sondas)
        sondas = {}
        for r in _c.DictReader(
                open(data / "07_oligos" / "oligos.tsv"), delimiter="\t"):
            g = r["gene"]
            clave = f"{g}:r{r['rango']}"
            sondas[clave] = {
                "sitio": revcomp(r["spacer_dna"].upper()),
                **({"partidor": base[g]["partidor"],
                    "partidor_rv": base[g].get("partidor_rv", "")}
                   if g in base and "partidor" in base[g] else {}),
            }
    genes = sorted(sondas)

    # Testigos del denominador. Decidir si el gen está mirando solo las sondas
    # que se miden deja el denominador a merced del propio diseño: midiendo el
    # panel hay una sonda por gen, así que un genoma donde ese diseño falla sale
    # del denominador en vez de contar como fallo, y el diseño que peor cubre es
    # el que mejor porcentaje saca. Con tcdB la diferencia era de 36 genomas: el
    # mismo diseño daba 100 % midiendo el panel y 98,68 % midiendo todos los
    # candidatos, que es la cifra buena. Así que la presencia del gen la votan
    # siempre todos los diseños del módulo 07, se midan o no (D47).
    import csv as _c2
    testigos: Dict[str, List[str]] = {}
    for r in _c2.DictReader(
            open(data / "07_oligos" / "oligos.tsv"), delimiter="\t"):
        testigos.setdefault(r["gene"], []).append(
            revcomp(r["spacer_dna"].upper()))
    log(f"sondas a medir: {len(genes)}"
        f" · testigos del denominador: {sum(len(v) for v in testigos.values())}\n")

    # presentes[sonda] = genomas donde el gen está; acierta[sonda] = y el sitio
    # también. Con --candidatos el denominador se toma en común por gen: el gen
    # está si **cualquier** diseño de ese gen lo encuentra, no solo el que se
    # está midiendo. Sin eso cada diseño se mide contra su propio denominador,
    # que depende de su propio partidor, y los porcentajes dejan de ser
    # comparables entre sí: un diseño cuyo partidor localiza el gen en menos
    # genomas sale favorecido, porque los que no encuentra no entran en su
    # denominador en lugar de contar como fallo (D38).
    presentes = {g: 0 for g in genes}
    acierta = {g: 0 for g in genes}
    con_coctel = {g: 0 for g in genes}
    fallos: List[dict] = []
    hechos = 0
    por_gen: Dict[str, List[str]] = {}
    for clave in genes:
        por_gen.setdefault(clave.split(":")[0], []).append(clave)

    for i in range(0, len(accs), args.lote):
        lote = accs[i:i + args.lote]
        if tmp.exists():
            shutil.rmtree(tmp)
        tmp.mkdir(parents=True)
        lf = tmp / "accs.txt"
        lf.write_text("\n".join(lote))
        zp = tmp / "g.zip"
        r = subprocess.run(
            ["datasets", "download", "genome", "accession",
             "--inputfile", str(lf), "--include", "genome",
             "--filename", str(zp), "--no-progressbar"],
            capture_output=True, text=True)
        if r.returncode != 0 or not zp.exists():
            log(f"  lote {i//args.lote + 1}: la descarga falló, se omite")
            continue
        subprocess.run(["unzip", "-q", "-o", str(zp), "-d", str(tmp / "x")],
                       capture_output=True)

        for fna in (tmp / "x").rglob("*.fna"):
            acc = fna.parent.name
            texto = "".join(
                l.strip() for l in fna.read_text().splitlines()
                if not l.startswith(">")).upper()
            # Primero, por gen, si el gen está: lo decide la unión de todas
            # sus sondas, de modo que el denominador no dependa del diseño.
            sitio_de = {g: busca(texto, sondas[g]["sitio"]) for g in genes}
            coctel_de = {
                g: sitio_de[g] or any(
                    busca(texto, x) for x in sondas[g].get("sitios_coctel", []))
                for g in genes}
            votos_testigo = {
                g: sum(1 for sitio in sitios if busca(texto, sitio))
                for g, sitios in testigos.items()}
            gen_esta = {}
            for g_base, claves in por_gen.items():
                # Consenso por mayoría, no unión. La unión es frágil: basta un
                # diseño cuyo sitio aparezca fuera del gen para inflar el
                # denominador de todos los demás, y con cdtB ocurre —hay un
                # diseño que acierta en el 92 % de los genomas cuando la toxina
                # binaria solo está en una cuarta parte de las cepas, señal de
                # que su sitio no es privativo del gen. La mayoría de las
                # sondas del gen es robusta a ese caso (D38).
                votos = votos_testigo.get(g_base, 0)
                n_testigos = len(testigos.get(g_base, claves))
                if votos == 0:
                    # Un solo voto, no uno por candidato: todos los candidatos
                    # de un gen comparten el partidor del panel, de modo que
                    # contarlo una vez por candidato daba de golpe tantos votos
                    # como candidatos y bastaba para declarar presente un gen
                    # del que no aparece ni un solo sitio. Eso inflaba el
                    # denominador de cdtB en 65 genomas que no llevan el locus
                    # binario, y los contaba como fallos del diseño (D38).
                    # Los DOS partidores, no cualquiera: sin ambos no hay
                    # amplicón, y exigir uno solo contaba como presente un gen
                    # del que no aparece ningún sitio (D46).
                    votos = 1 if any(
                        busca(texto, sondas[k]["partidor"])
                        and busca(texto, sondas[k].get("partidor_rv") or "\x00")
                        for k in claves if "partidor" in sondas[k]) else 0
                # Un tercio de las sondas, nunca menos de una. La mayoría
                # estricta no sirve: con dos candidatos exigiría unanimidad, y
                # entonces un gen housekeeping presente en casi todas las cepas
                # saldría ausente en cientos de genomas solo porque uno de sus
                # dos diseños falla ahí. Un tercio sigue siendo robusto al caso
                # contrario, el de un diseño cuyo sitio aparece fuera del gen,
                # que por sí solo no alcanza el umbral (D38).
                minimo = max(1, (n_testigos + 2) // 3)
                gen_esta[g_base] = votos >= minimo
            for clave in genes:
                if gen_esta[clave.split(":")[0]]:
                    presentes[clave] += 1
                    if coctel_de[clave]:
                        con_coctel[clave] += 1
                    if sitio_de[clave]:
                        acierta[clave] += 1
                    else:
                        fallos.append({"acc": acc, "gen": clave})
            hechos += 1

        pct = ", ".join(
            f"{g} {acierta[g]}/{presentes[g]}" for g in genes)
        log(f"  {hechos}/{len(accs)} genomas · {pct}")
        shutil.rmtree(tmp, ignore_errors=True)

    log(f"\nComprobados {hechos} genomas de RefSeq no usados antes.\n")
    hay_coctel = any(sondas[g].get("sitios_coctel") for g in genes)
    cab = f"{'gen':<8}{'gen presente':>14}{'sitio intacto':>15}{'cobertura':>12}"
    log(cab + ("   con el cóctel" if hay_coctel else ""))
    filas = []
    for g in genes:
        p, a = presentes[g], acierta[g]
        cob = 100.0 * a / p if p else 0.0
        extra = ""
        if sondas[g].get("sitios_coctel"):
            c = con_coctel[g]
            extra = f"   {c} ({100.0 * c / p if p else 0:.2f}%)"
        log(f"{g:<8}{p:>14}{a:>15}{cob:>11.2f}%" + extra)
        filas.append({"gen": g, "genomas_con_el_gen": p,
                      "sitio_intacto": a, "cobertura_pct": round(cob, 2)})
    import csv as _csv
    # Las medidas se acumulan, no se reemplazan. Medir solo el panel borraba las
    # de los demás candidatos, y entonces el módulo 09 se quedaba sin el dato de
    # escala con que compara alternativas: volvía a decidir por la cobertura del
    # conjunto de diseño y recuperaba los diseños que esa misma comparación había
    # descartado. Cada clave se reescribe con la medida nueva y las que esta
    # pasada no ha medido se conservan (D48).
    previas = {}
    cob = out / "cobertura.tsv"
    if cob.exists():
        for r in _csv.DictReader(open(cob), delimiter="\t"):
            if r.get("gen"):
                previas[r["gen"]] = r
    for f in filas:
        previas[f["gen"]] = f
    with open(cob, "w", newline="") as fh:
        w = _csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                            fieldnames=["gen", "genomas_con_el_gen",
                                        "sitio_intacto", "cobertura_pct"])
        w.writeheader()
        w.writerows([previas[k] for k in sorted(previas)])
    if fallos:
        with open(out / "fallos.tsv", "w", newline="") as fh:
            w = _csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                                fieldnames=["acc", "gen"])
            w.writeheader()
            w.writerows(fallos)
        log(f"\n{len(fallos)} casos en que el gen está y el sitio cambió: "
            f"{out / 'fallos.tsv'}")
    log(f"\nescrito en {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
