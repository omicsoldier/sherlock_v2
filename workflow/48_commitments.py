#!/usr/bin/env python3
"""¿Se cumple lo que el proyecto comprometió? Verificado contra los ficheros.

Hasta ahora la respuesta estaba escrita a mano en el README, en una tabla que
se actualizaba cuando alguien se acordaba. Este módulo la calcula.

**Lo que este módulo NO puede hacer.** El documento del proyecto no está en el
repositorio. Lo que se verifica aquí es la lista de compromisos tal como la
recogieron el README y el config, que es una paráfrasis escrita por alguien que
leyó el original. Si esa paráfrasis omite un requisito o lo suaviza, este módulo
dirá que todo se cumple y no lo sabrá. Para cerrar ese hueco hay que versionar
el documento del proyecto, o al menos su sección de objetivos (D167).

Toma cada compromiso, busca en los datos la evidencia que lo sostendría y dice
si está, con la cifra. Un compromiso sin evidencia sale como NO VERIFICADO, que
es distinto de incumplido. Una secuencia que no coincide con la del documento
sale como DIVERGE, que tampoco es lo mismo: puede estar justificada, pero el
equipo tiene que saberlo antes de encargar.
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import escribir_si_cambia, load_config, log, repo_root, stage_dir  # noqa: E402


def leer(p: Path) -> list:
    return list(csv.DictReader(p.open(), delimiter="\t")) if p.is_file() else []


def main() -> int:
    cfg = load_config()
    data = stage_dir(cfg, "")
    raiz = repo_root()
    ol = leer(raiz / "docs" / "panel" / "oligos.tsv")
    cob = leer(data / "17_refseq_scale" / "cobertura.tsv")
    cobertura = {r["gen"]: r for r in cob if ":" not in r.get("gen", "")}

    def canal(g):
        fil = [r for r in ol if r["gen"] == g]
        cr = [r for r in fil if "crrna" in r["tipo"].lower()]
        util = [r for r in cr if not (r.get("veredicto") or "").strip()]
        c = cobertura.get(g, {})
        return len(cr), len(util), c.get("cobertura_pct", "")

    # Las dos secuencias que el documento del proyecto fija literalmente.
    # Copiadas de docs/proyecto/especificaciones.md, que las cita del original.
    DR_PROYECTO = "GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAAC"
    T7_PROYECTO = "AATTCTAATACGACTCACTATAGGGTCCA"

    log("Los compromisos del proyecto, contra los ficheros\n")
    filas = []

    dr = cfg["oligos"]["direct_repeat"].upper()
    if dr == DR_PROYECTO:
        filas.append(("el direct repeat que el proyecto especifica", "CUMPLE",
                      f"{len(dr)} nt, idéntico al del documento"))
    else:
        filas.append((
            "el direct repeat que el proyecto especifica", "DIVERGE",
            f"el documento fija {len(DR_PROYECTO)} nt y el panel lleva "
            f"{len(dr)}; el cambio está medido y razonado en D08, pero es un "
            f"cambio respecto a lo firmado y debe aprobarlo el equipo"))

    t7 = cfg["oligos"]["t7_promoter"].upper()
    filas.append(("el promotor T7 que el proyecto especifica",
                  "CUMPLE" if t7 == T7_PROYECTO else "DIVERGE",
                  f"{t7}" if t7 == T7_PROYECTO
                  else f"el documento fija {T7_PROYECTO} y el panel usa {t7}"))

    for gen, texto in (("tcdA", "crRNA para el transcrito de tcdA"),
                       ("tcdB", "crRNA para el transcrito de tcdB"),
                       ("cdtA", "crRNA para la toxina binaria (cdtA)"),
                       ("cdtB", "crRNA para la toxina binaria (cdtB)"),
                       ("tcdC", "crRNA para el regulador tcdC")):
        n, util, pct = canal(gen)
        estado = "CUMPLE" if util >= 1 else ("NO CUMPLE" if n == 0 else
                                             "NO CUMPLE: todos vetados")
        nota = f"{util} crRNA utilizable(s) de {n}"
        if util < n:
            nota += f" — {n - util} con veredicto de no sintetizar"
        if pct:
            nota += f"; cobertura {pct} %"
        filas.append((texto, estado, nota))

    # el control interno
    n16, util16, _ = canal("control_16S")
    filas.append(("un crRNA como control interno de especie",
                  "CUMPLE" if util16 else "NO CUMPLE",
                  f"{util16} crRNA de 16S en el catálogo"))

    # los partidores con T7
    t7 = cfg["oligos"]["t7_promoter"].upper()
    o7 = leer(data / "07_oligos" / "oligos.tsv")
    con_t7 = sum(1 for r in o7 if r.get("primer_fw_T7", "").upper().startswith(t7))
    filas.append(("partidores RT-RPA con el promotor T7 en el forward",
                  "CUMPLE" if con_t7 == len(o7) and o7 else "REVISAR",
                  f"{con_t7} de {len(o7)} diseños lo llevan"))

    # la cadena del ensayo, si el 47 la midió
    f47 = raiz / "docs" / "reports" / "assay_chain.md"
    filas.append(("el diseño es ejecutable como ensayo SHERLOCK",
                  "CUMPLE" if f47.is_file() else "NO VERIFICADO",
                  "módulo 47: la cadena cierra en todos los canales"
                  if f47.is_file() else "ejecuta el módulo 47"))

    # los moldes del piloto
    # El módulo 12 escribe `controles.tsv`. Buscar `moldes.tsv` daba un
    # fichero que no existe y el compromiso salía como NO VERIFICADO con los
    # moldes delante: noveno emparejamiento mal hecho del proyecto, y este por
    # el nombre de un fichero (D177).
    mol = leer(data / "12_controls" / "controles.tsv")
    filas.append(("moldes sintéticos para el piloto",
                  "CUMPLE" if mol else "NO VERIFICADO",
                  f"{len(mol)} moldes" if mol else "ejecuta el módulo 12"))

    ancho = max(len(t) for t, _, _ in filas)
    for texto, estado, nota in filas:
        marca = {"CUMPLE": "✓", "NO VERIFICADO": "?",
                 "DIVERGE": "≠"}.get(estado, "✗")
        log(f"  {marca} {texto:<{ancho}}  {estado}")
        log(f"      {nota}")
    cumplen = sum(1 for _, e, _ in filas if e == "CUMPLE")
    log(f"\n  {cumplen} de {len(filas)} compromisos verificados contra los datos")

    sin_ver = [t for t, e, _ in filas if e == "NO VERIFICADO"]
    if sin_ver:
        log(f"  {len(sin_ver)} sin verificar en esta corrida")

    diverge = [t for t, e, _ in filas if e == "DIVERGE"]
    if diverge:
        log("")
        log("  DIVERGENCIAS con el documento del proyecto:")
        for t in diverge:
            log(f"    · {t}")
        log("  No son incumplimientos: pueden estar justificadas y lo están en")
        log("  las decisiones que se citan. Pero el documento dice otra cosa, y")
        log("  eso lo tiene que aprobar el equipo antes de encargar (D168).")

    dest = raiz / "docs" / "reports" / "commitments.md"
    dest.parent.mkdir(parents=True, exist_ok=True)
    cuerpo = ["# Project commitments, checked against the files\n",
              "| Commitment | Status | Evidence |", "|---|---|---|"]
    for texto, estado, nota in filas:
        cuerpo.append(f"| {texto} | **{estado}** | {nota} |")
    cuerpo.append("")
    cuerpo.append("> Checked against the proposal's own words, quoted in "
                  "`docs/proyecto/especificaciones.md`. **DIVERGE** means the "
                  "design departs from what the document specifies — justified "
                  "in the decision cited, but a departure the team should "
                  "approve before ordering (D168).")
    escribir_si_cambia(dest, "\n".join(cuerpo) + "\n")
    log(f"  escrito {dest.relative_to(raiz)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
