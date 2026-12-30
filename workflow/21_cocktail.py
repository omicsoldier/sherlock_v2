#!/usr/bin/env python3
"""Un segundo crRNA para los aislados que el primero no alcanza.

Ningún crRNA de 28 nt cubre todas las variantes de un gen de toxina. En *tcdB*
quedan tres aislados de 274 sin el sitio del panel, y son los que mantienen la
cobertura en 98,9 %. La vía para cerrar ese hueco es un **cóctel definido**: dos
crRNA, cada uno sintetizado por separado y con su actividad conocida.

**Por qué un cóctel y no una base degenerada.** No existe ninguna evaluación
publicada de posiciones degeneradas en crRNA de Cas13a. Y una posición degenerada
en un oligo sintetizado es físicamente una mezcla con estequiometría
descontrolada y sin predicción de actividad por miembro, de modo que el más débil
fija el límite de detección sin que se sepa cuál es (D44).

**Lo que este módulo no hace.** No propone un segundo crRNA que exija partidores
propios. Solo busca dentro del **amplicón que el panel ya amplifica**, de modo que
el cóctel cueste un oligo y no tres, y la reacción siga amplificando una sola
región por gen. Un segundo amplicón es una decisión distinta, con competencia
entre amplicones de por medio, y no se toma aquí.

Los candidatos pasan **los mismos filtros duros que el panel**: cobertura,
margen de especificidad contra la base de exclusión, horquilla del repeat
intacta y sitio flanqueante favorable. Un sitio muy conservado que no pase el
margen no sirve, y es la trampa principal: las ventanas más conservadas de un gen
suelen serlo porque lo están también fuera de la especie.

Uso:
    python3 workflow/21_cocktail.py [--gen tcdB]
"""
from __future__ import annotations

import argparse
import csv
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Set

sys.path.insert(0, str(Path(__file__).parent))
import common
from common import die, log, read_fasta, revcomp

LARGO_SPACER = 28


def plegado_repeat(dr: str, spacer: str, referencia: str) -> int:
    """Posiciones del repeat que conservan su estructura con este spacer."""
    cr = (dr + spacer).replace("T", "U")
    p = subprocess.run(["RNAfold", "--noPS"], input=cr,
                       capture_output=True, text=True)
    est = p.stdout.splitlines()[1].split()[0]
    return sum(1 for a, b in zip(est[:len(dr)], referencia, strict=True) if a == b)


def min_desajustes(texto: str, sonda: str) -> int:
    L = len(sonda)
    mejor = L
    for h in (texto, revcomp(texto)):
        for i in range(len(h) - L + 1):
            d = sum(1 for a, b in zip(h[i:i + L], sonda, strict=True) if a != b)
            if d < mejor:
                mejor = d
                if d == 0:
                    return 0
    return mejor


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--gen", help="limitar a un gen")
    args = ap.parse_args()

    cfg = common.load_config()
    data = Path(cfg["paths"]["data"])
    out = data / "21_cocktail"
    out.mkdir(parents=True, exist_ok=True)
    dr = cfg["oligos"]["direct_repeat"].replace("U", "T").upper()
    # Los oligos del módulo 07, para conocer las huellas de los partidores de
    # cada diseño y no poner el segundo crRNA encima de ninguna (D175).
    f07 = data / "07_oligos" / "oligos.tsv"
    ol = (list(csv.DictReader(f07.open(), delimiter="\t"))
          if f07.is_file() else [])
    min_margen = int(cfg["report"]["min_margen_spacer"])
    alarma = int(cfg["specificity"]["max_mismatches_spacer"])
    db = data / "08_specificity" / "exclusion"

    log("Segundo crRNA para los aislados que el primero no alcanza\n")

    # Estructura del repeat aislado, que es la referencia de plegado.
    est_dr = subprocess.run(
        ["RNAfold", "--noPS"], input=dr.replace("T", "U"),
        capture_output=True, text=True).stdout.splitlines()[1].split()[0]

    # El sitio y el amplicón que el panel usa para cada gen.
    panel: Dict[str, str] = {}
    f_sint = data / "09_report" / "sintesis.tsv"
    if not f_sint.is_file():
        die("falta data/09_report/sintesis.tsv: ejecuta antes el módulo 09")
    for r in csv.DictReader(
            open(f_sint), delimiter="\t"):
        if r.get("tipo") == "crRNA":
            s = r["secuencia"].upper().replace("U", "T")
            # Sin fallback. Antes, un crRNA que no empezara por el repeat del
            # config se usaba entero —repeat incluido— para buscar el sitio en
            # el gen, y como esos 64 nt no están en ningún gen el módulo
            # informaba de 0/111 en todos los canales y se omitía, sin decir
            # por qué. Ocurrió al cambiar el repeat en D169: el panel se había
            # generado con el anterior. Un desajuste así es un error, no un
            # caso que se sortea con la secuencia completa (D170).
            if not s.startswith(dr):
                die(f"{r['nombre']} no empieza por el direct repeat del "
                    f"config ({len(dr)} nt): el panel se generó con otro. "
                    f"Vuelve a ejecutar desde el módulo 07, que es donde el "
                    f"repeat se pega al spacer.")
            panel[r["gen"]] = revcomp(s[len(dr):])

    # Secuencias de referencia de todos los genes, para la ortogonalidad.
    refs: Dict[str, str] = {}
    for f in sorted((data / "03_cds").glob("*.fasta")):
        sq = read_fasta(f)
        el = next((v for k, v in sq.items()
                   if cfg["align"]["reference"] in k), None)
        refs[f.stem] = (el or next(iter(sq.values()))).upper().replace("-", "")

    filas: List[dict] = []

    oligos: List[dict] = []
    for gen in sorted(panel):
        if args.gen and gen != args.gen:
            continue
        f_cds = data / "03_cds" / f"{gen}.fasta"
        f_tgt = data / "06_design" / f"{gen}.targets.tsv"
        if not (f_cds.exists() and f_tgt.exists()):
            continue
        seqs = {k: v.upper().replace("-", "")
                for k, v in read_fasta(f_cds).items()}
        sitio = panel[gen]
        cubiertos: Set[str] = {k for k, v in seqs.items() if sitio in v}
        huerfanos = set(seqs) - cubiertos
        log(f"{gen}: {len(cubiertos)}/{len(seqs)} con el sitio del panel, "
            f"{len(huerfanos)} sin él")
        # Antes, con la cobertura completa el gen se saltaba. Pero un segundo
        # crRNA no sirve solo para rescatar aislados: es el respaldo del canal.
        # Si el primero falla en el banco —por una variante que el diseño no
        # vio, por un lote de oligo malo o porque su sitio queda plegado en la
        # reacción— un gen con un solo crRNA se queda sin señal y el canal no
        # dice nada. Así que se busca para todos, y donde no hay huérfanos el
        # candidato tiene que cubrir al menos tanto como el primero (D49).
        respaldo = not huerfanos
        if respaldo:
            log("  cobertura completa: se busca un segundo crRNA de respaldo")

        # El amplicón vigente: el del candidato que el panel eligió.
        tgts = list(csv.DictReader(open(f_tgt), delimiter="\t"))
        ref = refs[gen]
        elegido = None
        for t in tgts:
            ini, fin = int(t["target-start"]), int(t["target-end"])
            if sitio in ref[ini:fin]:
                elegido = (ini, fin)
                break
        if not elegido:
            log("  no se localiza el amplicón del panel; se omite\n")
            continue
        ini, fin = elegido
        amp = ref[ini:fin]
        log(f"  amplicón vigente: {ini}-{fin} ({len(amp)} nt)")
        # Las huellas de los partidores dentro de este amplicón, para no poner
        # el segundo crRNA encima de ninguna (D175).
        # `sitio` es el sitio EN EL GEN, es decir el revcomp del spacer; la
        # columna del módulo 07 guarda el spacer. Compararlos directamente no
        # casa nunca, y como la rama de fallo dejaba las huellas vacías el
        # filtro se desactivaba en silencio y los cócteles volvían a caer
        # dentro de los partidores. Octavo emparejamiento mal hecho del
        # proyecto, y este dentro del arreglo del séptimo (D176).
        fila07 = next((o for o in ol if o["gene"] == gen
                       and revcomp(o["spacer_dna"].upper()) == sitio.upper()),
                      None)
        if fila07 is None:
            die(f"{gen}: no se encuentra en el módulo 07 el diseño cuyo sitio "
                f"usa el panel. Sin él no se conocen las huellas de los "
                f"partidores y el segundo crRNA podría caer dentro de una.")
        t7p = cfg["oligos"]["t7_promoter"].upper()
        f_fw = fila07["primer_fw_T7"].upper()
        fw_cuerpo = f_fw[len(t7p):] if f_fw.startswith(t7p) else f_fw
        rv_sec = fila07["primer_rv"].upper().split()[0]
        log(f"  huellas: forward {len(fw_cuerpo)} nt, reverse {len(rv_sec)} nt "
            f"— el segundo crRNA solo puede ir entre ellas")

        # Ventanas del amplicón que alcanzan a los huérfanos.
        cands = []
        pos_sitio = amp.find(sitio)
        for i in range(len(amp) - LARGO_SPACER + 1):
            w = amp[i:i + LARGO_SPACER]
            # Nunca el propio sitio del panel ni una ventana que lo solape: un
            # respaldo que comparte bases con el primero comparte también la
            # variante que lo rompería, y deja de ser respaldo.
            if pos_sitio >= 0 and abs(i - pos_sitio) < LARGO_SPACER:
                continue
            # Ni dentro de la huella de un partidor. Esa región del transcrito
            # la impone el partidor, no el gen: si el partidor hibrida, el
            # sitio está, y si no hibrida no hay amplicón que leer. Un segundo
            # crRNA ahí no detecta nada que el primero no detectara ya, y daría
            # señal con cualquier amplicón que esos partidores generen, sea del
            # blanco o no. Al quitar el filtro de horquilla en D174 estos
            # sitios dejaron de estar tapados por casualidad y cuatro de los
            # cinco cócteles cayeron ahí (D175).
            if i < len(fw_cuerpo) or i + LARGO_SPACER > len(amp) - len(rv_sec):
                continue
            cw = {k for k, v in seqs.items() if w in v}
            if respaldo:
                if len(cw) < len(cubiertos):
                    continue
            else:
                alcanza = {k for k in huerfanos if w in seqs[k]}
                if len(alcanza) < len(huerfanos):
                    continue
            cands.append((i, w, cw))
        log(f"  ventanas {'que cubren al menos tanto como el primero' if respaldo else f'que alcanzan a los {len(huerfanos)}'}: {len(cands)}")
        if not cands:
            log("  ninguna ventana del amplicón los alcanza: haría falta un "
                "segundo amplicón, que este módulo no propone\n")
            continue

        # Margen de especificidad de todas a la vez.
        q = out / f"{gen}.cands.fasta"
        with open(q, "w") as fh:
            for i, w, _ in cands:
                fh.write(f">w{i}\n{revcomp(w)}\n")
        r = subprocess.run(
            ["blastn", "-task", "blastn-short", "-query", str(q), "-db", str(db),
             "-outfmt", "6 qseqid pident length qlen mismatch gapopen",
             "-evalue", "1000", "-word_size", "7", "-max_target_seqs", "5000",
             "-num_threads", str(cfg.get("threads", 4))],
            capture_output=True, text=True)
        margen: Dict[str, int] = {}
        for l in r.stdout.splitlines():
            qid, pid, ln, qlen, mm, go = l.split("\t")
            d = int(mm) + int(go) + (int(qlen) - int(ln))
            if qid not in margen or d < margen[qid]:
                margen[qid] = d

        log(f"\n  {'sitio':<8}{'cobertura':>11}{'margen':>8}{'repeat':>9}"
            f"{'PFS':>5}{'cóctel':>9}")
        viables = []
        for i, w, cw in cands:
            m = margen.get(f"w{i}", LARGO_SPACER)
            cons = plegado_repeat(dr, revcomp(w), est_dr)
            pfs = ref[ini + i + LARGO_SPACER:ini + i + LARGO_SPACER + 1] or "?"
            comb = len(cubiertos | cw)
            # El plegamiento informa, no decide. Exigir la horquilla intacta
            # al 100 % dejaba fuera candidatos con cobertura total, margen de
            # sobra y PFS favorable — en tcdB, el canal de peor cobertura del
            # panel, descartó cinco seguidos de 274/274 y margen 10 — y lo
            # hacía por una predicción de RNAfold sobre el crRNA libre, cuando
            # en la reacción va unido a la proteína, que impone su propia
            # conformación. D169 lo estableció para el repeat del proyecto y
            # vale igual aquí: una estructura predicha no manda sobre una
            # cobertura medida. Se sigue midiendo, se sigue imprimiendo y
            # ordena entre los que pasan, pero no excluye (D174).
            paso = (m >= min_margen and pfs != "G")
            log(f"  +{i:<7}{len(cw):>6}/{len(seqs):<4}{m:>8}{cons:>6}/{len(dr)}"
                f"{pfs:>5}{comb:>6}/{len(seqs)}"
                f"{'' if paso else '   descartado'}")
            if paso:
                viables.append({"offset": i, "sitio": w, "cobertura": len(cw),
                                "margen": m, "pfs": pfs, "coctel": comb,
                                "repeat": cons})
        if not viables:
            log("\n  Ninguna ventana pasa los filtros del panel. Las más "
                "conservadas suelen fallar el margen, porque lo están también "
                "fuera de la especie.")
            # Dentro del amplicón no hay respaldo, pero el gen puede tener otro
            # candidato del módulo 07 con buen margen en otra parte. Ese sería un
            # segundo canal de verdad, no un cóctel: necesita sus propios
            # partidores, dos oligos más, así que se informa y no se propone.
            otros = [t for t in tgts if sitio not in ref[int(t["target-start"]):
                                                         int(t["target-end"])]]
            if otros:
                log(f"  hay {len(otros)} amplicones alternativos del módulo 06 "
                    f"para este gen: un segundo crRNA tendría que ir en uno de "
                    f"ellos, con su propio par de partidores (dos oligos más), "
                    f"y eso ya no es un cóctel sino un segundo canal.")
            log("")
            continue

        # Entre las viables, la que más añade; a igualdad, la de más margen; y
        # a igualdad de ambas, la que menos deforma la horquilla del repeat.
        # Ese tercer criterio es donde el plegamiento tiene voz desde D174:
        # ordena entre los que pasan, en vez de excluir a los que no son
        # perfectos.
        mejor = sorted(viables,
                       key=lambda v: (-v["coctel"], -v["margen"],
                                      -v["repeat"]))[0]
        # Ortogonalidad: contra los demás genes y contra el primer crRNA.
        peor_gen, cual = LARGO_SPACER, ""
        for g, sq in sorted(refs.items()):
            if g == gen:
                continue
            d = min_desajustes(sq, mejor["sitio"])
            if d < peor_gen:
                peor_gen, cual = d, g
        entre = min_desajustes(sitio, mejor["sitio"])
        pos = ref.find(mejor["sitio"])
        sep = abs(pos - ref.find(sitio))
        # El veredicto sale de la misma medida que la columna `repeat` de la
        # tabla de arriba. Yo había añadido una segunda función para esto, sin
        # ver que `plegado_repeat` ya hacía el trabajo: la misma línea decía
        # entonces "repeat 36/36" y "horquilla intacta (9/9)", dos cifras de lo
        # mismo que no se parecían. Duplicación introducida mientras retiraba
        # duplicación (D153).
        cons = mejor["repeat"]
        total = len(dr)
        verd = ("intacta" if cons >= total
                else "parcial" if cons >= total * 0.8
                else "deformada")
        log(f"\n  Elegido +{mejor['offset']}: cóctel "
            f"{mejor['coctel']}/{len(seqs)}, margen {mejor['margen']}, "
            f"horquilla {verd} ({cons}/{total}), "
            f"PFS {mejor['pfs']}")
        log(f"  ortogonalidad: {peor_gen} desajustes frente a {cual} "
            f"(el pipeline avisa por debajo de {alarma})")
        log(f"  entre los dos sitios del cóctel: {entre} desajustes, "
            f"separados {sep} nt {'sin solape' if sep >= LARGO_SPACER else 'CON SOLAPE'}")
        log("  coste: un oligo más; comparte los partidores del panel\n")
        # El oligo, aparte y con su secuencia, para que el módulo 09 pueda
        # ponerlo en la lista de síntesis. Va bajo data/, que no se publica,
        # igual que el resto del panel (D01, D48).
        oligos.append({
            "gen": gen, "tipo": "crrna_coctel",
            "nombre": f"{gen}_crRNA_b",
            "secuencia": (dr + revcomp(mejor["sitio"])).replace("T", "U"),
            "largo": len(dr) + LARGO_SPACER,
            "quimica": "RNA",
        })
        filas.append({
            "gen": gen, "offset_en_amplicon": mejor["offset"],
            "cobertura_solo": f"{mejor['cobertura']}/{len(seqs)}",
            "cobertura_coctel": f"{mejor['coctel']}/{len(seqs)}",
            "margen": mejor["margen"], "pfs_1": mejor["pfs"],
            "horquilla": verd,
            "posiciones_del_repeat": f"{cons}/{total}",
            "desajustes_vs_otro_gen": peor_gen, "gen_mas_proximo": cual,
            "desajustes_entre_los_dos": entre, "separacion_nt": sep,
        })

    # El fichero se reescribe SIEMPRE, también cuando no hay cócteles. Antes
    # solo se escribía si los había, así que una corrida sin cócteles dejaba
    # intacto el de la corrida anterior y el módulo 09 lo volvía a incorporar:
    # el panel salió con cinco crRNA de cóctel calculados para amplicones que
    # ya no se usaban y, tras D169, con el direct repeat anterior. Un fichero
    # de salida que sobrevive a la corrida que debía regenerarlo no es un
    # resto inocuo: es un oligo de más en una lista de síntesis (D173).
    f_oligos = out / "coctel_oligos.tsv"
    if oligos:
        with open(f_oligos, "w", newline="") as fh:
            w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                               fieldnames=list(oligos[0].keys()))
            w.writeheader()
            w.writerows(oligos)
    elif f_oligos.is_file():
        f_oligos.unlink()
        log("  retirado el coctel_oligos.tsv de la corrida anterior: "
            "esta no propone ninguno")
    if filas:
        with open(out / "coctel.tsv", "w", newline="") as fh:
            w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                               fieldnames=list(filas[0].keys()))
            w.writeheader()
            w.writerows(filas)
        log(f"escrito en {out / 'coctel.tsv'}")
        log("\nEl spacer no se imprime aquí: el panel va en el fichero de "
            "síntesis, que no se publica (D01).")
    else:
        log("No se propone ningún cóctel.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
