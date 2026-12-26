#!/usr/bin/env python3
"""¿Están los sitios conservados en los toxinotipos, o solo en lo que se bajó?

La cobertura que el pipeline mide hasta aquí se calcula sobre los genomas que él
mismo descargó. Eso deja una pregunta abierta que Mansfield et al. 2020
(doi:10.1371/journal.ppat.1009181) plantean con claridad: *tcdB* se reparte en 12
subtipos y *tcdA* en 7, derivados de 8.839 genomas, y la variación de las toxinas
"plantea retos mayores para los ensayos diagnósticos". Un sitio conservado en 329
genomas de RefSeq puede no serlo en los toxinotipos divergentes que los estudios
de tipificación depositan por separado.

Este módulo lo comprueba sin DiffBase, que no es alcanzable desde aquí: descarga
de NCBI las secuencias de *tcdA* y *tcdB* depositadas de forma independiente,
mide por BLAST la identidad de cada una con el gen de referencia del proyecto, y
reporta la cobertura de cada crRNA **por estrato de identidad**. Esa
estratificación es lo que convierte el resultado en información: una cifra global
promedia las variantes raras con las comunes y esconde justo lo que interesa.

Dos advertencias sobre cómo leerlo, aprendidas corriéndolo:

- La búsqueda en `nuccore` devuelve **contigs de ensamblado**, no genes
  recortados. Muchos miden menos que el gen y están truncados por fuerza. Contar
  un sitio como ausente en un contig truncado produce una falsa alarma: la
  primera versión de este análisis dio 84 % de cobertura por esa razón, y la
  cifra real es 100 % en todo lo que no está truncado.
- La identidad se mide con cobertura de alineamiento mínima, para distinguir una
  variante divergente completa de un fragmento del gen.

    python workflow/33_toxinotype_check.py [--config RUTA] [--sin-descarga]
"""
from __future__ import annotations

import argparse
import csv
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import die, leer_tsv, log, revcomp, stage_dir, load_config  # noqa: E402

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
RANGOS = {"tcdB": "6000:8000", "tcdA": "7000:9000"}
COBERTURA_MIN = 90      # % del gen que un hit debe alinear para contar
ESTRATOS = (("alta (>=99 %)", 99.0), ("media (95-99 %)", 95.0),
            ("divergente (85-95 %)", 85.0))


def eutils(cgi: str, params: dict) -> str:
    url = f"{EUTILS}/{cgi}?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=180) as r:
        return r.read().decode()


def descarga(gen: str, destino: Path) -> int:
    """Las secuencias del gen depositadas en NCBI, fuera de nuestro conjunto."""
    import json
    q = (f"{gen}[Gene] AND \"Clostridioides difficile\"[orgn] "
         f"AND {RANGOS[gen]}[SLEN]")
    r = json.loads(eutils("esearch.fcgi", {
        "db": "nuccore", "term": q, "retmax": 300, "retmode": "json"}))
    ids = r["esearchresult"]["idlist"]
    if not ids:
        return 0
    time.sleep(1)
    fa = eutils("efetch.fcgi", {"db": "nuccore", "id": ",".join(ids),
                                "rettype": "fasta", "retmode": "text"})
    destino.write_text(fa)
    return fa.count(">")


def leer_fasta(p: Path) -> Dict[str, str]:
    out: Dict[str, str] = {}
    acc, buf = None, []
    for ln in open(p):
        if ln.startswith(">"):
            if acc and buf:
                out[acc] = "".join(buf).upper()
            buf, acc = [], ln[1:].split()[0]
        else:
            buf.append(ln.strip())
    if acc and buf:
        out[acc] = "".join(buf).upper()
    return out


def identidades(ref: Path, db_fa: Path, tmp: Path) -> Dict[str, float]:
    """Identidad de cada secuencia con el gen de referencia, por BLAST."""
    db = tmp / (db_fa.stem + "_db")
    subprocess.run(["makeblastdb", "-in", str(db_fa), "-dbtype", "nucl",
                    "-out", str(db)], capture_output=True, check=True)
    r = subprocess.run(
        ["blastn", "-query", str(ref), "-db", str(db), "-evalue", "1e-50",
         "-max_target_seqs", "300",
         "-outfmt", "6 sseqid pident qcovs"],
        capture_output=True, text=True, check=True)
    out: Dict[str, float] = {}
    for ln in r.stdout.splitlines():
        p = ln.split("\t")
        if len(p) < 3:
            continue
        acc, pid = p[0], float(p[1])
        try:
            cov = int(p[2])
        except ValueError:
            continue
        if cov >= COBERTURA_MIN and acc not in out:
            out[acc] = pid
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=None)
    ap.add_argument("--sin-descarga", action="store_true",
                    help="reutiliza lo ya descargado")
    args = ap.parse_args()
    cfg = load_config(args.config)
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "33_toxinotype")
    dr = cfg["oligos"]["direct_repeat"].upper().replace("U", "T")

    sint = leer_tsv(data / "09_report" / "sintesis.tsv")
    if not sint:
        die("falta data/09_report/sintesis.tsv: ejecuta antes el módulo 09")

    filas: List[dict] = []
    for gen in RANGOS:
        guias = {r["nombre"]: revcomp(
                    r["secuencia"].upper().replace("U", "T")[len(dr):])
                 for r in sint if r["gen"] == gen
                 and ("crRNA" in r["tipo"] or "crrna" in r["tipo"])}
        if not guias:
            continue
        fa = out / f"{gen}_ncbi.fasta"
        if not args.sin_descarga or not fa.is_file():
            n = descarga(gen, fa)
            log(f"  {gen}: {n} secuencias de NCBI")
        ext = leer_fasta(fa)

        f_ref = data / "03_cds" / f"{gen}.fasta"
        if not f_ref.is_file():
            continue
        r0 = max(leer_fasta(f_ref).values(), key=len)
        ref_p = out / f"ref_{gen}.fasta"
        ref_p.write_text(f">{gen}_ref\n{r0}\n")

        ident = identidades(ref_p, fa, out)
        log(f"  {gen}: {len(ident)} alinean >= {COBERTURA_MIN} % del gen")

        for etiqueta, umbral in ESTRATOS:
            techo = {99.0: 101.0, 95.0: 99.0, 85.0: 95.0}[umbral]
            accs = [a for a, p in ident.items()
                    if umbral <= p < techo and a in ext]
            if not accs:
                continue
            def tiene(b: str, a: str) -> bool:
                s = ext[a]
                return b in s or b in revcomp(s)
            fila = {"gen": gen, "estrato": etiqueta, "secuencias": len(accs)}
            for nom, b in guias.items():
                fila[nom] = f"{sum(1 for a in accs if tiene(b, a))}/{len(accs)}"
            cu = sum(1 for a in accs if any(tiene(b, a) for b in guias.values()))
            fila["al_menos_uno"] = f"{cu}/{len(accs)}"
            fila["al_menos_uno_pct"] = f"{100 * cu / len(accs):.1f}"
            filas.append(fila)

    if not filas:
        die("no se pudo evaluar ningún gen")

    campos: List[str] = []
    for f in filas:
        for k in f:
            if k not in campos:
                campos.append(k)
    with open(out / "por_toxinotipo.tsv", "w", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                           fieldnames=campos, restval="")
        w.writeheader()
        w.writerows(filas)

    log("\nCobertura por estrato de identidad del gen")
    for f in filas:
        log(f"  {f['gen']:<6} {f['estrato']:<22} n={f['secuencias']:<4} "
            f"al menos uno: {f['al_menos_uno']} ({f['al_menos_uno_pct']} %)")
    flojos = [f for f in filas if float(f["al_menos_uno_pct"]) < 95]
    if flojos:
        log("\n  AVISO: estratos por debajo del 95 %")
        for f in flojos:
            log(f"    {f['gen']} / {f['estrato']}: {f['al_menos_uno_pct']} %")
    log(f"\n  escrito {out / 'por_toxinotipo.tsv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
