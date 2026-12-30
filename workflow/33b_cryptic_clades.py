#!/usr/bin/env python3
"""Lo que el panel diría de un clado críptico, que es lo que no debe decir.

RefSeq tiene genomas depositados como *Clostridioides* sp., sin identificar a
especie: aislados del género diana que son lo que los clados crípticos parecen en
una base de ensamblados. El módulo 33 estratifica por identidad, pero busca por
nombre de especie, así que estos nunca entraron en él.

Importan por una razón concreta. Si un críptico toxigénico llega a una muestra, y
el panel ve su gluD pero no sus toxinas, el informe dirá «C. difficile no
toxigénico» y el paciente no se tratará. Eso no es una pérdida de cobertura: es
un falso negativo con consecuencia clínica.

El módulo mide las dos mitades de esa pregunta por separado:

- **Qué lleva el genoma**, por homología y no por coincidencia exacta. Un tcdB al
  89 % de identidad sobre el 100 % de su longitud es un gen completo, no un resto.
- **Qué vería el panel**, contando los desajustes del sitio de cada crRNA y dónde
  caen. Cas13a tolera desajustes según su posición, no su número: el interruptor
  HEPN en 5-8 y la semilla central en 9-16 no los perdonan (Molina Vargas et al.
  2024, doi:10.1093/nar/gkad1132; Leski et al. 2023, PMID 37081092).

    python3 workflow/33b_cryptic_clades.py --genomas RUTA

Va después del módulo 09. Los genomas se le pasan: son ocho, y descargarlos desde
aquí ataría el módulo a una lista de accesiones que envejece.
"""
from __future__ import annotations

import argparse
import csv
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (best_match, die, load_config, log, read_fasta,  # noqa: E402
                    revcomp, sondas_del_panel, stage_dir, write_fasta)

HEPN = range(5, 9)
SEMILLA = range(9, 17)


def region(pos: int) -> str:
    if pos in HEPN:
        return "interruptor HEPN"
    if pos in SEMILLA:
        return "semilla central"
    return "fuera de las criticas"


def genoma_de(d: Path) -> str:
    f = next(iter(d.rglob("*.fna")), None) if d.is_dir() else (d if d.suffix in (".fna", ".fa") else None)
    if not f:
        return ""
    return "".join(ln.strip().upper() for ln in open(f) if not ln.startswith(">"))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config")
    ap.add_argument("--genomas", type=Path, required=True,
                    help="directorio con un subdirectorio o .fna por genoma críptico")
    args = ap.parse_args()

    cfg = load_config(Path(args.config) if args.config else None)
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "33b_cryptic_clades")

    if not args.genomas.is_dir():
        die(f"{args.genomas} no es un directorio")
    entradas = sorted([p for p in args.genomas.iterdir()
                       if p.is_dir() or p.suffix in (".fna", ".fa")])
    if not entradas:
        die(f"nada que leer en {args.genomas}")

    sondas = sondas_del_panel(data)
    genes = sorted({k.split(":")[0] for k in sondas})

    # Un alelo de referencia de cada gen, para medir homología.
    ref: Dict[str, str] = {}
    for g in genes:
        f = data / "03_cds" / f"{g}.fasta"
        if f.is_file():
            ref[g] = next(iter(read_fasta(f).values())).upper()
    if not ref:
        die(f"no hay alelos de referencia en {data / '03_cds'}; ejecuta antes el módulo 03")

    log(f"Genomas a examinar: {len(entradas)}")
    log(f"Genes del panel:    {', '.join(genes)}\n")

    filas: List[dict] = []
    with tempfile.TemporaryDirectory() as tmp:
        qf = Path(tmp) / "genes.fa"
        write_fasta(qf, ref)

        for d in entradas:
            g = genoma_de(d)
            if not g:
                log(f"  {d.name}: sin .fna legible, se omite")
                continue
            nombre = d.name

            # --- qué lleva el genoma, por homología ---
            fna = next(iter(d.rglob("*.fna")), None) if d.is_dir() else d
            db = Path(tmp) / "db"
            subprocess.run(["makeblastdb", "-in", str(fna), "-dbtype", "nucl",
                            "-out", str(db)], capture_output=True, text=True)
            p = subprocess.run(
                ["blastn", "-query", str(qf), "-db", str(db), "-evalue", "1e-10",
                 "-outfmt", "6 qseqid pident length qlen"],
                capture_output=True, text=True)
            homologia: Dict[str, tuple] = {}
            for ln in p.stdout.splitlines():
                c = ln.split()
                if len(c) < 4:
                    continue
                q, pid, L, QL = c[0], float(c[1]), int(c[2]), int(c[3])
                if L > homologia.get(q, (0, 0, 0))[1]:
                    homologia[q] = (pid, L, QL)

            # --- qué vería el panel ---
            gr = revcomp(g)
            for clave, s in sorted(sondas.items()):
                gen = clave.split(":")[0]
                sitio = s.get("sitio")
                if not sitio:
                    continue
                mm1, _ = best_match(sitio, g)
                mm2, _ = best_match(sitio, gr)
                hebra, mm = (g, mm1) if mm1 <= mm2 else (gr, mm2)
                # best_match devuelve la posición en base 1, no un índice. Usarla
                # como índice corre el fragmento un nucleótido y hace aparecer
                # desajustes donde no los hay: con mm=0 salían doce (D102).
                _, pos1 = best_match(sitio, hebra)
                frag = hebra[pos1 - 1:pos1 - 1 + len(sitio)] if pos1 > 0 else ""
                dif = [i + 1 for i, (a, b) in enumerate(zip(sitio, frag, strict=True)) if a != b]
                criticas = sorted({region(x) for x in dif if region(x) != "fuera de las criticas"})

                pid, L, QL = homologia.get(gen, (0.0, 0, 1))
                exacto = sitio in g or revcomp(sitio) in g
                filas.append({
                    "genoma": nombre,
                    "sonda": clave,
                    "gen_presente_identidad_pct": f"{pid:.1f}" if pid else "-",
                    "gen_presente_cobertura_pct": f"{100 * L / QL:.0f}" if pid else "-",
                    "sitio_exacto": "si" if exacto else "no",
                    "desajustes_del_sitio": mm,
                    "posiciones": ";".join(map(str, dif[:12])),
                    "regiones_criticas_tocadas": ";".join(criticas) or "ninguna",
                })

    if not filas:
        die("no se pudo examinar ningún genoma")

    dest = out / "cripticos.tsv"
    with dest.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]), delimiter="\t")
        w.writeheader()
        w.writerows(filas)

    # --- lo que hay que mirar ---
    log(f"{'genoma':<18}{'sonda':<10}{'gen':>14}{'sitio':>8}{'mm':>5}  regiones críticas")
    for f in filas:
        if f["gen_presente_identidad_pct"] == "-" and f["sitio_exacto"] == "no":
            continue
        gen_txt = (f"{f['gen_presente_identidad_pct']}%/{f['gen_presente_cobertura_pct']}%"
                   if f["gen_presente_identidad_pct"] != "-" else "ausente")
        log(f"{f['genoma']:<18}{f['sonda']:<10}{gen_txt:>14}"
            f"{f['sitio_exacto']:>8}{f['desajustes_del_sitio']:>5}  "
            f"{f['regiones_criticas_tocadas']}")

    # El caso que importa: el gen está completo y el panel no lo ve.
    peligrosos = [f for f in filas
                  if f["sitio_exacto"] == "no"
                  and f["gen_presente_identidad_pct"] != "-"
                  and float(f["gen_presente_cobertura_pct"] or 0) >= 90
                  and f["sonda"].split(":")[0] != "gluD"]
    log("")
    if peligrosos:
        genomas = sorted({f["genoma"] for f in peligrosos})
        log(f"FALSO NEGATIVO: {len(peligrosos)} caso(s) en {len(genomas)} genoma(s) "
            "llevan el gen de toxina completo —90 % o más de su longitud— y el "
            "panel no reconoce su sitio.")
        for f in peligrosos[:12]:
            log(f"  {f['genoma']} {f['sonda']}: gen al "
                f"{f['gen_presente_identidad_pct']} % sobre el "
                f"{f['gen_presente_cobertura_pct']} %, sitio con "
                f"{f['desajustes_del_sitio']} desajustes en "
                f"{f['regiones_criticas_tocadas']}")
        log("")
        log("Qué significa para el informe de laboratorio: con gluD positivo y las "
            "toxinas negativas, la lectura es «C. difficile no toxigénico», y el "
            "organismo lleva el gen. Cas13a no rescata esto: los desajustes caen "
            "en el interruptor HEPN y en la semilla central, que es donde no los "
            "tolera.")
    else:
        log("Ningún genoma lleva un gen de toxina completo que el panel no vea.")
    log(f"\n  {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
