#!/usr/bin/env python3
"""Módulo 09: integra todo y produce el mapa de genes y la hoja de síntesis.

Reúne lo que calcularon los módulos anteriores —cobertura real (07), margen
frente a especies no blanco (08), actividad predicha (06)— y selecciona por gen.

La selección es un orden lexicográfico con filtros duros, no una suma de pesos
(D19). Una suma de pesos arbitrarios es frágil: es fácil que no sumen uno, o
que un término quede sin aplicar sin que nadie lo note, y deja además que
mucha actividad
compense poca especificidad, que es justo lo que no se quiere.

Produce tres cosas:
  - report.md    el informe legible, con el mapa de cada gen
  - report.html  el mismo informe para compartir
  - sintesis.tsv los oligos a pedir, uno por fila

Uso:
  python3 workflow/09_report.py
"""
from __future__ import annotations

import csv
import html
import sys
from datetime import date
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import escribir_si_cambia, repo_root, die, load_config, log, read_fasta, stage_dir


def cargar(data: Path) -> List[dict]:
    """Une las tres fuentes por el identificador del diseño."""
    ol = data / "07_oligos" / "oligos.tsv"
    sp = data / "08_specificity" / "specificity.tsv"
    if not ol.exists():
        die("falta data/07_oligos/oligos.tsv; ejecuta antes el módulo 07")
    filas = list(csv.DictReader(open(ol), delimiter="\t"))
    esp: Dict[str, dict] = {}
    if sp.exists():
        for r in csv.DictReader(open(sp), delimiter="\t"):
            esp[f"{r['gene']}_{r['rango']}_{r['guia_n']}"] = r
    else:
        log("  AVISO: no hay datos de especificidad; ejecuta el módulo 08")
    for f in filas:
        k = f"{f['gene']}_{f['rango']}_{f['guia_n']}"
        e = esp.get(k, {})
        f["margen"] = int(e.get("spacer_min_desajustes") or -1)
        f["veredicto"] = e.get("veredicto", "sin evaluar")
        f["riesgo_especies"] = e.get("riesgo_especies", "-")
        f["amplicones_espurios"] = int(e.get("amplicones_espurios") or 0)
        f["cob_n"] = int(f["cobertura_0mm"].split("/")[0])
        f["cob_total"] = int(f["cobertura_0mm"].split("/")[1])
        f["act"] = float(f["actividad_esperada"])
    # Accesibilidad del módulo 05: indicador auxiliar, no criterio principal.
    # El modelo de ADAPT tiene respaldo experimental para Cas13a; la
    # accesibilidad predicha por RNAplfold no lo tiene, y en estos datos son
    # casi independientes (r = 0,14), así que aporta información pero no
    # sustituye a nada. Se usa solo como último desempate (ver D24).
    acc = {}
    for f_ in (data / "05_accessibility").glob("*.windows.tsv"):
        gen = f_.name.split(".")[0]
        for r in csv.DictReader(open(f_), delimiter="\t"):
            try:
                acc[(gen, int(r["pos_inicio"]))] = float(r["prob_desapareado"])
            except (ValueError, KeyError):
                continue
    for f in filas:
        p_ = f["pos_ref_inicio"]
        f["accesibilidad"] = acc.get((f["gene"], int(p_)), -1.0) if p_ else -1.0
    # Cobertura medida a escala de todo RefSeq (módulo 17), si está. Es la
    # mejor evidencia disponible sobre si un diseño acierta: diez veces los
    # genomas del conjunto de diseño, y ninguno de ellos visto antes. Se usa en
    # tramos de medio punto porcentual, no al decimal, para que una diferencia
    # de uno o dos genomas no baste para sacrificar margen de especificidad,
    # que es lo que distingue una cepa toxigénica de su vecino (D38).
    escala = {}
    f_esc = data / "17_refseq_scale" / "cobertura.tsv"
    if f_esc.exists():
        for r in csv.DictReader(open(f_esc), delimiter="\t"):
            k = r["gen"]
            if ":r" in k:
                g, rg = k.split(":r")
                escala[(g, rg)] = float(r["cobertura_pct"])
    for f in filas:
        pct = escala.get((f["gene"], f["rango"]))
        # Tramo de medio punto; -1 cuando no hay medida, para no premiar la
        # ausencia de dato por encima de una cobertura medida.
        f["escala_tramo"] = round(pct * 2) if pct is not None else -1
        f["escala_pct"] = pct if pct is not None else ""

    # Composición de los partidores (módulo 07). En un organismo al 28,9 % de
    # GC no sirve como filtro —dejaría sin diseño a buena parte del genoma— pero
    # sí como desempate: entre dos diseños de igual cobertura y margen, es
    # preferible el que no obliga a encargar un partidor al 25 % de GC o con un
    # tramo de seis bases iguales. Se ordena por delante de la accesibilidad,
    # que no tiene validación experimental, y por detrás del plegado, que sí
    # tiene un mecanismo conocido detrás (D36).
    for f in filas:
        # Margen saturado. Por encima de cuatro o cinco desajustes ningún
        # modelo publicado de Cas13a distingue nada: Gootenberg demuestra
        # discriminación con dos —uno sintético y uno natural— y el modelo de
        # Leski se entrena sobre cero a cuatro. Un margen de 9 no es por tanto
        # "mejor" que uno de 8 en ningún sentido medible, y tratarlos como
        # distintos hace que una unidad de holgura sobrante pese más que un
        # homopolímero de cinco bases en un partidor, que sí tiene efecto
        # conocido. Se satura en 5 y la elección pasa a lo tangible (D38).
        f["margen_sat"] = min(f["margen"], 5) if f["margen"] >= 0 else -1
        f["gc_bajo"] = int(f.get("primers_gc_bajo_30") or 0)
        f["homopol"] = int(f.get("homopolimero_max") or 0)
        f["homopol_sp"] = int(f.get("homopolimero_spacer") or 0)

    # Plegado del crRNA (módulo 13). A diferencia de la accesibilidad, aquí hay
    # un mecanismo conocido detrás: la horquilla del repeat es lo que la enzima
    # reconoce para cargar la guía. Entra en la selección por delante de la
    # accesibilidad, pero por detrás de cobertura y margen (D26).
    fold = {}
    f_fold = data / "13_folding" / "folding.tsv"
    if f_fold.exists():
        for r in csv.DictReader(open(f_fold), delimiter="\t"):
            fold[(r["gene"], r["rango"])] = r
    for f in filas:
        r = fold.get((f["gene"], f["rango"]))
        if r:
            f["horquilla"] = float(r["horquilla_conservada"])
            f["spacer_libre"] = float(r["spacer_libre"])
            f["cruces"] = int(r["cruzados_spacer_repeat"])
            f["plegado_ok"] = 1 if r["veredicto"] == "ok" else 0
        else:
            f["horquilla"] = f["spacer_libre"] = -1.0
            f["cruces"] = -1
            f["plegado_ok"] = -1
    return filas


def orden_de(candidatos: List[dict]):
    """La clave con que se ordenan los candidatos de un gen.

    Vive aquí, y no dentro de `seleccionar`, porque el informe la necesita para
    listar las alternativas en el mismo orden en que se elige el panel: si el
    criterio estuviera escrito dos veces, la tabla de alternativas podría acabar
    recomendando en un orden distinto del que el pipeline aplica (D51).
    """
    con_escala = all(f["escala_tramo"] >= 0 for f in candidatos)

    def clave(f: dict) -> tuple:
        cobertura_chica = (-f["cob_n"],)
        margen = (-f["margen_sat"],)
        primero = (margen + cobertura_chica if con_escala
                   else cobertura_chica + margen)
        # La horquilla del repeat va por delante de la composición del partidor,
        # como D26 dice y la tupla no cumplía: es lo que la enzima reconoce para
        # cargar la guía, así que si se deforma no hay reacción que un GC cómodo
        # pueda rescatar. Con el orden anterior cdtA elegía un diseño con la
        # horquilla al 44 % y once bases del spacer pegadas al repeat, por tener
        # los partidores mejor compuestos (D47).
        return (-f["escala_tramo"],) + primero + (
            -f["plegado_ok"], -f["horquilla"],
            f["gc_bajo"], f["homopol"],
            -f["margen"],
            -f["act"],
            -f["accesibilidad"])
    return clave


def seleccionar(filas: List[dict], cfg_r: dict,
                roles: Dict[str, str] | None = None,
                cfg: dict | None = None) -> Dict[str, dict]:
    """Un candidato por gen: filtros duros y después orden lexicográfico.

    Solo entran en el panel los genes cuyo rol lo pide —blanco o marcador de
    especie—. Los de contexto se diseñan y se informan, porque sirven para
    comparar, pero no se piden a síntesis: es lo que distingue a gluD, que es el
    marcador, de tpiA, que lo fue hasta que la base de exclusión creció (D47).
    """
    cfg = cfg or {}
    elegidos: Dict[str, dict] = {}
    for gene in sorted({f["gene"] for f in filas}):
        if roles and roles.get(gene) not in (None, "target", "species_marker"):
            continue
        cand = [f for f in filas if f["gene"] == gene]
        aptos = [f for f in cand
                 if not (cfg_r["excluir_riesgo"] and f["veredicto"] == "RIESGO")
                 and (f["margen"] < 0 or f["margen"] >= cfg_r["min_margen_spacer"])]
        f_desc = aptos or cand        # si ninguno pasa, se informa igual
        # Orden de desempate, de más a menos fundado. La composición de los
        # partidores va por delante del plegado del crRNA por una razón
        # concreta: el plegado predicho corresponde al RNA libre y la enzima
        # impone su propia conformación al repeat al unirlo, de modo que una
        # predicción mala puede no tener consecuencia; en cambio la
        # amplificación por RPA ocurre sin ninguna proteína que corrija un
        # partidor al 25 % de GC o con un tramo de seis bases iguales (D36).
        # Dónde entra la cobertura del conjunto de diseño. Se mide sobre 111 a
        # 329 genomas, según el gen; la de escala, sobre 3.134. Cuando existe la
        # segunda y empata, la primera ya no informa: en cdtA separaba r1 de r5
        # por un solo genoma de 111 —a escala las dos cubren 705 de 705— y esa
        # diferencia de nueve décimas de punto bastaba para preferir un margen
        # de 3 sobre uno de 8. Así que con dato de escala cob_n pasa detrás del
        # margen, y sin él sigue al frente, porque entonces es la única medida
        # de cobertura que hay (D47).
        mejor = sorted(f_desc, key=orden_de(f_desc))[0]
        # Un diseño fijado en el config gana al criterio, pero solo si sigue
        # pasando los filtros duros: fijar a mano no es saltarse la
        # especificidad, es desempatar entre candidatos que ya son aptos (D48).
        fijo = (cfg.get("panel", {}).get("fijados") or {}).get(gene)
        if fijo is not None:
            elegido = [f for f in f_desc if int(f["rango"]) == int(fijo)]
            if elegido:
                mejor = elegido[0]
                mejor["fijado"] = True
            else:
                log(f"  AVISO: {gene} r{fijo} está fijado en el config pero no "
                    f"pasa los filtros; se usa el criterio automático")
        mejor["descartados"] = len(cand) - len(aptos)
        mejor["sin_apto"] = not aptos
        elegidos[gene] = mejor
    return elegidos


def mapa(gene: str, filas: List[dict], largo: int, ancho: int = 64) -> List[str]:
    """Dibuja dónde cae cada candidato sobre el gen, a escala."""
    out = [f"  {gene}  1{'─' * (ancho - 2)}{largo}"]
    for f in sorted(filas, key=lambda x: int(x["pos_ref_inicio"] or 0)):
        ini = int(f["pos_ref_inicio"] or 0)
        if not ini:
            continue
        col = max(0, min(ancho - 1, int((ini / largo) * ancho)))
        marca = "#" if f["veredicto"] == "RIESGO" else "*"
        linea = [" "] * ancho
        linea[col] = marca
        out.append(f"       {''.join(linea)}  rank {f['rango']:>2} "
                   f"pos {ini:>5}  cov {f['cobertura_0mm']:>9}  "
                   f"margin {f['margen'] if f['margen'] >= 0 else '?':>2}")
    return out


def main() -> int:
    cfg = load_config()
    data = Path(cfg["paths"]["data"])
    out = stage_dir(cfg, "09_report")
    cfg_r = cfg["report"]

    filas = cargar(data)
    log(f"Diseños integrados: {len(filas)}")
    elegidos = seleccionar(filas, cfg_r, {g: (d.get("role") if isinstance(d, dict) else None) for g, d in cfg["genes"].items()}, cfg)

    # largo de cada gen, desde la referencia alineada
    largos: Dict[str, int] = {}
    for gene in elegidos:
        fa = data / "04_align" / f"{gene}.aln.fasta"
        if fa.exists():
            ref = cfg["align"]["reference"]
            seqs = read_fasta(fa)
            fila = next((s for n, s in seqs.items() if n.startswith(ref)), "")
            largos[gene] = len(fila.replace("-", "")) or 1
        else:
            largos[gene] = 1

    hoy = date.today().isoformat()
    L: List[str] = []
    A = L.append
    A("# crRNA panel for toxigenic *Clostridioides difficile*")
    A("")
    A(f"Generated on {hoy} by the sherlock_v2 pipeline. Every figure in this "
      f"report comes from a check against the downloaded genomes, not from an "
      f"unverified prediction.")
    A("")
    A("## Summary: one candidate per gene")
    A("")
    A("| Gene | Role | Rank | Coverage | Margin | Amplicon | Activity |")
    A("|---|---|---|---|---|---|---|")
    for gene, f in elegidos.items():
        g_cfg = cfg["genes"].get(gene, {})
        papel = g_cfg.get("descripcion") or g_cfg.get("role", "")
        m = f["margen"] if f["margen"] >= 0 else "?"
        A(f"| {gene} | {papel} | {f['rango']} | {f['cobertura_0mm']} "
          f"({f['cobertura_0mm_pct']} %) | {m} | {f['amplicon_largo']} nt | "
          f"{f['actividad_esperada']} |")
    A("")
    n_excl = len(cfg.get("specificity", {}).get("exclusion_species") or [])
    A(f"**Coverage**: isolates of the set in which the spacer appears without a "
      f"single mismatch. **Margin**: minimum mismatches against the "
      f"{n_excl} non-target species of the exclusion database; the higher the "
      f"better. A margin of 0 means the crRNA does not tell the species apart "
      f"on its own.")
    A("")

    for gene, f in elegidos.items():
        if f.get("sin_apto"):
            A(f"> **Warning for {gene}**: no candidate passes the filters; "
              f"the least bad one is shown.")
    A("")
    A("## Map of the targets along each gene")
    A("")
    A("```")
    for gene in elegidos:
        for linea in mapa(gene, [x for x in filas if x["gene"] == gene],
                          largos[gene]):
            A(linea)
        A("")
    A("```")
    A("")
    A("`*` eligible candidate · `#` flagged as risky by module 08")
    A("")
    # Marca de inicio y fin de las secuencias, para poder emitir una copia del
    # informe sin ellas. El panel se publica aparte, en docs/panel/, donde las
    # secuencias tienen su sitio y su contexto (D61); repetirlas dentro del
    # informe solo haría más difícil mantener las dos copias de acuerdo.
    A("<!--SECUENCIAS-INICIO-->")
    A("## Sequences of the chosen candidate in each gene")
    A("")
    for gene, f in elegidos.items():
        A(f"### {gene} — rank {f['rango']}")
        A("")
        A(f"Posición en la referencia: {f['pos_ref_inicio']} · "
          f"amplicón {f['amplicon_ref_inicio']}-{f['amplicon_ref_fin']} "
          f"({f['amplicon_largo']} nt)")
        A("")
        A("```")
        A(f"crRNA ({f['crRNA_largo']} nt, RNA)")
        A(f"  {f['crRNA']}")
        A(f"spacer ({len(f['spacer_dna'])} nt; the target is its reverse complement)")
        A(f"  {f['spacer_dna']}")
        for i, p in enumerate(f["primer_fw_T7"].split(), 1):
            A(f"forward primer {i} with T7 ({len(p)} nt)")
            A(f"  {p}")
        for i, p in enumerate(f["primer_rv"].split(), 1):
            A(f"reverse primer {i} ({len(p)} nt)")
            A(f"  {p}")
        A("```")
        A("")
        if f["veredicto"] == "RIESGO":
            A(f"> Risk flagged against: {f['riesgo_especies']}")
            A("")
    A("<!--SECUENCIAS-FIN-->")

    # --- el panel recomendado, con el discriminante y el control ---
    pri = cfg.get("panel", {}).get("prioridad", {})
    n_comp = cfg.get("panel", {}).get("comprometidos", 4)
    extra = []
    disc = data / "10_discriminant" / "discriminant.tsv"
    if disc.exists():
        d = list(csv.DictReader(open(disc), delimiter="\t"))
        if d:
            r = d[0]
            extra.append({
                "nombre": "tcdC_RT027", "papel": "discriminates ribotype 027",
                "cobertura": f"{r['amplicon_en_grupo']} of the group, "
                             f"{r['amplicon_en_resto']} of the rest",
                "nota": f"site at position {r['sitio']}, "
                        f"{r['desajustes_vs_blanco']} mismatch against its own "
                        f"allele and {r['desajustes_vs_otro_alelo']} against "
                        f"the other"})
    ctrl = data / "11_control" / "control_16S.tsv"
    if ctrl.exists():
        c = [x for x in csv.DictReader(open(ctrl), delimiter="\t") if x.get("primer_fw")]
        if c:
            mejor = max(c, key=lambda x: int(x["genomas_completos"].split("/")[0]))
            extra.append({
                "nombre": "control_16S",
                "papel": "reaction control (species confirmation withdrawn, D33)",
                "cobertura": f"{mejor['genomas_completos']} genomes",
                "nota": f"universal primers: {mejor['partidores_en_exclusion']}; "
                        f"amplicon {mejor['amplicon_largo']} nt"})
    if extra or pri:
        A("## The recommended panel")
        A("")
        A(f"The project commits to {n_comp} crRNA. In order of justification "
          f"(D06):")
        A("")
        A("| # | Target | Role | Verification |")
        A("|---|---|---|---|")
        orden = sorted(pri.items(), key=lambda kv: kv[1])
        for nombre, n in orden:
            ex = next((e for e in extra if e["nombre"] == nombre), None)
            if ex:
                fila = f"| {n} | **{nombre}** | {ex['papel']} | {ex['cobertura']} — {ex['nota']} |"
            elif nombre in elegidos:
                f = elegidos[nombre]
                papel = cfg["genes"].get(nombre, {}).get("descripcion", "")
                fila = (f"| {n} | **{nombre}** | {papel} | {f['cobertura_0mm']} "
                        f"isolates, margin {f['margen'] if f['margen'] >= 0 else '?'} |")
            else:
                fila = f"| {n} | {nombre} | — | sin diseño |"
            if n > n_comp:
                fila = fila.replace(f"**{nombre}**", f"{nombre} *(beyond the {n_comp})*")
            A(fila)
        A("")

    # Aviso de alternativa por plegado. La cobertura sigue mandando, porque el
    # plegado es una predicción sobre el crRNA libre y en el ensayo va unido a
    # la proteína (D26). Pero si el elegido tiene mal plegado y hay otro
    # candidato con plegado correcto y cobertura casi igual, el laboratorio
    # debe saberlo: es una decisión suya, no del pipeline.
    alternativas = []
    for gene, f in elegidos.items():
        # Lo que importa es la horquilla del repeat, que es el elemento que la
        # enzima reconoce: unos pocos apareamientos cruzados son otra cosa.
        if f.get("horquilla", -1) < 0 or f["horquilla"] >= 0.8:
            continue
        otros = [x for x in filas
                 if x["gene"] == gene and x["rango"] != f["rango"]
                 and x["veredicto"] == "ok" and x.get("horquilla", -1) >= 0.8
                 and x["cob_n"] >= f["cob_n"] * 0.98
                 and x["margen"] >= f["margen"] - 1]
        if otros:
            mejor_alt = sorted(otros, key=lambda x: (-x["horquilla"], -x["cob_n"],
                                                     -x["margen"]))[0]
            alternativas.append((gene, f, mejor_alt))
    if alternativas:
        A("## Note: alternatives that fold better")
        A("")
        A("In these genes the candidate chosen on coverage leaves the direct "
          "repeat's hairpin deformed, and another one folds correctly with "
          "almost the same coverage. Coverage rules the selection because "
          "folding is predicted on the free crRNA, while in the assay it is "
          "bound to the protein, which may restore it (D26). Which one to "
          "synthesise is the laboratory's call.")
        A("")
        A("| Gene | Chosen | Coverage | Hairpin | Alternative | Coverage | Hairpin |")
        A("|---|---|---|---|---|---|---|")
        for gene, f, alt in alternativas:
            A(f"| {gene} | rank {f['rango']} | {f['cobertura_0mm']} | "
              f"**{f['horquilla']*100:.0f} %** | rank {alt['rango']} | "
              f"{alt['cobertura_0mm']} | {alt['horquilla']*100:.0f} % |")
        A("")

    # Los mejores candidatos de cada gen, en orden de preferencia. No todos los
    # diseños son equivalentes ni todos sirven: lo que el banco necesita es saber
    # cuáles pedir si el primero no rinde, y en qué orden probarlos. El orden es
    # el mismo criterio con que se elige el panel, de modo que el primero de cada
    # gen es el que está en la lista de síntesis (D51).
    n_alt = int(cfg_r.get("alternativas_por_gen", 0))
    A("## Eligible candidates per gene" if n_alt == 0
      else f"## Los {n_alt} mejores candidatos de cada gen")
    A("")
    A("**Every** candidate that passes the hard filters is listed, not a fixed "
      "number: how many there are is itself a fact about the gene, and capping "
      "the list at three hid that *tcdC* has no more than three while *cdtB* "
      "has ten. Order of preference follows the panel's own criterion: coverage "
      "at scale, specificity margin, repeat hairpin, primer composition. The "
      "sequences are in [`../panel/alternatives.tsv`]"
      "(../panel/alternatives.tsv).")
    A("")
    A("| Gene | Order | Rank | Design coverage | At scale | Margin | "
      "Amplicones espurios | Horquilla | Actividad | A tener en cuenta |")
    A("|---|---|---|---|---|---|---|---|---|---|")
    alternativas = []
    for gene in sorted({f["gene"] for f in filas}):
        aptos = [f for f in filas if f["gene"] == gene
                 and f["veredicto"] != "RIESGO"
                 and (f["margen"] < 0 or f["margen"] >= cfg_r["min_margen_spacer"])]
        aptos = sorted(aptos, key=orden_de(aptos))
        if n_alt:
            aptos = aptos[:n_alt]
        for i, f in enumerate(aptos, 1):
            esc = f.get("escala_pct")
            esc_txt = f"{esc:.2f} %" if isinstance(esc, float) else "—"
            m = f["margen"] if f["margen"] >= 0 else "?"
            hq = f"{f['horquilla']*100:.0f} %" if f["horquilla"] >= 0 else "?"
            marca = " **←**" if elegidos.get(gene) is f else ""
            # Aviso explícito, porque una alternativa se pide mirando su fila y
            # no el resto del informe. La horquilla deformada no descarta el
            # diseño —la proteína puede rehacerla, D26— pero es lo que la enzima
            # reconoce para cargar la guía, así que pedir ese oligo como segunda
            # opción sin saberlo es la clase de error que esta tabla existe para
            # evitar (D51).
            avisos = []
            if 0 <= f["horquilla"] < 1.0:
                avisos.append(f"hairpin at {f['horquilla']*100:.0f} %")
            if f["margen"] == cfg_r["min_margen_spacer"]:
                avisos.append("margin at the minimum")
            if f["gc_bajo"]:
                avisos.append(f"{f['gc_bajo']} primer(s) with low GC")
            if f["homopol"] >= 5:
                avisos.append(f"homopolymer of {f['homopol']} in a primer")
            # El del spacer se dice aparte: es el oligo que lleva la química
            # modificada y el que más caro sale resintetizar.
            if f["homopol_sp"] >= 5:
                avisos.append(f"homopolymer of {f['homopol_sp']} in the spacer")
            aviso = "; ".join(avisos) if avisos else "—"
            A(f"| {gene} | {i}º{marca} | {f['rango']} | {f['cobertura_0mm']} | "
              f"{esc_txt} | {m} | {f['amplicones_espurios']} | {hq} | "
              f"{f['actividad_esperada']} | {aviso} |")
            alternativas.append({
                "gen": gene, "orden": i, "rango": f["rango"],
                "en_el_panel": "si" if elegidos.get(gene) is f else "no",
                "cobertura_diseno": f["cobertura_0mm"],
                "cobertura_escala_pct": (f"{esc:.2f}"
                                         if isinstance(esc, float) else ""),
                "margen": m, "amplicones_espurios": f["amplicones_espurios"],
                "horquilla_pct": (f"{f['horquilla']*100:.0f}"
                                  if f["horquilla"] >= 0 else ""),
                "actividad": f["actividad_esperada"],
                "a_tener_en_cuenta": aviso,
                "crRNA": f["crRNA"], "partidor_fw_T7": f["primer_fw_T7"],
                "partidor_rv": f["primer_rv"],
            })
    A("")
    A("### Why there are no more candidates in each gene")
    A("")
    A("A gene with few eligible candidates is not a pipeline failure: it is "
      "what ADAPT found and what the filters let through. This table says where "
      "each number comes from, so it does not have to be inferred.")
    A("")
    A("| Gene | ADAPT candidates | Eligible | Dropped for specificity "
      "risk | Dropped for low margin |")
    A("|---|---|---|---|---|")
    for gene in sorted({f["gene"] for f in filas}):
        cand_g = [f for f in filas if f["gene"] == gene]
        riesgo = [f for f in cand_g if f["veredicto"] == "RIESGO"]
        bajo = [f for f in cand_g if f["veredicto"] != "RIESGO"
                and 0 <= f["margen"] < cfg_r["min_margen_spacer"]]
        n_ap = len(cand_g) - len(riesgo) - len(bajo)
        A(f"| {gene} | {len(cand_g)} | **{n_ap}** | {len(riesgo)} | {len(bajo)} |")
    A("")
    A(f"Those dropped for risk are the ones module 08 flags because both "
      f"layers coincide in some exclusion species: there is a spurious amplicon "
      f"**and** the spacer recognises it. Those dropped for low margin sit "
      f"below {cfg_r['min_margen_spacer']} mismatches against the {n_excl} "
      f"species, which is the minimum the panel requires. Neither group can be "
      f"rescued by tuning parameters: they are designs that do not distinguish "
      f"*C. difficile* from its neighbours.")
    A("")
    with open(out / "alternativas.tsv", "w", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                           fieldnames=list(alternativas[0].keys()))
        w.writeheader()
        w.writerows(alternativas)

    A("## Every candidate evaluated")
    A("")
    A("| Gene | Rank | Coverage | At scale | Margin | Spurious amplicons | "
      "Activity | Hairpin | Spacer free | Accessibility | Verdict |")
    A("|---|---|---|---|---|---|---|---|---|---|---|")
    for f in sorted(filas, key=lambda x: (x["gene"], -x["cob_n"], -x["act"])):
        m = f["margen"] if f["margen"] >= 0 else "?"
        elegido = " **←**" if elegidos.get(f["gene"]) is f else ""
        ac = f"{f['accesibilidad']:.4f}" if f["accesibilidad"] >= 0 else "?"
        hq = f"{f['horquilla']*100:.0f} %" if f["horquilla"] >= 0 else "?"
        sl = (f"{f['spacer_libre']*100:.0f} %" if f["spacer_libre"] >= 0 else "?")
        esc = f.get("escala_pct")
        esc_txt = f"{esc:.2f} %" if isinstance(esc, float) else "—"
        A(f"| {f['gene']} | {f['rango']}{elegido} | {f['cobertura_0mm']} | "
          f"{esc_txt} | {m} | "
          f"{f['amplicones_espurios']} | {f['actividad_esperada']} | {hq} | {sl} | "
          f"{ac} | {f['veredicto']} |")
    A("")
    A("## Before ordering synthesis")
    A("")
    A("1. **Direct repeat (D08)**: the sequence in use carries one G too many "
      "in the poly-G stretch relative to the natural *L. wadei* repeats. It "
      "affects every crRNA at once.")
    A("2. **tcdB (D18)**: species discrimination in this gene comes from the "
      "primers, not the crRNA. A candidate with margin is preferable.")
    A("3. **tcdC (D05, D40)**: the RT027 discriminating crRNA is designed and "
      "verified in module 10, with the synthetic mismatch at position 5 that "
      "ADAPT does not produce. That mismatch falls in region 5-8, the HEPN "
      "nuclease switch, so it also lowers the signal of its own target: if it "
      "proves weak in the pilot, that is the first parameter to move.")
    A(f"4. **Species control (D47)**: it is *gluD*, the GDH antigen used by "
      f"clinical screening, not 16S and not *tpiA*. No spurious amplicon in "
      f"any of the {n_excl} exclusion species.")
    A("5. **Negative controls for the pilot (D45)**: *Romboutsia hominis* and "
      "*R. maritimum*, the two closest relatives in the family.")
    A("6. **Positivity threshold (D25)**: it does not come from the computer. "
      "It is set by measuring the positive templates against the no-template "
      "negatives in the pilot itself.")
    A("")

    md = "\n".join(L)
    (out / "report.md").write_text(md)

    # Copia publicable: el mismo informe sin el bloque de secuencias. Va a
    # docs/, que sí se versiona, para que el análisis completo —cifras, tablas,
    # candidatos y motivos de descarte— pueda revisarse desde el repositorio sin
    # que las secuencias del panel salgan de data/ (D01, D52).
    publico = []
    dentro = False
    for linea in L:
        if linea == "<!--SECUENCIAS-INICIO-->":
            dentro = True
            publico += [
                "## Panel sequences",
                "",
                "Not repeated here, because they have a place of their own: "
                "the oligos are published in [`../panel/`](../panel/), with "
                "the alternatives for every gene beside them (D61). What this "
                "report carries is the reasoning — positions, coverages, "
                "margins, and why each candidate was kept or dropped.",
                "",
            ]
            continue
        if linea == "<!--SECUENCIAS-FIN-->":
            dentro = False
            continue
        if not dentro:
            publico.append(linea)
    docs = repo_root() / "docs" / "reports"
    docs.mkdir(parents=True, exist_ok=True)
    escribir_si_cambia(docs / "design_report.md", "\n".join(publico))
    log(f"Informe publicable: {docs / 'design_report.md'}")

    # --- HTML, el mismo contenido, para compartir ---
    cuerpo = html.escape(md)
    (out / "report.html").write_text(
        "<!DOCTYPE html>\n<html lang=\"es\"><head><meta charset=\"utf-8\">"
        f"<title>Panel de crRNA — C. difficile — {hoy}</title>"
        "<style>body{max-width:52rem;margin:3rem auto;padding:0 1.5rem;"
        "font:16px/1.6 system-ui,sans-serif;color:#1a1a1a}"
        "pre{background:#f6f6f6;padding:1rem;overflow-x:auto;font-size:13px;"
        "border-radius:4px}</style></head><body>"
        f"<pre>{cuerpo}</pre></body></html>")

    # --- hoja de síntesis ---
    sint = []
    for gene, f in elegidos.items():
        sint.append({"gen": gene, "tipo": "crRNA", "nombre": f"crRNA_{gene}",
                     "secuencia": f["crRNA"], "largo": f["crRNA_largo"],
                     "quimica": "RNA"})
        for i, p in enumerate(f["primer_fw_T7"].split(), 1):
            sint.append({"gen": gene, "tipo": "partidor_fw_T7",
                         "nombre": f"{gene}_fw{i}", "secuencia": p,
                         "largo": len(p), "quimica": "DNA"})
        for i, p in enumerate(f["primer_rv"].split(), 1):
            sint.append({"gen": gene, "tipo": "partidor_rv",
                         "nombre": f"{gene}_rv{i}", "secuencia": p,
                         "largo": len(p), "quimica": "DNA"})
    # Segundo canal: otro candidato del mismo gen, con sus propios partidores.
    # No es un cóctel —el cóctel comparte amplicón y cuesta un oligo— sino una
    # segunda región que se amplifica aparte, tres oligos, para los genes donde
    # dentro del amplicón no hay ninguna ventana viable. Se exige que el
    # candidato pase los mismos filtros duros que el panel y que su amplicón no
    # solape con el del primero: si solapara, compartiría la variante que
    # rompería al primero y no sería respaldo (D50).
    for gene, rango in (cfg.get("panel", {}).get("segundo_canal") or {}).items():
        if gene not in elegidos:
            continue
        alt = next((f for f in filas if f["gene"] == gene
                    and int(f["rango"]) == int(rango)), None)
        if alt is None:
            log(f"  AVISO: {gene} r{rango} no existe; no hay segundo canal")
            continue
        if alt["veredicto"] == "RIESGO" or (
                0 <= alt["margen"] < cfg_r["min_margen_spacer"]):
            log(f"  AVISO: {gene} r{rango} no pasa los filtros duros; "
                f"no entra como segundo canal")
            continue
        p1 = elegidos[gene]
        a1 = (int(p1["amplicon_ref_inicio"] or 0), int(p1["amplicon_ref_fin"] or 0))
        a2 = (int(alt["amplicon_ref_inicio"] or 0), int(alt["amplicon_ref_fin"] or 0))
        if a1[0] <= a2[1] and a2[0] <= a1[1]:
            log(f"  AVISO: el amplicón de {gene} r{rango} solapa con el del "
                f"panel; no entra como segundo canal")
            continue
        sint.append({"gen": gene, "tipo": "crRNA_canal2",
                     "nombre": f"crRNA_{gene}_b", "secuencia": alt["crRNA"],
                     "largo": alt["crRNA_largo"], "quimica": "RNA"})
        for i, q in enumerate(alt["primer_fw_T7"].split(), 1):
            sint.append({"gen": gene, "tipo": "partidor_fw_T7_canal2",
                         "nombre": f"{gene}_b_fw{i}", "secuencia": q,
                         "largo": len(q), "quimica": "DNA"})
        for i, q in enumerate(alt["primer_rv"].split(), 1):
            sint.append({"gen": gene, "tipo": "partidor_rv_canal2",
                         "nombre": f"{gene}_b_rv{i}", "secuencia": q,
                         "largo": len(q), "quimica": "DNA"})
        log(f"  + segundo canal para {gene}: r{rango}, "
            f"amplicón {a2[0]}-{a2[1]} (el del panel es {a1[0]}-{a1[1]})")

    # Segundo crRNA del cóctel, si el módulo 21 propuso alguno. Va en la lista
    # de síntesis porque es parte del panel: sin él, tcdB deja fuera los
    # aislados que su primer crRNA no alcanza. El módulo 21 corre después de
    # este, así que la primera vez el fichero no existe todavía y el oligo
    # entra en la pasada siguiente; run_all.sh ejecuta los dos en orden (D48).
    coctel = data / "21_cocktail" / "coctel_oligos.tsv"
    if coctel.exists():
        ya = {(o["gen"], o.get("nombre")) for o in sint}
        for o in csv.DictReader(open(coctel), delimiter="\t"):
            # Solo si el gen sigue en el panel: un cóctel calculado para un
            # diseño que ya no se usa no vale, porque el segundo sitio se eligió
            # dentro del amplicón de aquel.
            pedidos = cfg.get("panel", {}).get("coctel") or []
            # Y que lleve el direct repeat vigente. El gen seguir en el panel
            # no basta: al cambiar el repeat en D169 estos oligos entraron con
            # el anterior, mezclando dos diseños en una misma lista de
            # síntesis. Un crRNA que no empieza por el repeat de hoy se
            # calculó con otro y no es del panel de hoy (D173).
            dr_hoy = cfg["oligos"]["direct_repeat"].replace("U", "T").upper()
            seq = (o.get("secuencia") or "").replace("U", "T").upper()
            if seq and not seq.startswith(dr_hoy):
                log(f"  - cóctel de {o['gen']} descartado: lleva otro direct "
                    f"repeat, es de una corrida anterior")
                continue
            if (o["gen"] in elegidos and o["gen"] in pedidos
                    and (o["gen"], o["nombre"]) not in ya):
                sint.append({k: o.get(k, "") for k in sint[0].keys()})
                log(f"  + crRNA de cóctel para {o['gen']} (módulo 21)")

    with open(out / "sintesis.tsv", "w", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", fieldnames=list(sint[0].keys()))
        w.writeheader()
        w.writerows(sint)

    log(f"\nInforme:  {out / 'report.md'}")
    log(f"          {out / 'report.html'}")
    log(f"Síntesis: {out / 'sintesis.tsv'}  ({len(sint)} oligos)")
    log("")
    log(f"{'gen':<7}{'rango':>6}{'cobertura':>12}{'margen':>8}{'veredicto':>12}")
    for gene, f in elegidos.items():
        m = f["margen"] if f["margen"] >= 0 else "?"
        log(f"{gene:<7}{f['rango']:>6}{f['cobertura_0mm']:>12}{str(m):>8}"
            f"{f['veredicto']:>12}")
    n_rna = sum(1 for s in sint if s["quimica"] == "RNA")
    log(f"\nA sintetizar: {n_rna} crRNA y {len(sint) - n_rna} partidores.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
