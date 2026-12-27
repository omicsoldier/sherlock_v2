# The design rules, declared

AOAC Appendix Q ([DOI](https://doi.org/10.1093/jaoacint/qsaa045)) asks assay
designers to publish the scoring equation, its weights, and a re-runnable
parameter file — *"save all user settings and input, scoring terms and weights"*.
This document is that declaration. Everything below is read from
`config/config.yaml` or implemented in the module named; nothing here is a
recommendation, it is what the pipeline actually did.

## 1. What the funded project fixes, and the design cannot change

Transcribed from the Endowment I+D 2025 application form. These are constraints,
not choices, and where the design departs from them it says so.

| | |
|---|---|
| Enzyme | LwaCas13a, from vector pC013-huLwCas13a |
| Amplification | RT-RPA, TwistAmp Basic RT (TwistDx) |
| T7 promoter | `AATTCTAATACGACTCACTATAGGGTCCA` — identical in `config.yaml` |
| Readout | Fluorescence (RNase Alert) and lateral flow (HybriDetect) |
| Reporter | `5'/56-FAM/mArArU rGrGrC mAmArA rUrGrG rCmA/3Bio/-3'` |
| Extraction | RNeasy PowerFecal Pro, from stool |
| Committed genes | *tcdA*, *tcdB*, *tcdC*, *cdtA*, *cdtB* |
| Committed species control | **16S rRNA** |
| Target time | 60–90 minutes |
| Expected LOD | attomolar range |
| Comparator | RT-qPCR |
| Non-toxigenic control | RT010 |

**Two departures, both deliberate and documented.** The species control is
*gluD*, not 16S (D33): 16S is too conserved across *Clostridioides* to separate
the species, and *gluD* is the GDH antigen clinical screening already uses. And
the panel has six channels rather than the four the results section names,
because *cdtA* and *cdtB* are kept as independent channels (D47) — binary-toxin-only
genotypes exist and a composite CDT call would hide them.

## 2. Hard filters — a candidate that fails any of these is discarded

| Rule | Value | Where | Why |
|---|---|---|---|
| Spacer length | 28 nt | `design.guide_length` | Fixed by the project form |
| Primer length | 32 nt | `design.primer_length` | RPA manual range |
| Amplicon length | ≤ 250 nt | `design.max_target_length` | RPA works best at 100–200 |
| Primer GC | 0.20–0.70 | `design.primer_gc_bounds` | RPA manual |
| Specificity margin | **≥ 3 mismatches** vs any exclusion species | `report.min_margen_spacer`, module 08 | D51 |
| Spurious amplicons | **0** across the exclusion set | module 18 | A primer pair that amplifies elsewhere is disqualifying |
| ORF integrity | start, stop, no internal stop, length divisible by 3 | module 03 | A truncated CDS would distort conservation |

## 3. Ranking — applied in this order, and only among candidates that passed §2

1. **Coverage at RefSeq scale** (module 17, 3,132 genomes)
2. **Specificity margin** (module 08)
3. **Direct repeat hairpin** recovered in the full construct (module 13)
4. **Primer composition** — GC and homopolymer warnings

ADAPT's predicted activity is **not** an input to this ranking. That is a
deliberate choice and it has a measured consequence: ADAPT is blind to
homopolymers (D66), so the criterion inherits that blind spot, and only one of
six channels holds its gene's top-scoring guide by the Fu et al. 2025 model
(D67). Coverage across 3,132 genomes was judged worth more than predicted
cutting speed.

## 4. What counts as an off-target hit

There is **no standard threshold in this field** — every tool invents its own,
and the published ones range from "full guide length with ≤1 mismatch" (CasCADE)
to "≤2 mismatches" (CaSilico) to "≥3 mismatches to any non-target" (PathoGD).
This pipeline uses:

- **Guide**: a hit counts if a non-target sequence matches the 28 nt spacer with
  fewer than 3 mismatches. Measured by BLAST, reported as the minimum mismatch
  count against each exclusion species.
- **Primers**: a pair is disqualified if both primers bind the same non-target
  sequence in the right orientation and within 250 nt — i.e. if it would
  amplify, not merely if it is similar (module 18).
- **Amplicon-level**: ≥ 90 % identity over the whole amplicon escalates to a
  bench exclusivity test rather than being settled computationally.

## 5. The cocktail rule, and its known narrowness

A second crRNA is added per gene when one exists that does **not overlap** the
first and adds coverage at RefSeq scale. That is the whole criterion, and two
findings show it is too narrow:

- *tcdB*'s second guide adds nothing against divergent toxinotypes (D75): in the
  85–95 % identity stratum the first covers 46/50 and the pair still 46.
- *tcdA*'s second guide is the stickiest oligo in the panel, dimerising with its
  partner at 4.4 % versus under 0.1 % for the other four cocktails (D77), and it
  is not among the gene's eight eligible candidates at all.

The criterion should also weigh dimerisation and eligibility. It does not yet;
that is recorded rather than silently fixed, because changing it changes
published oligos.

## 6. What is checked but not scored

These run and are reported; none of them rejects a candidate on its own, because
no published work establishes a threshold:

- **Target accessibility** (RNAplfold, module 05) — computed on a local window
  because Cas13a meets the RT-RPA transcript, not the full mRNA. No published
  study relates any accessibility metric to Cas13a cleavage rate. That local
  window was a reasoned approximation; module 40 now measures the real thing, by
  folding each amplicon as the RNA it becomes. Eight of the eleven sites come out
  **more** accessible in the true transcript than in the gene — up to 19× for
  tcdC — so the approximation was the conservative one. All values sit between
  1e-6 and 1e-2 either way, which is why this is reported and not scored.
- **PFS identity** (module 06) — recorded as a covariate, not a hard filter. The
  literature is genuinely contradictory for LwaCas13a and nothing since
  Abudayyeh 2017 has re-measured it.
- **Panel-wide dimers** (module 34) and **crRNA interference at assay
  concentration** (module 35).
- **Amplicon folding** (module 34) — ranked, with no pass/fail line.

## 7. Reproducing a design run

```bash
bash run_all.sh
```

Every parameter above lives in `config/config.yaml`, which is versioned. The
provenance manifest (module 20) records the accession list, the download date and
every tool version, so a run can be repeated against the same genome set rather
than against whatever NCBI serves today.
