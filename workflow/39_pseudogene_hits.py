#!/usr/bin/env python3
"""Si un sitio del panel sobrevive en un gen roto, el ensayo miente.

El módulo 03 descarta, por gen, las secuencias que la anotación llamó como el
gen blanco pero que no se parecen lo bastante a la referencia. En cdtA son 99 de
329, y el informe las separa en dos clases: fragmentos que sí comparten
secuencia con la referencia, que son el gen degenerado —el CdtLoc lleva
pseudogenes de cdtAB en cepas descritas, Carter et al. 2007
(doi:10.1128/JB.00731-07)—, y secuencias de longitud normal sin homología, que
son otro gen al que la anotación dio el mismo producto.

Los primeros importan clínicamente. Si el sitio del crRNA de cdtA cae dentro de
lo que queda del pseudogén, el ensayo dará toxina binaria positiva en una cepa
que no la produce, y el informe de laboratorio dirá que hay un gen que está
roto. Para un ensayo cuyo objeto es distinguir C. difficile toxigénico, ese
falso positivo no es un detalle de implementación.

Este módulo mide exactamente eso: cuántas de las secuencias rechazadas contienen
cada sonda del panel.

Va después del módulo 09, no después del 03: mide las sondas del panel, y el
panel sale de la síntesis que escribe el 09.

    python3 workflow/39_pseudogene_hits.py [--config RUTA]
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (busca, die, load_config, log, read_fasta,  # noqa: E402
                    sondas_del_panel, stage_dir)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config")
    args = ap.parse_args()

    cfg = load_config(Path(args.config) if args.config else None)
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "39_pseudogene_hits")

    cds = data / "03_cds"
    rechazados = sorted((cds / "rechazados").glob("*.fasta"))
    if not rechazados:
        die(f"no hay ficheros en {cds}/rechazados/; ejecuta antes el "
            "módulo 03 (si ya lo hiciste con una versión anterior, vuelve a "
            "ejecutarlo: antes no guardaba estas secuencias)")

    sondas = sondas_del_panel(data)
    log("Sondas del panel contra lo que el módulo 03 rechazó\n")

    filas = []
    for f in rechazados:
        gene = f.stem
        seqs = read_fasta(f)
        # Solo las sondas de ese gen: una sonda de tcdA no tiene por qué
        # aparecer en un fragmento de cdtA, y contarlo sería ruido.
        propias = {k: v for k, v in sondas.items() if k.split(":")[0] == gene}
        if not propias:
            continue

        # Dónde cae el sitio dentro del gen íntegro. Sin esto, un "0 de 99"
        # engaña: la mayoría de los fragmentos no llegan a esa posición, así
        # que no podrían contener el sitio ni aunque el gen estuviera entero, y
        # contarlos en el denominador convierte una limitación de longitud en
        # un resultado (D95).
        integro = cds / f"{gene}.fasta"
        pos = -1
        if integro.is_file():
            enteras = read_fasta(integro)
            for v in enteras.values():
                for nombre_s, s_ in propias.items():
                    if s_.get("sitio"):
                        i = v.upper().find(s_["sitio"])
                        if i >= 0:
                            pos = max(pos, i + len(s_["sitio"]))
                            break
                if pos > 0:
                    break

        log(f"{gene}: {len(seqs)} secuencias rechazadas, {len(propias)} sonda(s) del panel")
        if pos > 0:
            alcanzan = sum(1 for v in seqs.values() if len(v) >= pos)
            log(f"  el sitio acaba en la posición {pos} del gen íntegro; "
                f"{alcanzan}/{len(seqs)} de las rechazadas llegan ahí")
        for nombre, s in sorted(propias.items()):
            sitio = s.get("sitio")
            if not sitio:
                continue
            # Solo las que por longitud podrían contenerlo: ese es el
            # denominador que significa algo.
            candidatas = {a: sq for a, sq in seqs.items()
                          if pos <= 0 or len(sq) >= pos}
            con_sitio = [a for a, sq in candidatas.items() if busca(sq.upper(), sitio)]
            # El amplicón entero, que es lo que de verdad hace falta para que el
            # ensayo dé señal: sin los dos partidores no hay RPA.
            partes = [s[k] for k in ("sitio", "partidor", "partidor_rv") if s.get(k)]
            con_todo = [a for a, sq in candidatas.items()
                        if all(busca(sq.upper(), p) for p in partes)]
            filas.append({
                "gen": gene,
                "sonda": nombre,
                "rechazadas": len(seqs),
                "lo_bastante_largas": len(candidatas),
                "con_el_sitio_del_crrna": len(con_sitio),
                "con_el_amplicon_completo": len(con_todo),
                "accesiones": ";".join(sorted(con_todo)[:20]),
            })
            marca = ""
            if con_todo:
                marca = "  <- el ensayo daría senal en estas"
            log(f"  {nombre:<20} sitio en {len(con_sitio):>3}/{len(candidatas)} "
                f"de las que podrían llevarlo, amplicón completo en "
                f"{len(con_todo):>3}/{len(candidatas)}{marca}")
        log("")

    if not filas:
        log("Ninguna sonda del panel corresponde a un gen con secuencias rechazadas.")
        return 0

    dest = out / "pseudogenes.tsv"
    with dest.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]), delimiter="\t")
        w.writeheader()
        w.writerows(filas)

    total = sum(r["con_el_amplicon_completo"] for r in filas)
    if total:
        log(f"ATENCIÓN: {total} caso(s) en los que el amplicón entero está "
            "presente en una secuencia que el diseño descartó. Son cepas en las "
            "que el ensayo daría señal para un gen que la anotación no reconoce "
            "como íntegro.")
    else:
        medidos = [r for r in filas if r["lo_bastante_largas"] > 0]
        sin_medir = [r for r in filas if r["lo_bastante_largas"] == 0]
        if medidos:
            log("Ningún amplicón completo donde se pudo medir: "
                + ", ".join(f"{r['sonda']} 0/{r['lo_bastante_largas']}"
                            for r in medidos) + ".")
        if sin_medir:
            log("Sin medir, porque ninguna secuencia rechazada llega a la "
                "posición del sitio: "
                + ", ".join(f"{r['sonda']} ({r['rechazadas']} rechazadas, todas "
                            "más cortas)" for r in sin_medir) + ".")

        # Un cero aquí no es un panel limpio de pseudogenes. Este módulo solo mira
        # lo que el módulo 03 descartó, es decir, secuencias que la anotación
        # llamó por el nombre del gen blanco. El pseudogén que importaba —el
        # remanente del CdtLoc donde cae el crRNA de cóctel de cdtB— está anotado
        # `/product = iota toxin protein Ib`, no cdtB, así que el 03 ni lo extrae
        # y aquí no puede aparecer. Quien lea este cero en un módulo que se llama
        # `pseudogene_hits` puede quedarse tranquilo sin motivo (D135, D139).
        log("")
        log("Esto no cubre la pregunta entera. Solo mira lo que el módulo 03")
        log("descartó, que son secuencias anotadas con el nombre del gen. Un")
        log("pseudogén anotado con otro producto no llega hasta aquí: así se coló")
        log("el cóctel de cdtB, que cae en el remanente del CdtLoc anotado como")
        log("«iota toxin protein Ib» (D132, D134). Para eso está el módulo 42:")
        log("  python3 workflow/42_annotated_pseudogenes.py")
        if not medidos:
            log("De modo que este módulo no afirma nada sobre el panel todavía: "
                "no hubo nada que medir.")
    log(f"\n  {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
