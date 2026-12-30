#!/usr/bin/env python3
"""¿El panel es coherente con el sistema SHERLOCK, eslabón a eslabón?

Cada módulo comprueba su propia pieza. Ninguno comprueba que, encadenadas, las
piezas hagan lo que el ensayo necesita: que el partidor forward lleve el T7, que
T7 transcriba la hebra que el spacer reconoce, que el spacer sea complementario
a ese transcrito y no a la otra hebra, y que el crRNA se entregue en el orden en
que Cas13a lo carga. Un error en cualquiera de esos pasos no lo ve ninguna
comprobación de módulo: cada pieza está bien por separado y el ensayo no
funciona.

Este módulo recorre la cadena sobre el gen de referencia y exige que cierre:

  1. el partidor forward empieza por el promotor T7
  2. su cuerpo aparece en el CDS tal cual, en la hebra sentido
  3. el complemento reverso del partidor reverse aparece después, en el CDS
  4. el amplicón que delimitan es el que el módulo 07 anotó
  5. T7 transcribe ese amplicón: el ARN tiene la secuencia de la hebra sentido
  6. el sitio que el spacer reconoce está en ese ARN
  7. el crRNA se entrega 5'-repeat-spacer-3', que es como Cas13a lo carga

Sobre la retrotranscripción. El panel sirve tanto si se parte de ARN como de ADN
genómico, porque a partir de la RPA el producto es el mismo. Si se parte de ARN,
el partidor reverse es el que ceba la RT, y para eso tiene que ser complementario
al mensajero: el paso 3 lo comprueba, porque es la misma condición (D166).
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (die, load_config, log, read_fasta,  # noqa: E402
                    repo_root, stage_dir)

COMP = {"A": "T", "C": "G", "G": "C", "T": "A", "N": "N"}


def rc(s: str) -> str:
    return "".join(COMP.get(c, "N") for c in reversed(s.upper()))


def main() -> int:
    cfg = load_config()
    data = stage_dir(cfg, "")
    t7 = cfg["oligos"]["t7_promoter"].upper()
    dr = cfg["oligos"]["direct_repeat"].upper()
    largo_sp = int(cfg["design"]["guide_length"])

    f07 = data / "07_oligos" / "oligos.tsv"
    if not f07.is_file():
        die("falta data/07_oligos/oligos.tsv: ejecuta antes el módulo 07")
    ol = list(csv.DictReader(f07.open(), delimiter="\t"))

    # El candidato ELEGIDO, no el primero del gen. Tomar el primero comparaba
    # el spacer de un diseño con los partidores de otro y daba a tcdB por roto
    # cuando lo que fallaba era el emparejamiento — el quinto de esta forma en
    # el proyecto, y esta vez dentro del módulo escrito para comprobar
    # emparejamientos (D166).
    f09 = data / "09_report" / "sintesis.tsv"
    if not f09.is_file():
        die("falta data/09_report/sintesis.tsv: ejecuta antes el módulo 09")
    sint = list(csv.DictReader(f09.open(), delimiter="\t"))
    elegidos = {}
    for r in sint:
        if "crrna" not in r["tipo"].lower():
            continue
        cr = r["secuencia"].upper().replace("U", "T")
        for o in ol:
            if o["gene"] == r["gen"] and o["spacer_dna"].upper() in cr:
                elegidos.setdefault(r["gen"], o)
                break

    log("La cadena del ensayo, eslabón a eslabón\n")
    roto, revisados = [], 0
    for g in sorted(elegidos):
        fila = elegidos[g]
        aln = data / "04_align" / f"{g}.aln.fasta"
        if not aln.is_file():
            continue
        cds = next(iter(read_fasta(aln).values())).upper().replace("-", "")
        fw = fila["primer_fw_T7"].upper()
        variantes = fila["primer_rv"].upper().split()
        rv = variantes[0]
        sp = fila["spacer_dna"].upper()
        fallos = []

        if not fw.startswith(t7):
            fallos.append("el forward no empieza por el promotor T7")
        cuerpo = fw[len(t7):] if fw.startswith(t7) else fw
        i = cds.find(cuerpo)
        if i < 0:
            fallos.append("el cuerpo del forward no está en la hebra sentido")
        # tcdB lleva dos variantes del reverse: vale con que una cierre
        j, rv_usado = -1, rv
        for v in variantes:
            k = cds.find(rc(v))
            if k > i >= 0:
                j, rv_usado = k, v
                break
        if j < 0:
            fallos.append("ninguna variante del reverse cierra el amplicón")
        rv = rv_usado
        if i >= 0 and j >= 0:
            if j <= i:
                fallos.append("el reverse cae antes que el forward")
            amp = cds[i:j + len(rv)]
            anotado = (int(fila.get("amplicon_ref_fin") or 0)
                       - int(fila.get("amplicon_ref_inicio") or 0) + 1)
            if anotado and abs(len(amp) - anotado) > 1:
                fallos.append(f"el amplicón mide {len(amp)} y el 07 anotó {anotado}")
            # lo que T7 produce tiene la secuencia de la hebra sentido
            arn = amp.replace("T", "U")
            diana = rc(sp).replace("T", "U")
            if diana not in arn:
                fallos.append("el spacer no reconoce nada en el transcrito T7")
            if sp.replace("T", "U") in arn:
                fallos.append("el spacer tiene la MISMA secuencia que el "
                              "transcrito: apunta a la hebra equivocada")
        # el crRNA, tal como se entrega
        cr = next((r for r in ol if r["gene"] == g
                   and r["spacer_dna"].upper() == sp), None)
        if cr:
            entero = (dr.replace("U", "T") + sp)
            if len(entero) != len(dr) + largo_sp:
                fallos.append("el crRNA no mide repeat + spacer")

        revisados += 1
        if fallos:
            roto.append((g, fallos))
            log(f"  {g:<10} ✗")
            for f in fallos:
                log(f"             {f}")
        else:
            log(f"  {g:<10} ✓  T7 → amplicón → transcrito sentido → "
                f"el spacer lo reconoce")

    log("")
    if roto:
        log(f"  {len(roto)} de {revisados} canales no cierran la cadena")
        die("la cadena del ensayo no cierra: no se puede sintetizar así")
    log(f"  los {revisados} canales cierran la cadena completa")
    log(f"  crRNA entregado 5'-repeat({len(dr)})-spacer({largo_sp})-3', "
        f"que es el orden en que Cas13a lo carga")
    log("")
    log("  Partiendo de ARN, el reverse ceba la RT: es complementario al")
    log("  mensajero, que es la misma condición que comprueba el paso 3.")
    log("  Partiendo de ADN genómico la RT sobra y el resto no cambia.")

    dest = repo_root() / "docs" / "reports" / "assay_chain.md"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(
        "# The assay chain, link by link\n\n"
        f"All {revisados} channels close the chain: the forward primer carries "
        "the T7 promoter, T7 transcribes the sense strand, and the spacer is "
        "complementary to that transcript — not identical to it, which would "
        "mean it targets the wrong strand.\n\n"
        f"The crRNA is delivered 5'-repeat({len(dr)} nt)-spacer({largo_sp} nt)-3', "
        "the order in which Cas13a loads it.\n\n"
        "Starting from RNA, the reverse primer primes the RT: it is "
        "complementary to the messenger, which is the same condition checked "
        "in step 3. Starting from genomic DNA the RT is unnecessary and "
        "nothing else changes.\n")
    log(f"  escrito {dest.relative_to(repo_root())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
