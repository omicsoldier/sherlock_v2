#!/usr/bin/env python3
"""El panel contra AllTheBacteria, que es un orden de magnitud más que RefSeq.

El módulo 17 mide la cobertura del panel contra los 3.547 genomas de RefSeq de
la especie. AllTheBacteria (Hunt et al. 2026, doi:10.1101/2024.03.08.584059)
ensambla de forma uniforme las lecturas públicas: 2.763.297 muestras, de las
cuales 32.262 son Clostridioides difficile y 23.690 pasan su filtro de calidad.
Son 6,7 veces el conjunto de RefSeq, y muchas son aislados clínicos que nunca
llegaron a depositarse como ensamblado.

Lo que esto mide y lo que no. Mide presencia por coincidencia exacta, igual que
el módulo 17, así que hereda su mismo límite: un sitio que cae en el borde de un
contig cuenta como ausente aunque esté en la cepa. Con ensamblados de lecturas
cortas, de un centenar de contigs, eso pasa más que con genomas cerrados, y por
eso el módulo informa de los contigs de cada ensamblado: una caída de cobertura
que se concentre en los ensamblados más fragmentados es un artefacto, no una
pérdida real (D72).

Los genomas no se guardan: se descargan por lotes, se buscan y se borran, que es
como el módulo 17 trata RefSeq. Conservar los 23.690 serían unos 31 GB.

    python3 workflow/38_atb_scale.py [--lote 64] [--limite N] [--incluir-no-hq]
"""
from __future__ import annotations

import argparse
import csv
import gzip
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import List

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (busca, die, load_config, log,  # noqa: E402
                    sondas_del_panel, stage_dir)

S3_META = "https://allthebacteria-metadata.s3.eu-west-2.amazonaws.com"
S3_ASM = "https://allthebacteria-assemblies.s3.eu-west-2.amazonaws.com"
LISTA = "Aggregated/Latest_2025-05/species_calls.tsv.gz"


def catalogo(cache: Path, especie: str) -> List[dict]:
    """Las muestras de la especie, de la lista de llamadas de AllTheBacteria."""
    f = cache / "species_calls.tsv.gz"
    if not f.is_file():
        f.parent.mkdir(parents=True, exist_ok=True)
        log(f"descargando la lista de especies de AllTheBacteria ({LISTA})")
        r = subprocess.run(["curl", "-sSL", "--retry", "3", "--max-time", "900",
                            "-o", str(f), f"{S3_META}/{LISTA}"],
                           capture_output=True, text=True)
        if r.returncode != 0 or not f.is_file() or f.stat().st_size < 1_000_000:
            f.unlink(missing_ok=True)
            die(f"no se pudo descargar la lista de especies: {r.stderr.strip()[:200]}")

    filas = []
    with gzip.open(f, "rt") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            if especie.lower() in (row.get("sylph_species") or "").lower():
                filas.append(row)
    if not filas:
        die(f"ninguna muestra de '{especie}' en {f}. ¿Cambió el nombre de especie "
            "que usa sylph? Mirar la columna sylph_species del fichero.")
    return filas


def bajar(acc: str, dest: Path) -> Path | None:
    f = dest / f"{acc}.fa.gz"
    r = subprocess.run(["curl", "-sL", "--retry", "2", "--max-time", "180",
                        "-o", str(f), f"{S3_ASM}/{acc}.fa.gz"],
                       capture_output=True, text=True)
    if r.returncode != 0 or not f.is_file() or f.stat().st_size < 10_000:
        f.unlink(missing_ok=True)
        return None
    return f


def leer(f: Path) -> tuple:
    """Devuelve el genoma como una cadena y cuántos contigs trae."""
    try:
        with gzip.open(f, "rt") as fh:
            piezas, n = [], 0
            for ln in fh:
                if ln.startswith(">"):
                    n += 1
                    piezas.append("\x00")
                else:
                    piezas.append(ln.strip().upper())
        return "".join(piezas), n
    except (OSError, EOFError):
        return "", 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config")
    ap.add_argument("--lote", type=int, default=64)
    ap.add_argument("--limite", type=int)
    ap.add_argument("--incluir-no-hq", action="store_true",
                    help="también las muestras que no pasan su filtro de calidad")
    args = ap.parse_args()

    cfg = load_config(Path(args.config) if args.config else None)
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "38_atb_scale")
    hilos = int(cfg.get("threads", 8))
    especie = cfg["organism"]["name"]

    log("Validación del panel contra AllTheBacteria\n")
    filas = catalogo(out / "_cache", especie)
    hq = [r for r in filas if (r.get("HQ") or "").strip().upper() == "T"]
    log(f"muestras de la especie:      {len(filas)}")
    log(f"pasan su filtro de calidad:  {len(hq)}")

    usar = filas if args.incluir_no_hq else hq
    if not usar:
        die("no queda ninguna muestra tras el filtro")
    accs = [r["sample_accession"] for r in usar]
    if args.limite:
        accs = accs[:args.limite]
        log(f"limitado a {len(accs)} por --limite")

    sondas = sondas_del_panel(data)
    log(f"sondas del panel:            {len(sondas)}\n")

    vistos = {k: 0 for k in sondas}
    contigs_por_sonda = {k: [] for k in sondas}
    con_huella = {k: 0 for k in sondas}
    n, fallos, contigs = 0, 0, []
    tmp = out / "_descarga"

    for i in range(0, len(accs), args.lote):
        lote = accs[i:i + args.lote]
        if tmp.exists():
            shutil.rmtree(tmp)
        tmp.mkdir(parents=True)

        with ThreadPoolExecutor(max_workers=min(hilos, len(lote))) as ex:
            bajados = list(ex.map(lambda a: bajar(a, tmp), lote))

        for f in bajados:
            if f is None:
                fallos += 1
                continue
            texto, nc = leer(f)
            if not texto:
                fallos += 1
                continue
            n += 1
            contigs.append(nc)
            for nombre, s in sondas.items():
                partes = [s[k] for k in ("sitio", "partidor", "partidor_rv") if s.get(k)]
                hay = [busca(texto, p) for p in partes] if partes else []
                ok = all(hay) if hay else False
                if not ok and s.get("sitios_coctel"):
                    ok = any(busca(texto, p) for p in s["sitios_coctel"])
                if ok:
                    vistos[nombre] += 1
                else:
                    contigs_por_sonda[nombre].append(nc)
                # Si no está ninguna de las tres huellas, lo más probable es que
                # la cepa no lleve el gen; si está alguna y faltan otras, el gen
                # está y lo que falla es la detección. Sin esa distinción, el
                # 83,80 % de tcdA mezclaba cepas no toxigénicas con fallos del
                # panel, y el 17, que sí divide por los genomas que llevan el
                # gen, daba 99,93 % para lo mismo (D130).
                # `ok` puede venir de la rama del cóctel, que no toca `hay`, así
                # que contar solo any(hay) daba más detectados que portadores y
                # una cobertura del 104,55 %.
                if ok or any(hay):
                    con_huella[nombre] += 1

        hechos = i + len(lote)
        log(f"  {hechos}/{len(accs)} pedidos, {n} leídos, {fallos} sin descargar")

    if tmp.exists():
        shutil.rmtree(tmp)
    if n == 0:
        die("no se pudo leer ningún ensamblado")

    medio = sum(contigs) / len(contigs)
    log(f"\nGenomas medidos: {n}   (contigs por ensamblado: media {medio:.0f}, "
        f"máximo {max(contigs)})")
    log("")

    filas_out = []
    log("  canal          del total   entre los que lo llevan   portadores")
    for nombre in sorted(sondas):
        v = vistos[nombre]
        cg = con_huella[nombre]
        perdidos = contigs_por_sonda[nombre]
        # Si lo que falta se concentra en los ensamblados más troceados, es el
        # artefacto del borde de contig y no una pérdida del panel.
        medio_perdidos = (sum(perdidos) / len(perdidos)) if perdidos else 0.0
        pct_tot = 100.0 * v / n
        pct_gen = (100.0 * v / cg) if cg else 0.0
        filas_out.append({
            "sonda": nombre,
            "presente": v,
            "medidos": n,
            "cobertura_pct": round(100.0 * v / n, 2),
            "con_alguna_huella": cg,
            "cobertura_entre_los_que_lo_llevan_pct": (
                round(100.0 * v / cg, 2) if cg else ""),
            "contigs_medios_de_los_ausentes": round(medio_perdidos, 1),
            "contigs_medios_del_conjunto": round(medio, 1),
        })
        marca = ""
        if perdidos and medio_perdidos > medio * 1.5:
            marca = "  <- lo ausente está en ensamblados más troceados que la media"
        log(f"  {nombre:<14} {pct_tot:6.2f} %      {pct_gen:6.2f} %         "
            f"{cg:>5}/{n}{marca}")

    dest = out / "cobertura_atb.tsv"
    with dest.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas_out[0]), delimiter="\t")
        w.writeheader()
        w.writerows(filas_out)
    log(f"\n  {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
