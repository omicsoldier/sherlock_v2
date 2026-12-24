#!/usr/bin/env python3
"""Dominios funcionales de cada proteína del panel, desde UniProt.

El pipeline sabe dónde cae cada blanco en su gen, pero no qué parte de la
proteína es esa. Para interpretar un diseño eso importa: un blanco sobre el
dominio glucosiltransferasa de TcdB no significa lo mismo que uno sobre las
repeticiones C-terminales, que son la parte que más varía entre cepas y la que
los esquemas de subtipos usan para clasificar.

Este módulo pide a UniProt los dominios anotados de cada gen del panel, los
traduce de aminoácido a nucleótido del CDS y los guarda. No inventa límites: si
UniProt no anota un dominio para un gen, ese gen se queda sin dominios y la
figura lo dibuja liso, que es lo honesto.

Los cuatro dominios de las toxinas grandes están descritos en Albesa-Jové et al.
2010, J Mol Biol 396:1260-70 (doi:10.1016/j.jmb.2010.01.012), que es la fuente
que la anotación de UniProt refleja.

    python workflow/26_domains.py [--config RUTA]
"""
from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load_config, log, stage_dir  # noqa: E402

API = "https://rest.uniprot.org/uniprotkb/search"
# Qué anotaciones interesan. Las de interacción con receptores son demasiado
# finas para una figura de gen entero, y las dejarían ilegible.
TIPOS = ("Domain", "Region")
IGNORAR = ("Interaction with", "Disordered", "Note=")


def consulta(gen: str, taxon: str, timeout: int = 120) -> list:
    """Dominios anotados de un gen, de la entrada más completa que haya."""
    q = (f"{API}?query=gene:{gen}+AND+organism_id:{taxon}"
         f"&fields=accession,protein_name,sequence,ft_domain,ft_region"
         f"&format=json&size=10")
    r = subprocess.run(["curl", "-s", "--max-time", str(timeout), q],
                       capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip():
        return []
    try:
        res = json.loads(r.stdout).get("results", [])
    except json.JSONDecodeError:
        return []
    if not res:
        return []
    # la entrada con más anotación, que suele ser la revisada
    mejor = max(res, key=lambda e: len(e.get("features", [])))
    largo_aa = mejor.get("sequence", {}).get("length", 0)
    fuera = []
    for f in mejor.get("features", []):
        if f.get("type") not in TIPOS:
            continue
        desc = (f.get("description") or "").strip()
        if any(desc.startswith(x) for x in IGNORAR):
            continue
        loc = f.get("location", {})
        try:
            a = int(loc["start"]["value"])
            b = int(loc["end"]["value"])
        except (KeyError, TypeError, ValueError):
            continue
        fuera.append({
            "gen": gen, "accession": mejor.get("primaryAccession", ""),
            "largo_aa": largo_aa, "tipo": f["type"],
            "descripcion": desc or f["type"],
            "aa_inicio": a, "aa_fin": b,
            # El CDS lleva tres nucleótidos por aminoácido; el codón 1 empieza
            # en el nucleótido 1, de modo que el aminoácido n ocupa de
            # 3n-2 a 3n.
            "nt_inicio": 3 * a - 2, "nt_fin": 3 * b,
        })
    return fuera


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=None)
    args = ap.parse_args()
    cfg = load_config(args.config)
    data = stage_dir(cfg, "")
    out = stage_dir(cfg, "26_domains")
    taxon = str(cfg["organism"]["taxon_id"])

    sint = data / "09_report" / "sintesis.tsv"
    genes = sorted({r["gen"] for r in csv.DictReader(open(sint), delimiter="\t")}) \
        if sint.is_file() else list(cfg["align"]["genes"])
    log(f"genes a consultar: {', '.join(genes)}\n")

    filas = []
    for g in genes:
        d = consulta(g, taxon)
        if d:
            log(f"{g}: {len(d)} anotaciones  ({d[0]['accession']}, "
                f"{d[0]['largo_aa']} aa)")
            for x in d:
                log(f"    {x['descripcion'][:42]:<44} aa "
                    f"{x['aa_inicio']}-{x['aa_fin']}")
        else:
            log(f"{g}: sin dominios anotados en UniProt")
        filas += d

    f_out = out / "dominios.tsv"
    campos = ["gen", "accession", "largo_aa", "tipo", "descripcion",
              "aa_inicio", "aa_fin", "nt_inicio", "nt_fin"]
    with open(f_out, "w", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                           fieldnames=campos)
        w.writeheader()
        w.writerows(filas)
    log(f"\n{len(filas)} anotaciones escritas en {f_out}")
    if not filas:
        log("ninguna: la figura de dominios no se dibujará")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
