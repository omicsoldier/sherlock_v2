#!/usr/bin/env python3
"""Manifiesto de reproducibilidad: con qué, sobre qué y cuándo.

Un panel de oligos no se puede reproducir sin tres cosas: las **versiones** de
las herramientas que lo produjeron, la lista de **accesiones** sobre las que se
calculó, y la **fecha** en que se descargaron, porque las bases públicas cambian
y el mismo comando mañana no devuelve el mismo conjunto. Este módulo las reúne
en un fichero, que es lo que un revisor pide para dar por reproducible un diseño
in silico (D43).

No sustituye a un contenedor ni a un depósito con DOI; los prepara. Lo que
escribe es exactamente lo que hay que citar o archivar.

Uso:
    python3 workflow/20_provenance.py
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).parent))
import common
from common import log

# Cada herramienta con el argumento que le saca la versión, y el patrón que la
# extrae de su salida. Se llama a la que está instalada; de la que no, se dice
# que no está, en vez de callarlo.
HERRAMIENTAS = [
    ("mafft", ["--version"], r"v([\d.]+)"),
    ("blastn", ["-version"], r"blastn:\s*([\d.+]+)"),
    ("makeblastdb", ["-version"], r"makeblastdb:\s*([\d.+]+)"),
    ("RNAfold", ["--version"], r"RNAfold\s+([\d.]+)"),
    ("RNAplfold", ["--version"], r"RNAplfold\s+([\d.]+)"),
    ("seqkit", ["version"], r"v([\d.]+)"),
    ("datasets", ["--version"], r"([\d.]+)"),
    ("barrnap", ["--version"], r"([\d.]+)"),
    ("primer3_core", ["--about"], r"release\s+([\d.]+)"),
]

MODULOS_PY = ["Bio", "yaml", "primer3"]


def version_de(exe: str, args: List[str], patron: str) -> str:
    try:
        r = subprocess.run([exe] + args, capture_output=True, text=True,
                           timeout=30)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return "no instalado"
    txt = (r.stdout or "") + (r.stderr or "")
    m = re.search(patron, txt)
    return m.group(1) if m else (txt.strip().splitlines() or ["?"])[0][:40]


def sha256(f: Path) -> str:
    h = hashlib.sha256()
    with open(f, "rb") as fh:
        for trozo in iter(lambda: fh.read(1 << 20), b""):
            h.update(trozo)
    return h.hexdigest()


def main() -> int:
    argparse.ArgumentParser(description=__doc__).parse_args()
    cfg = common.load_config()
    data = Path(cfg["paths"]["data"])
    out = data / "20_provenance"
    out.mkdir(parents=True, exist_ok=True)
    raiz = Path(__file__).resolve().parent.parent

    log("Manifiesto de reproducibilidad\n")

    man: Dict[str, object] = {
        "generado": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "plataforma": {
            "sistema": f"{platform.system()} {platform.release()}",
            "python": platform.python_version(),
        },
    }

    # Versión del propio código.
    try:
        g = subprocess.run(["git", "-C", str(raiz), "rev-parse", "HEAD"],
                           capture_output=True, text=True, timeout=20)
        sucio = subprocess.run(["git", "-C", str(raiz), "status", "--porcelain"],
                               capture_output=True, text=True, timeout=20)
        man["codigo"] = {
            "commit": g.stdout.strip() or "?",
            "limpio": not sucio.stdout.strip(),
        }
    except Exception:
        man["codigo"] = {"commit": "?", "limpio": None}
    log(f"código: {str(man['codigo'].get('commit', '?'))[:12]}"
        f"{'' if man['codigo'].get('limpio') else '  (con cambios sin confirmar)'}")

    # Herramientas externas.
    log("\nherramientas:")
    herr: Dict[str, str] = {}
    for exe, args, patron in HERRAMIENTAS:
        v = version_de(exe, args, patron)
        herr[exe] = v
        log(f"  {exe:<16}{v}")
    for mod in MODULOS_PY:
        try:
            m = __import__(mod)
            herr[mod] = getattr(m, "__version__", "?")
        except ImportError:
            herr[mod] = "no instalado"
        log(f"  {mod:<16}{herr[mod]}")
    # ADAPT vive en un entorno aparte, con su propio intérprete, porque sus
    # dependencias no conviven con las del resto (D06).
    # Se busca donde el módulo 06 busca su design.py, no en una sola ruta: con
    # `/opt/mm/envs/adapt` fijo, el manifiesto decía "no instalado" en cualquier
    # máquina cuyo conda no viva ahí — es decir, en casi todas. ADAPT es la
    # herramienta que elige las guías, así que un manifiesto que dice servir para
    # archivar el diseño sin su versión no sirve para eso (D119).
    adapt_py = None
    for cand in (Path("/opt/mm/envs/adapt/bin/python"),
                 Path.home() / "miniconda3/envs/adapt/bin/python",
                 Path.home() / "anaconda3/envs/adapt/bin/python",
                 Path.home() / "micromamba/envs/adapt/bin/python"):
        if cand.exists():
            adapt_py = cand
            break
    if adapt_py is None:
        d = shutil.which("design.py")
        if d:
            c = Path(d).with_name("python")
            adapt_py = c if c.exists() else None

    herr["adapt"] = ""
    if adapt_py is not None:
        try:
            r = subprocess.run(
                [str(adapt_py), "-c",
                 "import adapt;print(getattr(adapt,'__version__','?'))"],
                capture_output=True, text=True, timeout=60)
            herr["adapt"] = r.stdout.strip() or "?"
        except Exception:
            herr["adapt"] = "?"
    if not herr["adapt"] or herr["adapt"] == "?":
        # Sin el entorno a mano, la versión está declarada en su fichero: vale
        # menos que preguntarle al paquete, pero más que no anotar nada.
        yml = Path(__file__).resolve().parent.parent / "env" / "adapt.yml"
        fijada = ""
        if yml.is_file():
            for ln in yml.read_text().splitlines():
                if "adapt-diagnostics==" in ln:
                    fijada = ln.split("==")[1].strip().strip('"\'')
                    break
        herr["adapt"] = (f"{fijada} (segun env/adapt.yml, no comprobado)"
                         if fijada else "no instalado")
    log(f"  {'adapt':<16}{herr['adapt']}  (entorno aparte)")

    man["herramientas"] = herr

    # Accesiones y cuándo se descargaron.
    log("\ngenomas:")
    acc: List[dict] = []
    manifest = data / "01_download" / "manifest.tsv"
    if manifest.exists():
        for r in csv.DictReader(open(manifest), delimiter="\t"):
            acc.append({k: r[k] for k in r
                        if k in ("accession", "organism", "assembly_level",
                                 "fecha", "grupo")})
        mtime = datetime.fromtimestamp(manifest.stat().st_mtime, timezone.utc)
        man["genomas"] = {
            "n": len(acc),
            "descargados_hasta": mtime.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "fuente": "NCBI Datasets, RefSeq y GenBank",
            "taxid": cfg["organism"].get("taxid", "?"),
        }
        log(f"  {len(acc)} accesiones, descargadas hasta "
            f"{mtime.strftime('%Y-%m-%d')}")
        with open(out / "accesiones.tsv", "w", newline="") as fh:
            if acc:
                w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                                   fieldnames=list(acc[0].keys()))
                w.writeheader()
                w.writerows(acc)
    else:
        log("  no hay manifiesto de descarga")

    # Huella de los ficheros que definen el resultado. Si uno cambia, el panel
    # ya no es el mismo, y conviene que eso sea comprobable sin reejecutar.
    log("\nhuellas de los ficheros que definen el resultado:")
    huellas: Dict[str, str] = {}
    for rel in ["config/config.yaml", "data/09_report/sintesis.tsv",
                "data/09_report/report.md",
                "data/10_discriminant/discriminant.tsv"]:
        f = raiz / rel
        if f.exists():
            huellas[rel] = sha256(f)
            log(f"  {rel:<42}{huellas[rel][:16]}…")
    man["huellas_sha256"] = huellas

    (out / "manifiesto.json").write_text(
        json.dumps(man, indent=2, ensure_ascii=False) + "\n")
    log(f"\nescrito en {out / 'manifiesto.json'}")
    log("\nPara archivar el diseño: este fichero, la lista de accesiones y el "
        "commit que nombra.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
