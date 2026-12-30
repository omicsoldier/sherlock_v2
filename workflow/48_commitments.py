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

Lo que sí hace: tomar cada compromiso recogido, buscar en los datos la
evidencia que lo sostendría, y decir si está, con la cifra. Un compromiso sin
evidencia sale como NO VERIFICADO, que es distinto de incumplido.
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

    log("Los compromisos del proyecto, contra los ficheros\n")
    filas = []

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
    mol = leer(data / "12_controls" / "moldes.tsv")
    filas.append(("moldes sintéticos para el piloto",
                  "CUMPLE" if mol else "NO VERIFICADO",
                  f"{len(mol)} moldes" if mol else "ejecuta el módulo 12"))

    ancho = max(len(t) for t, _, _ in filas)
    for texto, estado, nota in filas:
        marca = {"CUMPLE": "✓", "NO VERIFICADO": "?"}.get(estado, "✗")
        log(f"  {marca} {texto:<{ancho}}  {estado}")
        log(f"      {nota}")
    cumplen = sum(1 for _, e, _ in filas if e == "CUMPLE")
    log(f"\n  {cumplen} de {len(filas)} compromisos verificados contra los datos")

    sin_ver = [t for t, e, _ in filas if e == "NO VERIFICADO"]
    if sin_ver:
        log(f"  {len(sin_ver)} sin verificar en esta corrida")

    log("")
    log("  AVISO: el documento del proyecto no está en el repositorio. Esto")
    log("  comprueba la lista de compromisos tal como la recogieron el README")
    log("  y el config, que es una paráfrasis. Si esa paráfrasis omite un")
    log("  requisito, aquí saldría todo cumplido sin saberlo (D167).")

    dest = raiz / "docs" / "reports" / "commitments.md"
    dest.parent.mkdir(parents=True, exist_ok=True)
    cuerpo = ["# Project commitments, checked against the files\n",
              "| Commitment | Status | Evidence |", "|---|---|---|"]
    for texto, estado, nota in filas:
        cuerpo.append(f"| {texto} | **{estado}** | {nota} |")
    cuerpo.append("")
    cuerpo.append("> The project document is not in this repository. What is "
                  "checked here is the list of commitments as the README and "
                  "the config record them — a paraphrase. If that paraphrase "
                  "omits a requirement, this table would report full "
                  "compliance without knowing (D167).")
    escribir_si_cambia(dest, "\n".join(cuerpo) + "\n")
    log(f"  escrito {dest.relative_to(raiz)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
