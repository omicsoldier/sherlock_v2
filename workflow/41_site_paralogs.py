#!/usr/bin/env python3
"""¿Alguna sonda del panel aparece en más genomas que su propio gen?

Los módulos de especificidad miran hacia fuera: el 08 compara contra otras
especies y el 15 contra el 16S. El 19 mira hacia dentro, pero solo entre los diez
genes blanco, y ahí el mínimo son 7 desajustes. **Ninguno busca un parálogo de un
sitio en otro punto del cromosoma de C. difficile**, y por ese hueco se coló el
crRNA de cóctel de cdtB: su sitio está en el 81,5 % de las cepas cuando el locus
CDT está en el 29,6 %, porque tiene un homólogo fuera del locus (D132).

El criterio es el que destapó aquello. Una sonda que pertenece a un gen no puede
estar en más genomas que el gen: si aparece de más, está apareando en otro sitio.
La presencia del gen se mide con sus dos partidores, que son 32 nt cada uno y
flanquean el amplicón, de modo que no dependen del sitio que se está juzgando.

Lo que esto mide y lo que no. Coincidencia exacta sobre ensamblados de
AllTheBacteria, con los contigs separados para que ninguna sonda cruce un borde,
igual que el módulo 38. Una sonda puede faltar por fragmentación del ensamblado;
eso baja su recuento, nunca lo sube, así que no produce falsas alarmas aquí: lo
que se busca es un exceso, no un defecto.

    python3 workflow/41_site_paralogs.py [--muestra 700] [--semilla N]
"""
from __future__ import annotations

import argparse
import csv
import gzip
import random
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (busca, die, load_config, log, sondas_del_panel,  # noqa: E402
                    stage_dir)

S3_META = "https://allthebacteria-metadata.s3.eu-west-2.amazonaws.com"
S3_ASM = "https://allthebacteria-assemblies.s3.eu-west-2.amazonaws.com"
# Por encima de esto se avisa: una sonda en bastantes más genomas que su gen.
EXCESO_PP = 10.0


def catalogo(cache: Path, especie: str) -> List[str]:
    """Las accesiones de la especie que pasan el filtro de calidad de ATB."""
    cache.mkdir(parents=True, exist_ok=True)
    f = cache / "species_calls.tsv.gz"
    if not f.is_file():
        log("descargando la lista de especies de AllTheBacteria")
        r = subprocess.run(
            ["curl", "-sS", "--max-time", "600", "-o", str(f),
             f"{S3_META}/Aggregated/Latest_2025-05/species_calls.tsv.gz"],
            capture_output=True)
        if r.returncode != 0 or not f.is_file():
            die("no se pudo descargar la lista de especies de AllTheBacteria")
    accs = []
    with gzip.open(f, "rt") as fh:
        for fila in csv.DictReader(fh, delimiter="\t"):
            if especie in (fila.get("sylph_species") or "") \
                    and fila.get("HQ") == "T":
                accs.append(fila["sample_accession"])
    return accs


def bajar(acc: str, dest: Path) -> Path | None:
    f = dest / f"{acc}.fa.gz"
    r = subprocess.run(["curl", "-sS", "--max-time", "90", "-o", str(f),
                        f"{S3_ASM}/{acc}.fa.gz"], capture_output=True)
    if r.returncode != 0 or not f.is_file() or f.stat().st_size < 1000:
        return None
    return f


def leer(f: Path) -> str:
    """El ensamblado como una cadena, con los contigs separados por \\x00."""
    try:
        with gzip.open(f, "rt") as fh:
            return "".join("\x00" if ln.startswith(">") else ln.strip().upper()
                           for ln in fh)
    except (OSError, EOFError):
        return ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--muestra", type=int, default=700,
                    help="cuántos ensamblados mirar (por defecto 700)")
    ap.add_argument("--semilla", type=int, default=20261229,
                    help="semilla del muestreo, para poder repetirlo")
    ap.add_argument("--lote", type=int, default=64)
    args = ap.parse_args()

    cfg = load_config()
    data = stage_dir(cfg, "")
    out = stage_dir(cfg, "41_site_paralogs")
    especie = cfg.get("especie", {}).get("nombre", "Clostridioides difficile")

    log("Sondas del panel contra el genoma completo de la propia especie\n")

    panel = sondas_del_panel(data)
    if not panel:
        die("no hay panel: hace falta el módulo 09")

    # Cada sonda que se va a juzgar, y de qué gen es.
    sondas: Dict[str, Dict[str, str]] = {}
    for gen, s in sorted(panel.items()):
        if s.get("sitio"):
            sondas[f"{gen} sitio"] = {"gen": gen, "seq": s["sitio"],
                                      "clase": "sitio del crRNA"}
        for i, c in enumerate(s.get("sitios_coctel") or [], 1):
            sondas[f"{gen} cóctel {i}"] = {"gen": gen, "seq": c,
                                           "clase": "sitio del cóctel"}
    log(f"sondas a juzgar: {len(sondas)}")

    accs = catalogo(out / "_cache", especie)
    log(f"ensamblados de la especie en el catálogo: {len(accs)}")
    random.seed(args.semilla)
    muestra = random.sample(accs, min(args.muestra, len(accs)))
    log(f"muestra: {len(muestra)} (semilla {args.semilla})\n")

    tmp = out / "_tmp"
    vistos = {k: 0 for k in sondas}
    gen_presente = {g: 0 for g in panel}
    n = 0
    for i in range(0, len(muestra), args.lote):
        lote = muestra[i:i + args.lote]
        if tmp.exists():
            shutil.rmtree(tmp)
        tmp.mkdir(parents=True)
        with ThreadPoolExecutor(max_workers=min(12, len(lote))) as ex:
            ficheros = list(ex.map(lambda a: bajar(a, tmp), lote))
        for f in ficheros:
            if f is None:
                continue
            texto = leer(f)
            if not texto:
                continue
            n += 1
            # El gen está si están sus dos partidores, que no dependen del
            # sitio que se juzga.
            for g, s in panel.items():
                fw, rv = s.get("partidor", ""), s.get("partidor_rv", "")
                if fw and rv and busca(texto, fw) and busca(texto, rv):
                    gen_presente[g] += 1
            for k, s in sondas.items():
                if busca(texto, s["seq"]):
                    vistos[k] += 1
        log(f"  {min(i + args.lote, len(muestra))}/{len(muestra)} pedidos, "
            f"{n} leídos")

    if tmp.exists():
        shutil.rmtree(tmp)
    if n == 0:
        die("no se pudo leer ningún ensamblado")

    log(f"\nEnsamblados medidos: {n}\n")
    log("  sonda                 clase               en genomas   su gen   exceso")
    filas = []
    avisos = []
    for k, s in sondas.items():
        g = s["gen"]
        v, gp = vistos[k], gen_presente[g]
        pv, pg = 100.0 * v / n, 100.0 * gp / n
        exceso = pv - pg
        filas.append({
            # La secuencia va en el fichero porque es lo único con lo que otro
            # módulo puede emparejar sin depender de cómo se llamen los oligos.
            # El módulo 28 intentó casar por (gen, es_cóctel) y no encontró nada
            # en la máquina del proyecto, donde el cóctel de cdtB no lleva
            # gen=cdtB (D145).
            "secuencia": s["seq"],
            "sonda": k, "gen": g, "clase": s["clase"],
            "en_genomas": v, "gen_en_genomas": gp, "medidos": n,
            "sonda_pct": round(pv, 2), "gen_pct": round(pg, 2),
            "exceso_pp": round(exceso, 2),
            "parece_paralogo": "si" if exceso > EXCESO_PP else "no",
        })
        marca = "  <-" if exceso > EXCESO_PP else ""
        log(f"  {k:<21} {s['clase']:<18} {pv:7.2f} % {pg:7.2f} % "
            f"{exceso:+7.2f} pp{marca}")
        if exceso > EXCESO_PP:
            avisos.append((k, g, pv, pg, v - gp))

    if avisos:
        log(f"\n  AVISO: {len(avisos)} sonda(s) aparecen en bastantes más "
            "genomas que su gen")
        for k, g, pv, pg, dif in avisos:
            log(f"    {k}: {pv:.1f} % frente al {pg:.1f} % de {g}, "
                f"{dif} genomas de más")
        log("    Una sonda no puede estar en más genomas que el gen del que es:")
        log("    si aparece de más, tiene un homólogo en otro punto del")
        log("    cromosoma y dará señal donde el gen no está. No sintetizar.")
    else:
        log("\n  Ninguna sonda aparece en más genomas que su gen: todas siguen")
        log("  a su locus y no hay parálogo que las active fuera de él.")

    dest = out / "paralogos_de_sitio.tsv"
    with dest.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]), delimiter="\t")
        w.writeheader()
        w.writerows(filas)
    log(f"\n  escrito {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
