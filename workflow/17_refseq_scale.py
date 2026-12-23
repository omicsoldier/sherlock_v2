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
from common import log, revcomp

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
    sint = list(csv.DictReader(
        open(data / "09_report" / "sintesis.tsv"), delimiter="\t"))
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
        elif r.get("tipo") == "partidor_fw_T7":
            d["partidor"] = seq.split(t7)[-1] if t7 in seq else seq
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
                **({"partidor": base[g]["partidor"]}
                   if g in base and "partidor" in base[g] else {}),
            }
    genes = sorted(sondas)
    log(f"sondas a medir: {len(genes)}\n")

    # presentes[gen] = genomas donde el gen está; acierta[gen] = y el sitio también
    presentes = {g: 0 for g in genes}
    acierta = {g: 0 for g in genes}
    fallos: List[dict] = []
    hechos = 0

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
            for gen in genes:
                s = sondas[gen]
                hay_sitio = busca(texto, s["sitio"])
                hay_gen = hay_sitio or (
                    "partidor" in s and busca(texto, s["partidor"]))
                if hay_gen:
                    presentes[gen] += 1
                    if hay_sitio:
                        acierta[gen] += 1
                    else:
                        fallos.append({"acc": acc, "gen": gen})
            hechos += 1

        pct = ", ".join(
            f"{g} {acierta[g]}/{presentes[g]}" for g in genes)
        log(f"  {hechos}/{len(accs)} genomas · {pct}")
        shutil.rmtree(tmp, ignore_errors=True)

    log(f"\nComprobados {hechos} genomas de RefSeq no usados antes.\n")
    log(f"{'gen':<8}{'gen presente':>14}{'sitio intacto':>15}{'cobertura':>12}")
    filas = []
    for g in genes:
        p, a = presentes[g], acierta[g]
        cob = 100.0 * a / p if p else 0.0
        log(f"{g:<8}{p:>14}{a:>15}{cob:>11.2f}%")
        filas.append({"gen": g, "genomas_con_el_gen": p,
                      "sitio_intacto": a, "cobertura_pct": round(cob, 2)})
    import csv as _csv
    with open(out / "cobertura.tsv", "w", newline="") as fh:
        w = _csv.DictWriter(fh, delimiter="\t",
                            fieldnames=["gen", "genomas_con_el_gen",
                                        "sitio_intacto", "cobertura_pct"])
        w.writeheader()
        w.writerows(filas)
    if fallos:
        with open(out / "fallos.tsv", "w", newline="") as fh:
            w = _csv.DictWriter(fh, delimiter="\t", fieldnames=["acc", "gen"])
            w.writeheader()
            w.writerows(fallos)
        log(f"\n{len(fallos)} casos en que el gen está y el sitio cambió: "
            f"{out / 'fallos.tsv'}")
    log(f"\nescrito en {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
