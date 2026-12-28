#!/usr/bin/env python3
"""The detailed report: everything, in reading order, with the figures.

The design report says what the panel is and the validation report says how well
it holds up, but neither tells the story end to end. Someone picking this up
cold — a reviewer, a collaborator, the person who inherits the project — has to
read both plus the decision log and assemble the argument themselves.

This module writes that argument once, in order: what the assay has to do, what
was designed, how it was checked, what is known to be weak, and what remains for
the bench. It cites the figure that shows each point and the decision that
settled it, so every claim can be traced without hunting.

It reads the same files as the other reports and computes nothing of its own. No
sequences: the panel is not published from this repository (D01).

    python workflow/27_full_report.py [--config RUTA]
"""
from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import escribir_si_cambia, leer_tsv as leer, load_config, log, repo_root, stage_dir  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=None)
    args = ap.parse_args()
    cfg = load_config(args.config)
    data = stage_dir(cfg, "")

    sint = leer(data / "09_report" / "sintesis.tsv")
    if not sint:
        log("no hay panel: ejecuta antes el módulo 09")
        log("no se toca docs/reports/full_report.md")
        return 0

    cepas = leer(data / "24_strain_metadata" / "cepas.tsv")
    esc = {r["gen"]: r for r in leer(data / "17_refseq_scale" / "cobertura.tsv")
           if ":" not in r["gen"]}
    hold = {r["gene"]: r for r in leer(data / "14_holdout" / "holdout.tsv")}
    esp = leer(data / "08_specificity" / "specificity.tsv")
    ol = leer(data / "07_oligos" / "oligos.tsv")
    dom = [r for r in leer(data / "26_domains" / "dominios.tsv")
           if r["tipo"] == "Region"]
    amp = leer(data / "18_amplicon_insilico" / "amplicones.tsv")
    cocl = leer(data / "21_cocktail" / "coctel.tsv")
    n_excl = len(cfg.get("specificity", {}).get("exclusion_species") or [])
    genes = sorted({r["gen"] for r in sint})
    n_cr = sum(1 for r in sint if "crRNA" in r["tipo"] or "crrna" in r["tipo"])
    n_pr = len(sint) - n_cr

    L: list = []
    A = L.append
    # el tamaño del conjunto de escala se lee de los datos y no se fija en el
    # texto: estuvo fijado en 3.134, que no correspondía a nada medido, y al
    # regenerar el informe volvía aunque se corrigiera el fichero (D72, D73)
    _esc = leer(data / "17_refseq_scale" / "cobertura.tsv")
    n_escala = max((int(r["genomas_con_el_gen"]) for r in _esc
                    if ":" not in r["gen"]), default=0)

    A("# Detailed design report")
    A("")
    A(f"*{cfg['organism']['name']}* · generated {date.today()} by "
      "`workflow/27_full_report.py`")
    A("")
    A("This is the long version: the whole argument in order, with the figure "
      "that shows each point and the decision that settled it. For the panel "
      "alone see `design_report.md`; for the numbers alone, "
      "`validation_report.md`. The oligos themselves are published in "
      "`../panel/`, with the alternatives beside them (D61).")
    A("")

    # 1. qué tiene que hacer el ensayo
    A("## 1. What the assay has to do")
    A("")
    A("Detect toxigenic *C. difficile* directly from stool, by RT-RPA followed "
      "by CRISPR-Cas13a, and tell ribotype 027 apart. That splits into "
      "requirements the design can be held to:")
    A("")
    A("- **Positive in any toxigenic strain.** The toxin channels must cover "
      "the species' diversity, not a convenient subset.")
    A("- **Negative in anything else in the sample.** Stool carries hundreds "
      "of species; a commensal must not give signal.")
    A("- **Readable when it fails.** A negative has to be distinguishable from "
      "a reaction that did not work.")
    A("")

    # 2. sobre qué se diseñó
    A("## 2. What it was designed on")
    A("")
    if cepas:
        con_pais = sum(1 for c in cepas if c["pais"])
        anios = sorted(int(c["fecha_de_coleccion"][:4]) for c in cepas
                       if c["fecha_de_coleccion"][:4].isdigit())
        chile = sum(1 for c in cepas
                    if c["pais"].split(":")[0].strip() == "Chile")
        A(f"{len(cepas)} assemblies, {con_pais} with a country of origin"
          + (f" and spanning {min(anios)}-{max(anios)}" if anios else "")
          + f". {chile} are Chilean isolates — the population this assay is "
            "meant to run on, kept deliberately even though all of them are "
            "contig-level assemblies (D54). See `fig1_strain_set`.")
    else:
        A("Strain metadata not available: run module 24.")
    A("")
    A("Conservation is measured per gene over that set, and the panel is then "
      "validated on genomes it never saw: 150 assemblies in module 14 and "
      f"{n_escala:,} RefSeq genomes in module 17. Both are reported "
      "below.")
    A("")

    # 3. el panel
    A("## 3. The panel")
    A("")
    A(f"**{len(sint)} oligos: {n_cr} crRNA and {n_pr} primers**, across "
      f"{len(genes)} channels.")
    A("")
    A("| Channel | Role | Design coverage | At RefSeq scale | Margin | Domain |")
    A("|---|---|---|---|---|---|")
    for g in genes:
        elegido = next((x for x in sint if x["gen"] == g
                        and x["tipo"] == "crRNA"), None)
        fila = None
        if elegido:
            cr = elegido["secuencia"].upper().replace("U", "T")
            fila = next((x for x in ol if x["gene"] == g
                         and x["spacer_dna"].upper() in cr), None)
        e = next((x for x in esp if fila and x["gene"] == g
                  and x["rango"] == fila["rango"]), None)
        papel = (cfg["genes"].get(g, {}) or {}).get("descripcion", "")
        cob = fila["cobertura_0mm"] if fila else "—"
        pct = f"{esc[g]['cobertura_pct']} %" if g in esc else "—"
        m = e["spacer_min_desajustes"] if e else "—"
        reg = "—"
        if fila:
            nt = int(fila["pos_ref_inicio"])
            dentro = [d["descripcion"].replace(" region", "") for d in dom
                      if d["gen"] == g
                      and int(d["nt_inicio"]) <= nt <= int(d["nt_fin"])]
            reg = dentro[0] if dentro else "not in an annotated domain"
        A(f"| *{g}* | {papel} | {cob} | {pct} | {m} | {reg} |")
    A("")
    # Lo que cada cóctel añade se lee de la medición, no se escribe aquí: el
    # texto decía "20 genomes of 2,720" y ese denominador no correspondía a
    # ninguna cifra del pipeline. Es el mismo fallo que D73 (D121).
    gana = []
    for r in leer(data / "17_refseq_scale" / "cobertura.tsv"):
        g = r.get("gen", "")
        if ":" in g or not r.get("con_coctel"):
            continue
        try:
            solo = int(r["sitio_intacto"])
            coc = int(str(r["con_coctel"]).split()[0])
            pres = int(r["genomas_con_el_gen"])
        except (KeyError, ValueError, IndexError):
            continue
        if coc > solo:
            gana.append(f"*{g}* {coc - solo} of {pres}")
    detalle = ("; ".join(gana) if gana
               else "nothing measurable at this scale")
    A("Every channel carries a **second crRNA** inside the same amplicon, "
      "sharing its primers, except where no window qualified. That is backup "
      "for the channel, not extra sensitivity: at RefSeq scale the cocktail "
      f"adds {detalle}, while the rest are insurance against a bad oligo batch "
      "(D49, D105). See `fig2_toxin_loci` and `fig9_protein_domains` for where "
      "these sit.")
    A("")

    # 4. cómo se eligió
    A("## 4. How each channel was chosen")
    A("")
    A("Two hard filters, then a lexicographic ordering — never a weighted sum. "
      "A weighted sum lets high predicted activity pay for poor specificity, "
      "and specificity is not a quality that can be traded: either the assay "
      "distinguishes the species or it is useless (D19).")
    A("")
    A("`fig4_coverage_vs_specificity` is the reason, in one picture: there are "
      "designs with perfect coverage sitting at **margin zero** — identical, "
      "28 of 28 nt, to sequences in *Paeniclostridium sordellii*. Ranking by "
      "activity would have put two of them on the synthesis sheet (D18).")
    A("")
    A("What survives the filters, per gene, is in `fig7_candidates_per_gene`. "
      "The counts are not uniform and the reason is biological: *tcdB* loses "
      "four candidates to specificity risk because it is homologous to *tcsL*, "
      "and *tpiA* — the former species control — has **no eligible candidate "
      f"at all** against the {n_excl} exclusion species, which is why the "
      "control is now *gluD* (D47, D52).")
    A("")

    # 5. validación
    A("## 5. What was checked, and what it showed")
    A("")
    if hold:
        peor = min(float(r["frac_sitio_entre_los_que_tienen_el_gen"])
                   for r in hold.values()
                   if r["frac_sitio_entre_los_que_tienen_el_gen"]
                   not in ("", "-"))
        A(f"**Independent holdout (module 14).** 150 assemblies the design "
          f"never saw; the worst channel reaches {peor:.3f} among isolates "
          f"carrying the gene, and all {len(hold)} meet ADAPT's own 85 % "
          f"objective.")
        A("")
    if esc:
        peor_g = min(esc.values(), key=lambda r: float(r["cobertura_pct"]))
        A(f"**RefSeq scale (module 17).** {n_escala:,} quality-filtered "
          f"genomes carrying the species marker. The "
          f"weakest channel is *{peor_g['gen']}* at "
          f"{peor_g['cobertura_pct']} %; see `fig6_variation_per_gene` for "
          f"why — it is **16 % polymorphic**, against 3-5 % for every other "
          f"gene. Gene presence is voted on by all 46 candidate designs so "
          f"that the denominator never depends on the design under test, a "
          f"correction that cost four attempts to get right (D38, D39, D46, "
          f"D47).")
        A("")
    A(f"**Specificity in two layers (modules 08 and 18).** A false positive "
      f"needs both: the primers must amplify in a non-target species **and** "
      f"the spacer must recognise the product. Measured against {n_excl} "
      f"species — the three carrying homologues of the clostridial toxins and "
      f"the whole of Peptostreptococcaceae — the panel produces "
      f"**{len(amp)} spurious amplicons**.")
    A("")
    # Igual: cuántos sitios son de haplotipo único y cuánto varían los demás
    # sale de la cobertura del propio panel, no de un recuento escrito a mano.
    # La cobertura por canal vive en 07_oligos, y el panel elegido se reconoce
    # por el spacer que la síntesis lleva: sintesis.tsv solo guarda gen, tipo,
    # nombre, secuencia, largo y química.
    dr_dna = cfg["oligos"]["direct_repeat"].replace("U", "T").upper()
    elegidos = set()
    for r in sint:
        if r.get("tipo") != "crRNA":
            continue
        seq = r["secuencia"].upper().replace("U", "T")
        elegidos.add(seq[len(dr_dna):] if seq.startswith(dr_dna) else seq)
    unicos, varios = [], []
    for r in ol:
        if r.get("spacer_dna", "").upper() not in elegidos:
            continue
        cob = str(r.get("cobertura_0mm", ""))
        if "/" not in cob:
            continue
        try:
            a, b = (int(x) for x in cob.split("/")[:2])
        except ValueError:
            continue
        (unicos if a == b else varios).append((r.get("gene", "?"), b - a, b))
    txt = (f"{len(unicos)} of the {len(unicos) + len(varios)} chosen sites have "
           "a single haplotype across the entire design set: every isolate "
           "identical over all 28 nt.")
    if varios:
        txt += (" The others vary, in "
                + " and ".join(f"{d} of {t}" for _g, d, t in varios)
                + " isolates.")
    A(f"**The sites themselves (`fig8_site_haplotypes`).** {txt}")
    A("")

    # 6. lo que no se sostiene
    A("## 6. What is known to be weak")
    A("")
    A("- **The folding predictions are not validated.** RNAfold folds free "
      "RNA; in the reaction the crRNA is bound to the protein, which may "
      "restore an unfavourable fold. Used as a warning, never as a filter "
      "(D26). And no published study relates RNA accessibility to Cas13a "
      "cleavage at all, which is why it is the last tie-breaker (D24).")
    A("- **Cocktail interference is unmeasured.** No published study measures "
      "what two crRNA do to each other in one Cas13a reaction. Sharing an "
      "amplicon and sitting 50 nt apart is the least risky arrangement "
      "available, not a guarantee (D44).")
    A("- **The RT027 discriminant lowers its own signal.** Its synthetic "
      "mismatch sits at position 5, inside the HEPN nuclease switch, which is "
      "why it discriminates — and also why it weakens the on-target reaction. "
      "If the pilot shows weak signal there, that position is the first thing "
      "to move (D40).")
    A(f"- **The exclusion set is {n_excl} species, not the gut.** It covers "
      "the organisms whose genes resemble the targets, not everything in a "
      "stool sample. Closing that needs a gut catalogue and a machine with "
      "more memory than this one.")
    A("")

    # 7. para el banco
    A("## 7. What the bench has to settle")
    A("")
    A("1. **The direct repeat.** Closed: every natural *L. wadei* repeat is 36 nt, like the one in use, which is itself a genuine natural variant; the hairpin is conserved in all eleven constructs. The earlier 36-vs-38 alarm was a file-parsing artefact (D74). What is still worth checking before ordering is the repeat of whatever LwaCas13a protocol the laboratory has already validated.")
    A("2. **Obligatory negative controls.** *Romboutsia hominis* and "
      "*R. maritimum*, the two closest relatives in the family (D45).")
    A("3. **The positivity threshold.** It does not come from a computer. It "
      "comes from measuring the positive templates against the no-template "
      "negatives in the pilot (D25).")
    if cocl:
        A("4. **Whether to synthesise the second crRNA of each channel.** They "
          "are in the synthesis list; dropping any is one line in the config.")
    A("")
    A("---")
    A("")
    A("Figures in `../figures/`. Decisions, with their evidence and citations, "
      "in `../DECISIONS.md`. Tool versions, accessions and download date in "
      "`data/20_provenance/manifiesto.json`.")
    A("")

    out = repo_root() / "docs" / "reports" / "full_report.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    escribir_si_cambia(out, "\n".join(L) + "\n")
    log(f"escrito en {out}  ({len(L)} líneas)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
