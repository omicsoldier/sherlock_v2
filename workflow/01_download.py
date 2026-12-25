#!/usr/bin/env python3
"""Módulo 01 — Descarga y curado de genomas.

Descarga los ensamblados de NCBI que cumplen los criterios declarados en la
configuración, más las referencias ancla y las cepas chilenas, que se incluyen
sin filtro. Verifica que cada ensamblado tenga secuencia y anotación, deduplica
y deja constancia de la procedencia de cada uno en un manifiesto.

Ninguna ruta apunta a una máquina concreta: todo sale de config.yaml, para
que el pipeline corra igual en cualquier equipo.

Uso:
    python workflow/01_download.py [--config RUTA] [--cache DIR] [--dry-run]
"""
from __future__ import annotations

import argparse
import csv
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List, Set

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import Assembly, die, find_assemblies, load_config, log, stage_dir

# La descarga se organiza en tres conjuntos: 'filtered' aplica los criterios de
# nivel y RefSeq; 'chilean' y 'anchors' se descargan completos, porque son las
# cepas que el proyecto necesita tenga el ensamblado la calidad que tenga (D54).


def run(cmd: List[str], retries: int = 1, timeout: int = 3600) -> subprocess.CompletedProcess:
    """Ejecuta un comando, reintentando ante fallos transitorios."""
    last = None
    for attempt in range(1, retries + 1):
        last = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        if last.returncode == 0:
            return last
        log(f"  intento {attempt}/{retries} falló: {last.stderr.strip()[:200]}")
        if attempt < retries:
            time.sleep(2 ** attempt)
    return last  # type: ignore[return-value]


def fetch_metadata(taxon: str, out: Path, retries: int) -> List[dict]:
    """Obtiene el catálogo de ensamblados del taxón como JSON Lines."""
    if out.is_file() and out.stat().st_size > 0:
        log(f"  metadatos en caché: {out}")
    else:
        cmd = [
            "datasets", "summary", "genome", "taxon", taxon,
            "--assembly-source", "all", "--as-json-lines",
        ]
        res = run(cmd, retries=retries)
        if res.returncode != 0:
            die(f"No se pudo consultar NCBI: {res.stderr.strip()[:300]}")
        out.write_text(res.stdout)

    records = []
    for line in out.read_text().splitlines():
        line = line.strip()
        if line:
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return records


def select(records: List[dict], levels: Set[str], require_refseq: bool) -> List[str]:
    """Aplica los criterios de inclusión y devuelve las accesiones elegidas."""
    chosen = []
    for rec in records:
        acc = rec.get("accession", "")
        info = rec.get("assembly_info", {})
        level = info.get("assembly_level", "")
        if level not in levels:
            continue
        if require_refseq and not acc.startswith("GCF_"):
            continue
        chosen.append(acc)
    return sorted(set(chosen))


def download(accessions: List[str], dest: Path, retries: int) -> None:
    """Descarga un conjunto de accesiones con secuencia y anotación."""
    dest.mkdir(parents=True, exist_ok=True)
    zip_path = dest / "download.zip"
    cmd = [
        "datasets", "download", "genome", "accession", *accessions,
        "--include", "genome,gff3", "--filename", str(zip_path),
    ]
    res = run(cmd, retries=retries, timeout=7200)
    if res.returncode != 0:
        die(f"Falló la descarga en {dest.name}: {res.stderr.strip()[:300]}")
    shutil.unpack_archive(str(zip_path), str(dest))
    zip_path.unlink(missing_ok=True)


def adopt_cache(cache: Path, dest: Path, wanted: List[str]) -> int:
    """Reutiliza ensamblados ya descargados, sin copiarlos.

    Enlaza solo las accesiones que corresponden a este conjunto: un caché
    compartido entre conjuntos no debe mezclarlos. Los enlaces se verifican
    igual que una descarga nueva, de modo que un caché incompleto no pasa
    inadvertido.
    """
    found = find_assemblies(cache)
    if not found:
        return 0
    data_dir = dest / "ncbi_dataset" / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    n = 0
    for acc in wanted:
        asm = found.get(acc)
        if asm is None:
            continue
        link = data_dir / acc
        if link.exists() or link.is_symlink():
            continue
        link.symlink_to(asm.fna.parent.resolve(), target_is_directory=True)
        n += 1
    return n


def verify(dest: Path, expected: List[str]) -> Dict[str, Assembly]:
    """Comprueba que cada accesión esperada tenga secuencia y anotación."""
    found = find_assemblies(dest)
    missing = [a for a in expected if a not in found]
    if missing:
        log(f"  ausentes o incompletos: {len(missing)} ({', '.join(missing[:5])}...)")
    return found


def calidad(accs: List[str]) -> Dict[str, dict]:
    """Métricas de calidad que NCBI Datasets ya publica por ensamblado.

    La API devuelve `checkm_info` (completeness y contamination, CheckM v1.2.4
    con el conjunto de marcadores de la especie) y
    `average_nucleotide_identity.taxonomy_check_status`, que dice si la
    identificación taxonómica del ensamblado concuerda con su ANI frente a los
    genomas tipo. No hace falta instalar CheckM para tenerlas.

    Se consultan como auditoría, no como filtro: ver D35 para por qué el
    conjunto no se recorta con ellas.
    """
    out: Dict[str, dict] = {}
    for i in range(0, len(accs), 100):
        lote = accs[i:i + 100]
        try:
            pr = subprocess.run(
                ["curl", "-sS", "-X", "POST",
                 "https://api.ncbi.nlm.nih.gov/datasets/v2alpha/genome/"
                 "dataset_report",
                 "-H", "Content-Type: application/json",
                 "-d", json.dumps({"accessions": lote, "page_size": 100})],
                capture_output=True, text=True, timeout=600)
            d = json.loads(pr.stdout)
        except Exception:
            continue
        for r in d.get("reports", []):
            cm = r.get("checkm_info") or {}
            ani = r.get("average_nucleotide_identity") or {}
            out[r.get("accession")] = {
                "completeness": cm.get("completeness"),
                "contamination": cm.get("contamination"),
                "ani_check": ani.get("taxonomy_check_status"),
            }
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=None)
    ap.add_argument("--cache", type=Path, default=None,
                    help="Directorio con descargas previas que se reutilizarán.")
    ap.add_argument("--dry-run", action="store_true",
                    help="Solo selecciona y reporta; no descarga.")
    args = ap.parse_args()

    cfg = load_config(args.config)
    dl = cfg["download"]
    out = stage_dir(cfg, "01_download")
    retries = int(dl.get("retries", 3))

    log("Consultando el catálogo de NCBI...")
    records = fetch_metadata(cfg["organism"]["taxon_id"], out / "summary.jsonl", retries)
    log(f"  ensamblados en NCBI: {len(records)}")

    filtered = select(records, set(dl["assembly_levels"]), bool(dl.get("require_refseq", True)))
    chilean = sorted(set(dl.get("chilean_strains", {}).values()))
    anchors = sorted(set(dl.get("anchors", {}).values()))
    # Las ancla y las chilenas se descargan aparte: no deben duplicarse.
    filtered = [a for a in filtered if a not in set(chilean) | set(anchors)]

    log(f"  pasan el filtro: {len(filtered)} | chilenas: {len(chilean)} | ancla: {len(anchors)}")
    if args.dry_run:
        return 0

    cache = Path(args.cache) if args.cache else (
        Path(dl["cache_dir"]) if dl.get("cache_dir") else None)

    groups = {"filtered": filtered, "chilean": chilean, "anchors": anchors}
    manifest: List[dict] = []
    for subset, accs in groups.items():
        if not accs:
            continue
        dest = out / subset
        log(f"{subset}: {len(accs)} ensamblados")
        if cache and cache.is_dir():
            n = adopt_cache(cache, dest, accs)
            if n:
                log(f"  reutilizados del caché: {n}")
        have = find_assemblies(dest)
        pending = [a for a in accs if a not in have]
        if pending:
            log(f"  descargando {len(pending)}...")
            download(pending, dest, retries)
        found = verify(dest, accs)
        for acc in accs:
            asm = found.get(acc)
            manifest.append({
                "accession": acc,
                "subset": subset,
                "status": "ok" if asm else "missing",
                "fna": str(asm.fna.resolve()) if asm else "",
                "gff": str(asm.gff.resolve()) if asm else "",
            })

    # Deduplica: una accesión pertenece a un solo conjunto, con prioridad
    # anchors > chilean > filtered, para que las referencias no se dupliquen.
    priority = {"anchors": 0, "chilean": 1, "filtered": 2}
    best: Dict[str, dict] = {}
    for row in manifest:
        cur = best.get(row["accession"])
        if cur is None or priority[row["subset"]] < priority[cur["subset"]]:
            best[row["accession"]] = row
    rows = sorted(best.values(), key=lambda r: r["accession"])

    man_path = out / "manifest.tsv"
    with open(man_path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["accession", "subset", "status", "fna", "gff"],
                           delimiter="\t")
        w.writeheader()
        w.writerows(rows)

    # --- auditoría de calidad ---
    q = calidad([r["accession"] for r in rows])
    if q:
        q_path = out / "calidad.tsv"
        with open(q_path, "w", newline="") as fh:
            w = csv.writer(fh, delimiter="\t")
            w.writerow(["accession", "completeness", "contamination",
                        "ani_taxonomy_check"])
            for r in rows:
                v = q.get(r["accession"], {})
                w.writerow([r["accession"], v.get("completeness", ""),
                            v.get("contamination", ""),
                            v.get("ani_check", "")])
        bajos = [a for a, v in q.items()
                 if (v["completeness"] is not None and v["completeness"] < 95)
                 or (v["contamination"] is not None and v["contamination"] > 5)
                 or (v["ani_check"] not in ("OK", None))]
        fallidos = [a for a, v in q.items() if v["ani_check"] == "Failed"]
        log(f"\nCalidad (CheckM y ANI, de NCBI Datasets): {q_path}")
        log(f"  por debajo del umbral habitual "
            f"(completeness < 95, contamination > 5 o ANI distinto de OK): "
            f"{len(bajos)}/{len(q)}")
        if fallidos:
            log(f"  con la comprobación taxonómica por ANI en Failed: "
                f"{len(fallidos)} ({', '.join(fallidos[:4])}"
                f"{', ...' if len(fallidos) > 4 else ''})")
        log("  No se recorta el conjunto con estos valores: ver D35.")

    ok = sum(1 for r in rows if r["status"] == "ok")
    log(f"\nManifiesto: {man_path}")
    log(f"  completos: {ok}/{len(rows)}")
    if ok < len(rows):
        log("  Hay ensamblados incompletos; revísalos antes de continuar.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
