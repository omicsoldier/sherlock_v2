# Detailed design report

*Clostridioides difficile* · generated 2026-12-26 by `workflow/27_full_report.py`

This is the long version: the whole argument in order, with the figure that shows each point and the decision that settled it. For the panel alone see `design_report.md`; for the numbers alone, `validation_report.md`. The oligos themselves are published in `../panel/`, with the alternatives beside them (D61).

## 1. What the assay has to do

Detect toxigenic *C. difficile* directly from stool, by RT-RPA followed by CRISPR-Cas13a, and tell ribotype 027 apart. That splits into requirements the design can be held to:

- **Positive in any toxigenic strain.** The toxin channels must cover the species' diversity, not a convenient subset.
- **Negative in anything else in the sample.** Stool carries hundreds of species; a commensal must not give signal.
- **Readable when it fails.** A negative has to be distinguishable from a reaction that did not work.

## 2. What it was designed on

329 assemblies, 325 with a country of origin and spanning 1935-2026. 12 are Chilean isolates — the population this assay is meant to run on, kept deliberately even though all of them are contig-level assemblies (D54). See `fig1_strain_set`.

Conservation is measured per gene over that set, and the panel is then validated on genomes it never saw: 150 assemblies in module 14 and 3,132 RefSeq genomes in module 17. Both are reported below.

## 3. The panel

**24 oligos: 11 crRNA and 13 primers**, across 6 channels.

| Channel | Role | Design coverage | At RefSeq scale | Margin | Domain |
|---|---|---|---|---|---|
| *cdtA* | binary toxin, enzymatic component | 110/111 | 100.0 % | 8 | not in an annotated domain |
| *cdtB* | binary toxin, binding component | 112/112 | 99.58 % | 8 | not in an annotated domain |
| *gluD* | species marker, the GDH antigen of clinical screening | 329/329 | 99.97 % | 4 | not in an annotated domain |
| *tcdA* | toxin A, enterotoxin | 242/242 | 99.93 % | 8 | Glucosyltransferase |
| *tcdB* | toxin B, cytotoxin | 271/274 | 98.64 % | 3 | Receptor-binding (CROPS) |
| *tcdC* | negative regulator of the PaLoc | 269/269 | 99.82 % | 5 | not in an annotated domain |

Every channel carries a **second crRNA** inside the same amplicon, sharing its primers, except where no window qualified. That is backup for the channel, not extra sensitivity: only *tcdB*'s second crRNA buys coverage worth the name — 20 genomes of 2,720 — while the rest are insurance against a bad oligo batch (D49). See `fig2_toxin_loci` and `fig9_protein_domains` for where these sit.

## 4. How each channel was chosen

Two hard filters, then a lexicographic ordering — never a weighted sum. A weighted sum lets high predicted activity pay for poor specificity, and specificity is not a quality that can be traded: either the assay distinguishes the species or it is useless (D19).

`fig4_coverage_vs_specificity` is the reason, in one picture: there are designs with perfect coverage sitting at **margin zero** — identical, 28 of 28 nt, to sequences in *Paeniclostridium sordellii*. Ranking by activity would have put two of them on the synthesis sheet (D18).

What survives the filters, per gene, is in `fig7_candidates_per_gene`. The counts are not uniform and the reason is biological: *tcdB* loses four candidates to specificity risk because it is homologous to *tcsL*, and *tpiA* — the former species control — has **no eligible candidate at all** against the 66 exclusion species, which is why the control is now *gluD* (D47, D52).

## 5. What was checked, and what it showed

**Independent holdout (module 14).** 150 assemblies the design never saw; the worst channel reaches 0.992 among isolates carrying the gene, and all 6 meet ADAPT's own 85 % objective.

**RefSeq scale (module 17).** 3,132 quality-filtered genomes carrying the species marker. The weakest channel is *tcdB* at 98.64 %; see `fig6_variation_per_gene` for why — it is **16 % polymorphic**, against 3-5 % for every other gene. Gene presence is voted on by all 46 candidate designs so that the denominator never depends on the design under test, a correction that cost four attempts to get right (D38, D39, D46, D47).

**Specificity in two layers (modules 08 and 18).** A false positive needs both: the primers must amplify in a non-target species **and** the spacer must recognise the product. Measured against 66 species — the three carrying homologues of the clostridial toxins and the whole of Peptostreptococcaceae — the panel produces **0 spurious amplicons**.

**The sites themselves (`fig8_site_haplotypes`).** Four of the six chosen sites have a single haplotype across the entire design set: every isolate identical over all 28 nt. The other two vary at one position each, in 1 of 111 and 3 of 274 isolates.

## 6. What is known to be weak

- **The folding predictions are not validated.** RNAfold folds free RNA; in the reaction the crRNA is bound to the protein, which may restore an unfavourable fold. Used as a warning, never as a filter (D26). And no published study relates RNA accessibility to Cas13a cleavage at all, which is why it is the last tie-breaker (D24).
- **Cocktail interference is unmeasured.** No published study measures what two crRNA do to each other in one Cas13a reaction. Sharing an amplicon and sitting 50 nt apart is the least risky arrangement available, not a guarantee (D44).
- **The RT027 discriminant lowers its own signal.** Its synthetic mismatch sits at position 5, inside the HEPN nuclease switch, which is why it discriminates — and also why it weakens the on-target reaction. If the pilot shows weak signal there, that position is the first thing to move (D40).
- **The exclusion set is 66 species, not the gut.** It covers the organisms whose genes resemble the targets, not everything in a stool sample. Closing that needs a gut catalogue and a machine with more memory than this one.

## 7. What the bench has to settle

1. **The direct repeat.** Closed: every natural *L. wadei* repeat is 36 nt, like the one in use, which is itself a genuine natural variant; the hairpin is conserved in all eleven constructs. The earlier 36-vs-38 alarm was a file-parsing artefact (D74). What is still worth checking before ordering is the repeat of whatever LwaCas13a protocol the laboratory has already validated.
2. **Obligatory negative controls.** *Romboutsia hominis* and *R. maritimum*, the two closest relatives in the family (D45).
3. **The positivity threshold.** It does not come from a computer. It comes from measuring the positive templates against the no-template negatives in the pilot (D25).
4. **Whether to synthesise the second crRNA of each channel.** They are in the synthesis list; dropping any is one line in the config.

---

Figures in `../figures/`. Decisions, with their evidence and citations, in `../DECISIONS.md`. Tool versions, accessions and download date in `data/20_provenance/manifiesto.json`.

