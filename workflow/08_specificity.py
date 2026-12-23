#!/usr/bin/env python3
"""Módulo 08: especificidad frente a lo que acompaña al patógeno en la muestra.

Un falso positivo en SHERLOCK no lo produce una coincidencia cualquiera. Hacen
falta dos cosas a la vez (D17):

  1. que la pareja de partidores amplifique algo en la especie no blanco, y
  2. que el spacer reconozca ese amplicón.

Si no hay amplicón no hay molde para la T7, y sin molde no hay RNA que el
crRNA pueda reconocer, por muy parecido que sea. Por eso aquí se evalúan las
dos capas por separado y solo se declara riesgo cuando coinciden.

Las especies que más importan no son las más abundantes del intestino, sino
las que llevan homólogos de las mismas toxinas: Paeniclostridium sordellii
(TcsL, TcsH), Clostridium perfringens (toxina iota) y Clostridium novyi (TcnA).

Uso:
  python3 workflow/08_specificity.py [--cache DIR] [--threads N]
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path
from typing import Dict, List, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import die, load_config, log, read_fasta, repo_root, revcomp, stage_dir

API = "https://api.ncbi.nlm.nih.gov/datasets/v2alpha"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"


def fetch(url: str, timeout: int = 300) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "sherlock-pipeline"})
    with urllib.request.urlopen(req, timeout=timeout) as fh:
        return fh.read()


def taxon_of(species: str) -> str | None:
    """Resuelve el nombre de especie a su taxón en NCBI."""
    q = species.replace(" ", "+")
    try:
        d = json.loads(fetch(f"{EUTILS}/esearch.fcgi?db=taxonomy&term={q}&retmode=json"))
        ids = d["esearchresult"]["idlist"]
        return ids[0] if ids else None
    except Exception:
        return None


def best_assembly(taxon: str) -> str | None:
    """Elige un ensamblado de referencia: completo y de RefSeq si lo hay."""
    for extra in ("&filters.assembly_level=complete_genome", ""):
        try:
            d = json.loads(fetch(
                f"{API}/genome/taxon/{taxon}/dataset_report"
                f"?page_size=20&filters.assembly_source=refseq{extra}"))
        except Exception:
            continue
        accs = [r["accession"] for r in d.get("reports", [])
                if r["accession"].startswith("GCF")]
        if accs:
            return accs[0]
    return None


def download(acc: str, dest: Path) -> bool:
    """Descarga el FASTA de un ensamblado. Cada uno en su propio directorio."""
    dest.mkdir(parents=True, exist_ok=True)
    z = dest / "g.zip"
    if not z.exists():
        try:
            data = fetch(f"{API}/genome/accession/{acc}/download"
                         f"?include_annotation_type=GENOME_FASTA", timeout=600)
            z.write_bytes(data)
        except Exception as exc:
            log(f"    no se pudo descargar {acc}: {exc}")
            return False
    try:
        with zipfile.ZipFile(z) as zf:
            zf.extractall(dest / "x")
    except zipfile.BadZipFile:
        log(f"    el archivo de {acc} no es un zip válido")
        return False
    return any((dest / "x").rglob("*.fna"))


def build_db(species: List[str], genomes: Path, cache: Path | None,
             db_path: Path) -> Dict[str, str]:
    """Reúne los genomas de exclusión en una sola base de BLAST."""
    presentes: Dict[str, str] = {}
    combinado = db_path.with_suffix(".fasta")
    with open(combinado, "w") as out:
        for sp in species:
            slug = sp.replace(" ", "_")
            d = genomes / slug
            fnas = list(d.rglob("*.fna")) if d.exists() else []
            if not fnas and cache is not None:
                # El caché puede traer los zips ya descargados.
                z = cache / f"{slug}.zip"
                if z.exists():
                    d.mkdir(parents=True, exist_ok=True)
                    shutil.copy(z, d / "g.zip")
                    try:
                        with zipfile.ZipFile(d / "g.zip") as zf:
                            zf.extractall(d / "x")
                    except zipfile.BadZipFile:
                        pass
                    fnas = list(d.rglob("*.fna"))
            if not fnas:
                tax = taxon_of(sp)
                acc = best_assembly(tax) if tax else None
                if acc and download(acc, d):
                    fnas = list(d.rglob("*.fna"))
                    log(f"  {sp}: descargado {acc}")
                else:
                    log(f"  {sp}: NO disponible, queda fuera de la base")
                    continue
            else:
                log(f"  {sp}: ya estaba")
            # Prefijar cada contig con la especie, para saber de dónde viene el hit.
            n = 0
            for fna in fnas:
                for name, seq in read_fasta(fna).items():
                    n += len(seq)
                    out.write(f">{slug}|{name}\n{seq}\n")
            presentes[sp] = f"{n/1e6:.2f} Mb"
    if not presentes:
        die("la base de exclusión quedó vacía")
    subprocess.run(["makeblastdb", "-in", str(combinado), "-dbtype", "nucl",
                    "-out", str(db_path)], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    return presentes


def blast(queries: Dict[str, str], db: Path, out: Path, threads: int,
          evalue: float) -> List[dict]:
    """BLAST de secuencias cortas. Devuelve los hits con sus desajustes."""
    qf = out / "queries.fasta"
    with open(qf, "w") as fh:
        for name, seq in queries.items():
            fh.write(f">{name}\n{seq}\n")
    res = out / "blast.tsv"
    cmd = ["blastn", "-task", "blastn-short", "-query", str(qf), "-db", str(db),
           "-outfmt", "6 qseqid sseqid pident length mismatch gapopen "
                      "qstart qend sstart send evalue",
           "-evalue", str(evalue), "-num_threads", str(threads),
           "-max_target_seqs", "5000", "-dust", "no", "-soft_masking", "false",
           "-out", str(res)]
    subprocess.run(cmd, check=True)
    hits = []
    with open(res) as fh:
        for line in fh:
            f = line.rstrip("\n").split("\t")
            if len(f) < 11:
                continue
            qlen = len(queries[f[0]])
            alen, mm, gaps = int(f[3]), int(f[4]), int(f[5])
            # Desajustes sobre la consulta completa: lo que no se alinea
            # cuenta como desajuste, que es lo conservador.
            total = mm + gaps + (qlen - alen)
            hits.append({
                "query": f[0], "subject": f[1], "especie": f[1].split("|")[0],
                "contig": f[1].split("|", 1)[1] if "|" in f[1] else f[1],
                "desajustes": total, "alineado": alen,
                "s_ini": int(f[8]), "s_fin": int(f[9]),
            })
    return hits


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cache", type=Path, help="directorio con zips ya descargados")
    ap.add_argument("--rebuild", action="store_true",
                    help="rehace la base de exclusión aunque ya exista")
    ap.add_argument("--threads", type=int)
    args = ap.parse_args()

    cfg = load_config()
    sp_cfg = cfg["specificity"]
    threads = args.threads or cfg.get("threads", 4)
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "08_specificity")
    genomes = out / "genomes"
    genomes.mkdir(parents=True, exist_ok=True)

    oligos = data / "07_oligos" / "oligos.tsv"
    if not oligos.exists():
        die("falta data/07_oligos/oligos.tsv; ejecuta antes el módulo 07")
    designs = list(csv.DictReader(open(oligos), delimiter="\t"))
    log(f"Diseños a evaluar: {len(designs)}")

    log("\nBase de exclusión:")
    db = out / "exclusion"
    # Reutiliza la base ya construida en lugar de rehacerla: son 107 MB de
    # genomas que, si no están en disco, habría que volver a descargar entero
    # cada vez que se añade un gen al panel. Con --rebuild se fuerza.
    combinado = db.with_suffix(".fasta")
    if (not args.rebuild and combinado.exists()
            and db.with_suffix(".ndb").exists()):
        presentes = {}
        for linea in open(combinado):
            if linea.startswith(">"):
                sp = linea[1:].split("|")[0].replace("_", " ")
                presentes.setdefault(sp, sp)
        log(f"base de exclusión ya construida: {len(presentes)} especies, "
            f"{combinado.stat().st_size // (1024*1024)} MB (--rebuild la rehace)")
    else:
        presentes = build_db(sp_cfg["exclusion_species"], genomes, args.cache, db)
    log(f"  {len(presentes)} especies en la base")

    # --- consultas: cada spacer y cada partidor, por separado ---
    queries: Dict[str, str] = {}
    meta: Dict[str, Tuple[str, str]] = {}   # query -> (id del diseño, tipo)
    for d in designs:
        did = f"{d['gene']}_{d['rango']}_{d['guia_n']}"
        queries[f"{did}__spacer"] = d["spacer_dna"]
        meta[f"{did}__spacer"] = (did, "spacer")
        t7 = cfg["oligos"]["t7_promoter"]
        for i, p in enumerate(d["primer_fw_T7"].split(), 1):
            # Se consulta sin el promotor: el T7 no hibrida con el molde.
            seq = p[len(t7):] if p.startswith(t7) else p
            queries[f"{did}__fw{i}"] = seq
            meta[f"{did}__fw{i}"] = (did, "fw")
        for i, p in enumerate(d["primer_rv"].split(), 1):
            queries[f"{did}__rv{i}"] = p
            meta[f"{did}__rv{i}"] = (did, "rv")

    log(f"\nBLAST de {len(queries)} secuencias contra la base...")
    hits = blast(queries, db, out, threads, float(sp_cfg["blast_evalue"]))
    log(f"  {len(hits)} alineamientos en total")

    # --- capa 1: ¿puede amplificar? pares fw/rv cercanos en el mismo contig ---
    mm_p = int(sp_cfg["max_mismatches_primer"])
    mm_s = int(sp_cfg["max_mismatches_spacer"])
    max_amp = int(sp_cfg["max_spurious_amplicon"])

    por_diseño: Dict[str, dict] = {}
    for d in designs:
        did = f"{d['gene']}_{d['rango']}_{d['guia_n']}"
        por_diseño[did] = {"fw": [], "rv": [], "spacer": []}
    for h in hits:
        did, tipo = meta[h["query"]]
        por_diseño[did][tipo].append(h)

    filas = []
    for d in designs:
        did = f"{d['gene']}_{d['rango']}_{d['guia_n']}"
        g = por_diseño[did]
        fw = [h for h in g["fw"] if h["desajustes"] <= mm_p]
        rv = [h for h in g["rv"] if h["desajustes"] <= mm_p]
        sp_hits = [h for h in g["spacer"] if h["desajustes"] <= mm_s]

        # pares que podrían amplificar: mismo contig, orientación opuesta,
        # a distancia de amplicón
        amplicones = []
        porcontig: Dict[str, List[dict]] = {}
        for h in fw + rv:
            porcontig.setdefault(h["subject"], []).append(h)
        for sub, hs in porcontig.items():
            fws = [h for h in hs if meta[h["query"]][1] == "fw"]
            rvs = [h for h in hs if meta[h["query"]][1] == "rv"]
            for a in fws:
                for b in rvs:
                    sep = max(a["s_ini"], a["s_fin"], b["s_ini"], b["s_fin"]) - \
                          min(a["s_ini"], a["s_fin"], b["s_ini"], b["s_fin"])
                    if sep <= max_amp:
                        amplicones.append((sub, sep, a["desajustes"], b["desajustes"]))

        # riesgo real: amplicón espurio Y spacer que lo reconoce en esa especie
        especies_amp = {s.split("|")[0] for s, _, _, _ in amplicones}
        especies_sp = {h["especie"] for h in sp_hits}
        riesgo = sorted(especies_amp & especies_sp)

        filas.append({
            "gene": d["gene"], "rango": d["rango"], "guia_n": d["guia_n"],
            "spacer_hits": len(sp_hits),
            "spacer_min_desajustes": min((h["desajustes"] for h in g["spacer"]),
                                         default=""),
            "spacer_especies": ";".join(sorted(especies_sp)) or "-",
            "primer_hits": len(fw) + len(rv),
            "amplicones_espurios": len(amplicones),
            "amplicon_especies": ";".join(sorted(especies_amp)) or "-",
            "riesgo_especies": ";".join(riesgo) or "-",
            "veredicto": "RIESGO" if riesgo else "ok",
        })

    path = out / "specificity.tsv"
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)

    log(f"\nEspecificidad: {path}")
    log(f"\n{'gen':<7}{'rg':>3}{'spacer':>8}{'min mm':>8}{'amplic':>8}{'veredicto':>11}")
    for r in sorted(filas, key=lambda x: (x["gene"], int(x["rango"]))):
        log(f"{r['gene']:<7}{r['rango']:>3}{r['spacer_hits']:>8}"
            f"{str(r['spacer_min_desajustes']):>8}{r['amplicones_espurios']:>8}"
            f"{r['veredicto']:>11}")
    riesgos = [r for r in filas if r["veredicto"] == "RIESGO"]
    if riesgos:
        log(f"\n{len(riesgos)} diseños con riesgo de falso positivo:")
        for r in riesgos:
            log(f"  {r['gene']} rango {r['rango']}: {r['riesgo_especies']}")
    else:
        log("\nNingún diseño acumula amplicón espurio y reconocimiento del spacer "
            "en la misma especie.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
