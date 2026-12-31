#!/usr/bin/env python3
"""Publica el panel: los oligos, en el repositorio, para que se puedan usar.

Hasta D61 este repositorio no publicaba ninguna secuencia: llevaba el código, las
decisiones y las cifras, y los oligos se quedaban en `data/`, que no se versiona.
El equipo decidió publicarlos, de modo que este módulo los escribe en
`docs/panel/`, que sí se versiona, en dos formas: un TSV para pedirlos a síntesis
y un documento legible con lo que hace falta saber de cada uno.

Lo que se publica es el **diseño**: los oligos del panel y los candidatos
alternativos de cada gen. Los genomas descargados y los ficheros intermedios
siguen fuera, porque ocupan gigabytes y se reconstruyen ejecutando el pipeline.

    python workflow/28_publish_panel.py [--config RUTA]
"""
from __future__ import annotations

import argparse
import csv
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import leer_tsv as leer, load_config, log, repo_root, revcomp, stage_dir  # noqa: E402

ORDEN = {"crRNA": 0, "crRNA_canal2": 1, "crrna_coctel": 2,
         "partidor_fw_T7": 3, "partidor_fw_T7_canal2": 4,
         "partidor_rv": 5, "partidor_rv_canal2": 6}
QUE_ES = {
    "crRNA": "guide RNA: direct repeat + 28 nt spacer",
    "crRNA_canal2": "guide RNA of the gene's second channel",
    "crrna_coctel": "second guide RNA of the channel, same amplicon",
    "partidor_fw_T7": "forward primer, carries the T7 promoter",
    "partidor_fw_T7_canal2": "forward primer of the second channel, with T7",
    "partidor_rv": "reverse primer",
    "partidor_rv_canal2": "reverse primer of the second channel",
}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=None)
    args = ap.parse_args()
    cfg = load_config(args.config)
    data = stage_dir(cfg, "")

    sint = leer(data / "09_report" / "sintesis.tsv")
    if not sint:
        log("no hay panel que publicar: ejecuta antes el módulo 09")
        log("no se toca docs/panel/")
        return 0
    # El control interno de 16S, que el proyecto compromete y que no llegaba al
    # catálogo: el módulo 11 lo diseña entero —spacer, los dos partidores y un
    # amplicón de 92 nt presente en 320/320 genomas— y el módulo 15 lo validó
    # contra 27.657 secuencias de cepas tipo, pero nadie lo añadió a la lista de
    # síntesis. Sin él, un negativo en matriz fecal no se distingue de una
    # reacción que falló (D147, D148).
    ctrl = leer(data / "11_control" / "control_16S.tsv")
    if ctrl:
        c = ctrl[0]
        t7 = cfg["oligos"]["t7_promoter"].upper()
        dr_rna = cfg["oligos"]["direct_repeat"].upper()
        sp = (c.get("spacer") or "").upper()
        fw, rv = (c.get("primer_fw") or ""), (c.get("primer_rv") or "")
        if sp and fw and rv:
            ya = {r.get("nombre") for r in sint}
            nuevos = [
                ("control_16S", "crRNA", "crRNA_16S",
                 dr_rna + sp.replace("T", "U"), "RNA"),
                ("control_16S", "primer_fw", "16S_fw1", t7 + fw.upper(), "DNA"),
                ("control_16S", "primer_rv", "16S_rv1", rv.upper(), "DNA"),
            ]
            for gen, tipo, nombre, seq, quim in nuevos:
                if nombre in ya:
                    continue
                sint.append({"gen": gen, "tipo": tipo, "nombre": nombre,
                             "secuencia": seq, "largo": str(len(seq)),
                             "quimica": quim})
            log(f"  + control interno de 16S (posición {c.get('pos_en_16S')}, "
                f"{c.get('genomas_completos')} genomas completos)")

    alt = leer(data / "09_report" / "alternativas.tsv")
    mol = leer(data / "12_controls" / "controles.tsv")
    disc = leer(data / "10_discriminant" / "discriminant.tsv")
    cep = leer(data / "24_strain_metadata" / "cepas.tsv")
    esc = {r["gen"]: r for r in leer(data / "17_refseq_scale" / "cobertura.tsv")
           if ":" not in r["gen"]}

    out = repo_root() / "docs" / "panel"
    out.mkdir(parents=True, exist_ok=True)

    # El veredicto del módulo 13 por crRNA. Va en esta tabla y no solo en la de
    # alternativas porque esta es la que se usa para encargar: dos canales del
    # panel llevan aviso de plegamiento, y quien pide los oligos no tenía cómo
    # saberlo (D114).
    # La síntesis no lleva el rango, solo gen y secuencia, así que el enlace va
    # por el spacer: del crRNA al diseño del módulo 07, y de ahí al veredicto
    # del 13. Emparejar por (gen, rango) devolvía siempre vacío, y una columna
    # vacía es peor que ninguna porque parece una respuesta (D114).
    dr_dna = cfg["oligos"]["direct_repeat"].replace("U", "T").upper()
    fold = {}
    for r in leer(data / "13_folding" / "folding.tsv"):
        g = r.get("gene") or r.get("gen")
        if g:
            fold[(g, str(r.get("rango", "")))] = (
                r.get("veredicto", ""), r.get("avisos", ""))
    diseno = {}
    for r in leer(data / "07_oligos" / "oligos.tsv"):
        sp = (r.get("spacer_dna") or "").upper()
        if sp:
            diseno[sp] = (r.get("gene", ""), str(r.get("rango", "")))

    def aviso_de(r: dict) -> str:
        if "crRNA" not in r.get("tipo", ""):
            return ""
        seq = r.get("secuencia", "").upper().replace("U", "T")
        spacer = seq[len(dr_dna):] if seq.startswith(dr_dna) else seq
        clave = diseno.get(spacer)
        if not clave:
            return ""
        v, m = fold.get(clave, ("", ""))
        return (m or v) if v and v != "ok" else ""

    # Lo que el 41 y el 42 encontraron, no solo que se hayan corrido. Comprobar
    # que el fichero existe no sirve de nada si su contenido dice que una sonda
    # no debe sintetizarse: quien encarga los oligos lee este TSV, así que el
    # veredicto va en la fila de esa sonda (D142).
    def no_sintetizar() -> dict:
        """Veredictos del 41 y el 42, indexados por la SECUENCIA del sitio.

        Antes se indexaban por (gen, es_cóctel), leyendo "cóctel" del nombre de la
        sonda por un lado y del nombre del oligo por otro. En la máquina del
        proyecto el cóctel de cdtB no lleva gen=cdtB, así que la clave no casaba
        y el oligo quedaba sin marcar en silencio. La secuencia del sitio es la
        misma a los dos lados por construcción (D145).
        """
        malas = {}
        f41 = data / "41_site_paralogs" / "paralogos_de_sitio.tsv"
        if f41.is_file():
            for r41 in leer(f41):
                if (r41.get("parece_paralogo") or "").strip() == "si":
                    sq = (r41.get("secuencia") or "").upper()
                    if not sq:
                        continue
                    malas[sq] = (
                        f"NO SINTETIZAR: en el {r41.get('sonda_pct')} % de las "
                        f"cepas frente al {r41.get('gen_pct')} % del gen, "
                        "tiene un homólogo fuera del locus (D132)")
        f42 = data / "42_annotated_pseudogenes" / "pseudogenes_anotados.tsv"
        if f42.is_file():
            for r42 in leer(f42):
                if (r42.get("clase") or "").startswith("OTRO"):
                    sq = (r42.get("secuencia") or "").upper()
                    if not sq:
                        continue
                    malas.setdefault(sq, (
                        f"NO SINTETIZAR: cae en el pseudogén "
                        f"{r42.get('locus_tag')} ({r42.get('product')})"))
        return malas

    malas = no_sintetizar()

    def veredicto_de(r: dict) -> str:
        """El sitio del crRNA es el complemento reverso de su spacer.

        Sin filtrar por `tipo`: los crRNA de cóctel no llevan "crRNA" en ese
        campo, así que el filtro descartaba las cinco filas que había que juzgar
        y el diagnóstico listaba seis de once (D146). Si la secuencia casa con un
        sitio marcado, da igual cómo esté clasificada la fila.
        """
        seq = r.get("secuencia", "").upper().replace("U", "T")
        spacer = seq[len(dr_dna):] if seq.startswith(dr_dna) else seq
        return malas.get(revcomp(spacer), "") or malas.get(spacer, "")

    # El control interno de 16S, que el proyecto financiado compromete y que el
    # módulo 11 diseña pero nadie llevaba al pedido: estaba solo en
    # templates.tsv, como molde positivo, de modo que el oligo que distingue un
    # negativo verdadero de una reacción fallida no se habría sintetizado (D147).
    f16 = data / "11_control" / "control_16S.tsv"
    if f16.is_file():
        c16 = leer(f16)
        if c16:
            c = c16[0]
            t7 = cfg["oligos"].get("t7_promoter", "")
            dr_rna = cfg["oligos"]["direct_repeat"].upper()
            sp = (c.get("spacer") or "").upper().replace("T", "U")
            trio = [
                ("crRNA", "crRNA_16S", dr_rna + sp, "RNA"),
                ("partidor_fw_T7", "16S_fw1",
                 t7 + (c.get("primer_fw") or ""), "DNA"),
                ("partidor_rv", "16S_rv1", c.get("primer_rv") or "", "DNA"),
            ]
            ya = {r.get("nombre") for r in sint}
            for tipo, nombre, seq, quim in trio:
                if nombre in ya or not seq:
                    continue
                sint.append({"gen": "16S", "tipo": tipo, "nombre": nombre,
                             "secuencia": seq, "largo": str(len(seq)),
                             "quimica": quim})

    # --- el TSV, para pedir a síntesis ---
    filas = sorted(sint, key=lambda r: (r["gen"], ORDEN.get(r["tipo"], 9)))
    for r in filas:
        r["plegamiento"] = aviso_de(r)
        r["veredicto"] = veredicto_de(r)
    campos = ["gen", "tipo", "nombre", "secuencia", "largo", "quimica",
              "plegamiento", "veredicto"]
    with open(out / "oligos.tsv", "w", newline="") as fh:
        w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                           fieldnames=campos)
        w.writeheader()
        w.writerows([{k: r.get(k, "") for k in campos} for r in filas])

    # --- el documento legible ---
    L: list = []
    A = L.append
    A("# The panel")
    A("")
    A(f"*{cfg['organism']['name']}* · {len(sint)} oligos · published "
      f"{date.today()}")
    A("")
    A("These are the oligos the pipeline designed, as they would be ordered. "
      "Every figure next to them is measured, and the reasoning behind each "
      "choice is in [DECISIONS.md](../DECISIONS.md); the reports in "
      "[reports/](../reports/) say how they were validated.")
    A("")
    A("The crRNA are written as RNA, 5'→3', direct repeat followed by spacer. "
      "The spacer is the reverse complement of its target, which is what makes "
      "it hybridise with the transcript (D01). Forward primers carry the T7 "
      "promoter at their 5' end, so the amplicon can be transcribed before "
      "Cas13a sees it (D12). Where a channel lists two primers of one kind, "
      "both go into the same reaction: the population splits between two "
      "variants at that position and each primer covers one (D15).")
    A("")
    A("Before ordering, read §*Before ordering synthesis* in "
      "[reports/design_report.md](../reports/design_report.md). On the direct "
      "repeat, which is the one oligo shared by every crRNA: it is a genuine "
      "natural *L. wadei* repeat of the normal 36 nt length, and its hairpin "
      "survives in all eleven constructs, so what remains is to match it "
      "against the repeat of whatever LwaCas13a protocol the laboratory has "
      "already validated (D08, D74).")
    A("")

    for gen in sorted({r["gen"] for r in sint}):
        papel = (cfg["genes"].get(gen, {}) or {}).get("descripcion", "")
        A(f"## {gen}")
        A("")
        linea = f"*{papel}*" if papel else ""
        if gen in esc:
            linea += (f" · {esc[gen]['cobertura_pct']} % of "
                      f"{esc[gen]['genomas_con_el_gen']} RefSeq genomes "
                      f"carrying the gene")
        if linea:
            A(linea.strip(" ·"))
            A("")
        A("| Oligo | What it is | Length | Chemistry | Sequence |")
        A("|---|---|---|---|---|")
        for r in sorted([x for x in sint if x["gen"] == gen],
                        key=lambda r: ORDEN.get(r["tipo"], 9)):
            A(f"| `{r['nombre']}` | {QUE_ES.get(r['tipo'], r['tipo'])} | "
              f"{r['largo']} | {r['quimica']} | `{r['secuencia']}` |")
        A("")

    if alt:
        A("## Alternatives, if one does not perform")
        A("")
        A("Every candidate that passes the panel's hard filters, in the order "
          "the selection criterion ranks them. The first of each gene is the "
          "one above; the rest are what to order if it underperforms at the "
          "bench. The caveat column is not decoration — a deformed hairpin is "
          "a guide that may never load (D52).")
        A("")
        A("| Gene | Order | Rank | Design coverage | At scale | Margin | "
          "To keep in mind | crRNA |")
        A("|---|---|---|---|---|---|---|---|")
        for r in alt:
            marca = " **←**" if r["en_el_panel"] == "si" else ""
            A(f"| *{r['gen']}* | {r['orden']}º{marca} | {r['rango']} | "
              f"{r['cobertura_diseno']} | {r['cobertura_escala_pct']} % | "
              f"{r['margen']} | {r['a_tener_en_cuenta']} | "
              f"`{r['crRNA']}` |")
        A("")
        A("Primers for each alternative are in "
          "[alternatives.tsv](alternatives.tsv).")
        A("")

    # El reportero y las condiciones de síntesis. Sin esta sección el catálogo
    # describe el panel pero no basta para encargar: falta la molécula que
    # Cas13a corta, que no pertenece a ningún canal y por eso no salía en
    # ninguna tabla (D172, D181).
    A("## The reporter, and what to tell the synthesis house")
    A("")
    A("The panel detects nothing on its own: Cas13a cuts a reporter, and the "
      "reporter is what the instrument or the strip reads. **One serves the "
      "whole panel**, not one per channel.")
    A("")
    A("| | |")
    A("|---|---|")
    A("| Sequence | `/56-FAM/mArArU rGrGrC mAmArA rUrGrG rCmA/3Bio/` |")
    A("| Chemistry | RNA with 2'-O-methyl positions, FAM at the 5' end, "
      "biotin at the 3' |")
    A("| Length | 14 nt |")
    A("| Reads with | HybriDetect lateral-flow strips (Milenia Biotec), or "
      "fluorescence |")
    A("")
    A("It is the sequence the funded proposal specifies, quoted in "
      "[../proyecto/especificaciones.md](../proyecto/especificaciones.md).")
    A("")
    A("**Scale and purification.** The primers are ordinary DNA oligos: "
      "100 nmol, desalted. The crRNA are 69 nt of RNA, which is expensive to "
      "synthesise chemically; "
      "[hoja_de_pedido.tsv](hoja_de_pedido.tsv) carries, for each one, the "
      "DNA template to transcribe it in vitro instead — the route this "
      "group's own 2024 paper used, with a minimal T7 promoter that leaves "
      "the crRNA exactly as designed (D165, D169). The reporter is RNA and "
      "needs HPLC.")
    A("")
    A("**Also needed, and not oligos:** the TwistAmp Basic RT kit (TwistDx), "
      "HybriDetect strips (Milenia Biotec), purified *lw*Cas13a from "
      "pC013-huLwCas13a (Addgene #90097), and T7 polymerase for the "
      "transcription.")
    A("")

    if mol:
        A("## Synthetic templates for the pilot")
        A("")
        A("Double-stranded DNA with its own T7 promoter, to be transcribed in "
          "vitro. They are RNA and not DNA on purpose: a DNA control would "
          "enter the reaction **after** reverse transcription and leave the "
          "first step of the assay unvalidated (D25). Two of them are what "
          "decide whether the design works — the allele negative, identical to "
          "its positive but for the single discriminating base, and the "
          "species negative, built from the homologous region of "
          "*P. sordellii*.")
        A("")
        A("| Template | For | Length | Transcript | Verdict |")
        A("|---|---|---|---|---|")
        for r in mol:
            A(f"| `{r['nombre']}` | {r.get('para', '')} | {r['largo']} nt | "
              f"{r.get('transcrito_largo', '')} nt | {r.get('veredicto', '')} |")
        A("")
        A("Sequences in [templates.tsv](templates.tsv). They do not fix the "
          "positivity threshold; they are what lets the pilot measure it.")
        A("")
    if disc:
        d = disc[0]
        A("## The ribotype 027 discriminant")
        A("")
        A(f"ADAPT does not produce this one: it is built by hand, on the "
          f"position-{d.get('sitio', '?')} deletion, with the difference from "
          f"the wild-type allele at spacer position 3 and a **synthetic "
          f"mismatch at position 5** that matches neither natural variant "
          f"(D05). One mismatch against its own allele, "
          f"{d.get('desajustes_vs_otro_alelo', '?')} against the other.")
        A("")
        A("Its mismatch sits in region 5-8, the HEPN nuclease switch, which is "
          "why it discriminates and also why it lowers the signal of its own "
          "target. If that signal is weak in the pilot, this position is the "
          "first thing to move (D40). Sequences in "
          "[rt027_discriminant.tsv](rt027_discriminant.tsv).")
        A("")
    if cep:
        A("## What it was designed on")
        A("")
        A(f"The {len(cep)} assemblies, with accession, strain, country, "
          "collection date, host, BioSample and clade, in "
          "[strains.tsv](strains.tsv). The genomes themselves are not in this "
          "repository: they are gigabytes that NCBI serves, and the accessions "
          "plus the download date in the provenance manifest are what makes "
          "the figures reproducible (D43).")
        A("")

    A("## How to cite")
    A("")
    A("If you use this panel, cite this repository — "
      "<https://github.com/omicsoldier/sherlock_v2> — and the project it "
      "belongs to; both are in the main [README](../../README.md), along with "
      "ADAPT and the SHERLOCK platform papers the design rests on.")
    A("")
    A("The design is computational. It has not been validated at the bench: "
      "the limit of detection, the sensitivity and the specificity are unknown "
      "until someone measures them, and the caveats in "
      "[../reports/design_report.md](../reports/design_report.md) apply to "
      "whoever picks it up.")
    A("")
    (out / "README.md").write_text("\n".join(L) + "\n")

    if mol:
        campos_mol = ["nombre", "tipo", "para", "largo", "gc",
                      "transcrito_largo", "veredicto", "secuencia"]
        with open(out / "templates.tsv", "w", newline="") as fh:
            w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                               fieldnames=campos_mol)
            w.writeheader()
            w.writerows([{k: r.get(k, "") for k in campos_mol} for r in mol])
    if disc:
        campos_d = ["gen", "sitio", "base_grupo", "base_resto",
                    "spacer_con_desajuste", "desajustes_vs_blanco",
                    "desajustes_vs_otro_alelo", "amplicon_ini", "amplicon_fin",
                    "primer_fw", "primer_rv", "pfs_1"]
        with open(out / "rt027_discriminant.tsv", "w", newline="") as fh:
            w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                               fieldnames=campos_d)
            w.writeheader()
            w.writerow({k: disc[0].get(k, "") for k in campos_d})
    if cep:
        campos_c = ["accession", "cepa", "organismo", "pais",
                    "fecha_de_coleccion", "huesped", "biosample", "bioproject",
                    "nivel_de_ensamblado", "clado", "subconjunto"]
        with open(out / "strains.tsv", "w", newline="") as fh:
            w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                               fieldnames=campos_c)
            w.writeheader()
            w.writerows([{k: r.get(k, "") for k in campos_c} for r in cep])

    if alt:
        campos_alt = list(alt[0].keys())
        with open(out / "alternatives.tsv", "w", newline="") as fh:
            w = csv.DictWriter(fh, delimiter="\t", lineterminator="\n",
                               fieldnames=campos_alt)
            w.writeheader()
            w.writerows(alt)

    publicado = [f.name for f in sorted(out.iterdir()) if f.is_file()]
    # Nada comprobaba, antes de publicar el catálogo, que las sondas hubieran
    # pasado por los módulos 41 y 42. Por ese hueco el crRNA de cóctel de cdtB
    # llegó a la lista de síntesis apuntando al remanente del CdtLoc (D132, D134).
    # Quien encarga los oligos lee este catálogo, así que el aviso va aquí (D138).
    pendientes = []
    for mod, fichero, para_que in (
            ("41_site_paralogs", "paralogos_de_sitio.tsv",
             "si alguna sonda aparece en más genomas que su gen"),
            ("42_annotated_pseudogenes", "pseudogenes_anotados.tsv",
             "si alguna sonda cae en un pseudogén anotado")):
        if not (data / mod / fichero).is_file():
            pendientes.append((mod, para_que))
    # Si el 41 o el 42 marcaron algo y aquí no casó con ninguna fila, hay que
    # decirlo: un emparejamiento que falla en silencio deja el oligo malo en el
    # catálogo sin marca, que es justo lo que esta columna venía a impedir
    # (D144).
    casadas = set()
    for r in filas:
        if not r.get("veredicto"):
            continue
        sq = r.get("secuencia", "").upper().replace("U", "T")
        sp = sq[len(dr_dna):] if sq.startswith(dr_dna) else sq
        casadas.add(revcomp(sp))
        casadas.add(sp)
    sin_casar = [k for k in malas if k not in casadas]
    if sin_casar:
        log("")
        log(f"  ATENCIÓN: {len(sin_casar)} veredicto(s) de los módulos 41/42 no")
        log("  encontraron su oligo en la lista de síntesis:")
        for k in sin_casar:
            log(f"    {malas[k][:88]}")
            log(f"      sitio: {k}")
        log("    Lo que hay en sintesis.tsv (tipo, nombre y spacer):")
        for r in filas:
            sq = r.get("secuencia", "").upper().replace("U", "T")
            sp = sq[len(dr_dna):] if sq.startswith(dr_dna) else sq
            log(f"      {r.get('tipo', '?'):<14} {r['nombre']:<18} {sp[:40]}")
        log("    Comprobar a mano antes de encargar nada.")

    cuantas_malas = sum(1 for r in filas if r.get("veredicto"))
    if cuantas_malas:
        log("")
        log(f"  {cuantas_malas} oligo(s) marcados NO SINTETIZAR en oligos.tsv:")
        for r in filas:
            if r.get("veredicto"):
                log(f"    {r['nombre']}: {r['veredicto'][:95]}")

    if pendientes:
        log("")
        log("  AVISO: este catálogo no ha pasado todas las comprobaciones")
        for mod, para_que in pendientes:
            log(f"    falta el módulo {mod.split('_')[0]}: {para_que}")
            log(f"      python3 workflow/{mod}.py")
        log("    Un crRNA puede apuntar a un pseudogén o a un parálogo y pasar")
        log("    todo lo demás: así llegó el cóctel de cdtB a la lista (D132).")
        log("")

    # Cada molde tiene que contener el sitio del crRNA de su canal. Los moldes
    # se generan alrededor del diseño vigente y se versionan, así que un cambio
    # de panel los deja obsoletos sin que nada avise: tras D169 dos seguían
    # siendo del diseño anterior, y encargarlos habría dado un canal mudo que
    # parecería un fallo del diseño en vez de un molde equivocado (D180).
    f_mol = out / "templates.tsv"
    if f_mol.is_file():
        import csv as _cm
        with f_mol.open() as fh:
            moldes = list(_cm.DictReader(fh, delimiter="\t"))
        dr_t = cfg["oligos"]["direct_repeat"].replace("U", "T").upper()
        huerfanos = []
        for m in moldes:
            cr = next((x for x in sint if x["gen"] == m.get("para")
                       and "crrna" in x["tipo"].lower()), None)
            if not cr:
                continue
            sp = cr["secuencia"].upper().replace("U", "T")[len(dr_t):]
            if revcomp(sp) not in (m.get("secuencia") or "").upper():
                huerfanos.append(m["nombre"])
        if huerfanos:
            log("")
            log(f"  ATENCION: {len(huerfanos)} molde(s) no llevan el sitio del "
                f"crRNA que el panel usa ahora,")
            log("  asi que no darian senal y pareceria un fallo del diseno:")
            for n in huerfanos:
                log(f"    {n}")
            log("  Vuelve a ejecutar el modulo 12 y publica otra vez.")
            log("")

    log(f"publicados {len(sint)} oligos en {out}")
    log("  " + " · ".join(publicado))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
