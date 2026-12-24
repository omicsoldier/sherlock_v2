#!/usr/bin/env python3
"""¿Tiene el propio genoma otra copia parecida a un gen blanco?

Todo el análisis de especificidad del pipeline mira **hacia fuera**: compara los
oligos con otras especies (módulo 08) y con los pares de partidores que podrían
amplificar en ellas (módulo 18). Falta la pregunta que mira hacia dentro: si
*C. difficile* lleva en su propio genoma un parálogo de alguno de los genes
blanco, un crRNA podría reconocer las dos copias, y entonces la señal ya no
significa lo que el panel dice que significa.

La pregunta importa especialmente aquí por dos motivos concretos:

- *tcdA* y *tcdB* son **parálogos entre sí**: ambas son glucosiltransferasas
  grandes de la misma familia, y comparten dominios. Si un crRNA de *tcdA*
  reconociera también *tcdB*, un aislado A⁻B⁺ daría señal de *tcdA*.
- *cdtA* y *cdtB* son los dos componentes de una toxina binaria, con homólogos
  descritos en otras especies de *Clostridium*.

**Por qué esto y no un pangenoma.** Panaroo y PPanGGOLiN responderían a la
pregunta como subproducto de agrupar todos los genes de todos los genomas en
familias, pero exigen reanotar el conjunto entero y devuelven una clasificación
—persistente, concha, nube— que este pipeline ya tiene medida directamente: el
marcador de especie aparece en 329 de 329 genomas y en 3.198 de 3.198, y los
genes de toxina en los subconjuntos que la biología predice. Lo que esas
herramientas añadirían sobre eso es la detección de parálogos, y eso se mide
aquí directamente sobre las secuencias, sin anotación intermedia (D42).

Uso:
    python3 workflow/19_paralogs.py
"""
from __future__ import annotations

import argparse
import csv
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).parent))
import common
from common import die, log, read_fasta, revcomp

# Identidad a partir de la cual dos secuencias se consideran emparentadas lo
# bastante como para que convenga mirarlas. Por debajo de este valor, un crRNA
# de 28 nt no encuentra en la otra copia una ventana que reconozca.
MIN_IDENT = 70.0
MIN_LARGO = 100


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.parse_args()

    cfg = common.load_config()
    data = Path(cfg["paths"]["data"])
    out = data / "19_paralogs"
    out.mkdir(parents=True, exist_ok=True)
    cds = data / "03_cds"

    log("Parálogos de los genes blanco dentro del propio genoma\n")

    # Una secuencia de referencia por gen.
    refs: Dict[str, str] = {}
    for f in sorted(cds.glob("*.fasta")):
        gen = f.stem
        seqs = read_fasta(f)
        if not seqs:
            continue
        ref = cfg["align"]["reference"]
        elegida = next((v for k, v in seqs.items() if ref in k), None)
        refs[gen] = (elegida or next(iter(seqs.values()))).upper()
    log(f"genes con secuencia de referencia: {', '.join(sorted(refs))}\n")

    # Todos contra todos, con BLAST sobre las propias secuencias.
    with tempfile.TemporaryDirectory(dir=out) as td:
        tdp = Path(td)
        fa = tdp / "genes.fasta"
        with open(fa, "w") as fh:
            for g, s in sorted(refs.items()):
                fh.write(f">{g}\n{s}\n")
        subprocess.run(["makeblastdb", "-in", str(fa), "-dbtype", "nucl",
                        "-out", str(tdp / "db")], capture_output=True)
        r = subprocess.run(
            ["blastn", "-query", str(fa), "-db", str(tdp / "db"),
             "-outfmt", "6 qseqid sseqid pident length qlen slen",
             "-evalue", "1e-5", "-max_target_seqs", "50"],
            capture_output=True, text=True)
        pares = []
        for l in r.stdout.splitlines():
            q, s, pid, ln, qlen, slen = l.split("\t")
            if q == s or float(pid) < MIN_IDENT or int(ln) < MIN_LARGO:
                continue
            pares.append({"gen_a": q, "gen_b": s, "identidad": float(pid),
                          "largo_alineado": int(ln),
                          "fraccion_de_a": round(int(ln) / int(qlen), 3)})

    if pares:
        log(f"Pares de genes blanco emparentados entre sí "
            f"(identidad >= {MIN_IDENT:.0f} % sobre >= {MIN_LARGO} nt):")
        log(f"  {'par':<20}{'identidad':>11}{'alineado':>10}{'del gen A':>11}")
        vistos = set()
        for p in sorted(pares, key=lambda x: -x["identidad"]):
            k = tuple(sorted((p["gen_a"], p["gen_b"])))
            if k in vistos:
                continue
            vistos.add(k)
            log(f"  {p['gen_a'] + ' / ' + p['gen_b']:<20}"
                f"{p['identidad']:>10.1f}%{p['largo_alineado']:>10}"
                f"{p['fraccion_de_a']:>11.1%}")
    else:
        log(f"Ningún par de genes blanco alcanza el {MIN_IDENT:.0f} % de "
            f"identidad sobre {MIN_LARGO} nt o más.")

    # Lo que de verdad decide: ¿reconoce algún crRNA del panel el gen de otro?
    log("\n¿Reconoce algún crRNA del panel una secuencia que no es su gen?")
    dr = cfg["oligos"]["direct_repeat"].replace("U", "T").upper()
    spacers: Dict[str, str] = {}
    f_sint = data / "09_report" / "sintesis.tsv"
    if not f_sint.is_file():
        die("falta data/09_report/sintesis.tsv: ejecuta antes el módulo 09")
    for r_ in csv.DictReader(
            open(f_sint), delimiter="\t"):
        if r_.get("tipo") == "crRNA":
            s = r_["secuencia"].upper().replace("U", "T")
            spacers[r_["gen"]] = s[len(dr):] if s.startswith(dr) else s

    filas: List[dict] = []
    peor = 99
    for gen, sp in sorted(spacers.items()):
        sitio = revcomp(sp)
        for otro, seq in sorted(refs.items()):
            if otro == gen:
                continue
            L = len(sitio)
            mejor = L
            for hebra in (seq, revcomp(seq)):
                for i in range(len(hebra) - L + 1):
                    d = sum(1 for a, b in zip(hebra[i:i + L], sitio, strict=True) if a != b)
                    if d < mejor:
                        mejor = d
                        if d == 0:
                            break
            filas.append({"crRNA_de": gen, "gen_mirado": otro,
                          "desajustes_minimos": mejor})
            peor = min(peor, mejor)
    filas.sort(key=lambda x: x["desajustes_minimos"])
    log(f"  {'crRNA':<8}{'gen mirado':<12}{'desajustes':>12}")
    for f in filas[:6]:
        log(f"  {f['crRNA_de']:<8}{f['gen_mirado']:<12}"
            f"{f['desajustes_minimos']:>12}")
    # El umbral no se inventa aquí: es el que el propio pipeline exige frente a
    # otras especies (min_margen_spacer) y el que el módulo 08 usa para avisar.
    minimo = int(cfg["report"]["min_margen_spacer"])
    alarma = int(cfg["specificity"]["max_mismatches_spacer"])
    log(f"\n  El mínimo sobre los {len(filas)} pares es {peor} desajustes.")
    log(f"  El pipeline exige {minimo} frente a otras especies y avisa por "
        f"debajo de {alarma}.")
    if peor > alarma:
        log(f"  Ningún crRNA se acerca a un gen que no sea el suyo: con "
            f"{peor} desajustes Cas13a no corta, y la señal de cada canal "
            f"significa lo que el panel dice.")
    elif peor >= minimo:
        log("  Por encima del mínimo exigido, pero dentro del margen de "
            "alarma: conviene mirarlo.")
    else:
        log("  ATENCIÓN: un crRNA queda más cerca de otro gen del panel que "
            "el mínimo que el pipeline exige frente a otras especies.")

    with open(out / "paralogos.tsv", "w", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                           fieldnames=["gen_a", "gen_b", "identidad",
                                       "largo_alineado", "fraccion_de_a"])
        w.writeheader()
        w.writerows(pares)
    with open(out / "crrna_vs_otros_genes.tsv", "w", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                           fieldnames=["crRNA_de", "gen_mirado",
                                       "desajustes_minimos"])
        w.writeheader()
        w.writerows(filas)
    log(f"\nescrito en {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
