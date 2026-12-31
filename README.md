# SHERLOCK crRNA Design Pipeline for Toxigenic *Clostridioides difficile*

Design and in silico validation of CRISPR-Cas13a (SHERLOCK) crRNAs and RT-RPA
primers for the detection of toxigenic *Clostridioides difficile* from clinical
samples.

The pipeline starts from the public genomes of the species, measures
conservation and specificity across all of them, designs the panel, and verifies
every component before proposing it for synthesis. It does not emit candidates
for later review: it emits candidates that have already passed their checks, or
it stops.

**Status:** computational design complete and internally validated. **No
component has been tested experimentally.** Predicted activities come from
ADAPT's model, not from measurement.

---

## Authors

**Fausto Sebastián Cabezas-Mera**
Doctoral Candidate — Doctorado en Informática Aplicada a Salud y Medio Ambiente
Departamento de Informática y Computación, Facultad de Ingeniería
Universidad Tecnológica Metropolitana (UTEM), Santiago, Chile
[fcabezasme@utem.cl](mailto:fcabezasme@utem.cl) · ORCID: [0000-0002-3064-7089](https://orcid.org/0000-0002-3064-7089) · [github.com/omicsoldier](https://github.com/omicsoldier)

**Ana Rosa Moya-Beltrán, Ph.D.** *(Thesis supervisor · Co-investigator)*
Research Assistant Professor — Bioinformática y Microbiología Computacional
Departamento de Informática y Computación, Facultad de Ingeniería
Universidad Tecnológica Metropolitana (UTEM), Santiago, Chile
[amoya@utem.cl](mailto:amoya@utem.cl) · [Google Scholar](https://scholar.google.com/citations?user=vYrLnT4AAAAJ)

---

## Project context

This pipeline is the **in silico design component** of the project:

> *"Diseño e implementación de una plataforma de detección molecular sensible y
> específica de cepas toxigénicas de* Clostridioides difficile *desde muestras
> clínicas, mediante un sistema CRISPR-Cas"*
> **Concurso Endowment I+D Investigación Clínica para la Salud 2025, Universidad
> Andrés Bello (UNAB)**

**Principal investigator:** Dr. Iván Calderón Lizana — Centro de Investigación de
Resiliencia a Pandemias, Facultad de Ciencias de la Vida, UNAB
**Co-investigators:** Dra. Lillian Acuña Olivares (UNAB) · Dra. Ana Rosa
Moya-Beltrán (UTEM) · Dra. Paola Pidal Méndez (Clínica Indisa) · Dra. Erna Cona
Trujillo (Clínica Indisa)
**Clinical partner:** Clínica Indisa, Unidad de Control de Infecciones Asociadas
a la Atención de Salud (IAAS), Santiago, Chile

Experimental validation of the designed crRNAs and RT-RPA primers will be
conducted at UNAB and Clínica Indisa on clinical fecal samples from hospitalized
patients with suspected CDI, using LwCas13a purified by the Calderón laboratory
(plasmid pC013-huLwCas13a). This repository covers only the computational design;
it makes no experimental claim.

---

## Clinical motivation

*C. difficile* infection is the leading cause of antibiotic-associated diarrhea
in healthcare settings. In Chile the epidemiological picture is dominated by the
hypervirulent ribotype RT027 (NAP1/BI/ST1), which carries both major toxins and
the binary toxin CDT; after the 2012 outbreak — the largest on record in the
country, with 79% incidence of the NAP1/ST1 strain — incidence and recurrence
have remained high.

The diagnostic gap this project addresses is that **nucleic acid amplification
tests on DNA cannot separate infection from asymptomatic carriage**: they detect
toxin genes but not whether those genes are being transcribed, which drives both
overdiagnosis and unnecessary antibiotic use ([Koya et al.
2019](https://doi.org/10.1016/j.jss.2019.06.039)).

SHERLOCK, built on the RNA-guided collateral cleavage of LwCas13a, detects RNA
rather than genomic DNA, so an assay based on it reports transcription. It
offers attomolar sensitivity, single-mismatch discrimination, isothermal
operation at 37 °C and lateral-flow readout. The Calderón group has previously
shown SHERLOCK detection of bacterial transcripts from a fish pathogen
(*Yersinia ruckeri*) with sensitivity comparable to RT-qPCR.

---

## Overview


Clinical detection of *C. difficile* faces a specific difficulty: nucleic acid
amplification tests on DNA cannot separate infection from asymptomatic
carriage, which leads to overdiagnosis ([Koya et al.
2019](https://doi.org/10.1016/j.jss.2019.06.039)). Cas13a detects RNA, so an
assay built on it reports transcription rather than gene presence.

Three CRISPR-based assays for *C. difficile* have been published, all operating
on DNA: multiplex RPA with Cas12a for *tcdA*/*tcdB*
([Jiang et al. 2023](https://doi.org/10.3389/fmicb.2023.1119395), 10 clinical
samples); OC-MAB, an orthogonal Cas13a + Cas12a platform for the same two genes
([Jiang et al. 2023](https://doi.org/10.1128/spectrum.01886-23), 72 clinical
stools, 100% sensitivity); and a Cas12a electrochemical biosensor for *tcdB*
([Cheng et al. 2026](https://doi.org/10.1016/j.bios.2026.118779)). None reports
genome-scale conservation analysis, holdout validation, or deposited design
code.

This repository implements the design side of such an assay. From 329 curated
genome assemblies it produces a six-target panel with six crRNAs and thirteen
primers, each validated for coverage, specificity, amplicon geometry and
secondary structure.

### Design principles

1. **Every design decision is recorded with its evidence and its citation** in
   [`docs/DECISIONS.md`](docs/DECISIONS.md). Nothing is decided by convention.
2. **Each module validates its own output** and halts on failure, rather than
   emitting a warning nobody reads.
3. **The validators are themselves tested against known-bad input**
   (`tests/prueba_negativa_12.py`). A checker that never fails cannot be
   trusted.
4. **Presence is never decided by a single probe.** Whether a genome carries a
   gene requires concurring evidence, and the design's own oligos do not count
   as evidence for it. Three separate measurement errors in this repository all
   reduced to that one mistake, and none of them produced an implausible number
   (D39).
5. **No figure is derived from a single reference genome.** Coverage is counted
   across all 329 design assemblies and 3,207 unseen ones.
6. **Open questions are stated, not hidden.** Where the evidence is weak, the
   relevant decision says so.
7. **A prediction does not outrank a measurement, and neither outranks a
   published experiment.** The direct repeat was changed to a computationally
   "better" variant on an RNAfold score, when the sequence the proposal
   specifies had already been published working at this group's own bench, with
   this same protein (D169). The folding prediction was correct; it was
   answering a question that experiment had already settled. Folding now orders
   candidates and never excludes them (D174).
8. **Every versioned artefact is checked against something recomputed.** The
   published catalogue against the config's repeat; the pilot templates against
   the catalogue's spacers; the figures against their source files. Three
   artefacts went stale in a single day without any module noticing, because a
   module only validates what it writes, and a file committed to git keeps
   saying what was true when it was committed (D159, D173, D178, D180).
9. **An empty result is a failure mode, not an answer.** Nine lookups in this
   repository compared two records by the wrong key and returned nothing —
   never an error. Zero cocktails, an unverified commitment, a missing oligo, a
   template for another design: each looked like a plausible outcome. After
   changing a filter, print what it excluded; if the answer is "nothing", say
   so before calling the fix verified (D176).

---

## Requirements

Developed and run on Linux x86-64 with conda. Nothing in the pipeline is
GPU-bound or architecture-specific, but the tool versions below are the ones the
results were produced with (module 20 records them on every run).

| | |
|---|---|
| CPU | 4 cores is enough; `threads` in `config/config.yaml` defaults to 8 and should match your machine |
| RAM | 8 GB. The heaviest step is MAFFT on *tcdA*/*tcdB* (~8 kb × 270 sequences) |
| Disk | **~4 GB free.** The finished `data/` tree measures 1.7 GB — most of it `14_holdout/` (773 MB) and `08_specificity/` (750 MB) — and module 17 streams about 3,100 genomes through a temporary directory on top of that, which is what the headroom is for |
| Network | NCBI (`*.ncbi.nlm.nih.gov`) for genomes and the 16S catalogue. Nothing else is fetched at run time |
| Time | **About 3 hours** for a cold run on 8 threads; minutes for a re-run, since every module reuses what is already computed |

## Installation

Two conda environments are needed. ADAPT pins dependencies that conflict with
the rest, so it lives on its own and is invoked by path rather than activated.

```bash
git clone https://github.com/omicsoldier/sherlock_v2.git
cd sherlock_v2
```

```bash
conda env create -f env/sherlock.yml
```

The environment file fixes only Python's minor version; everything else is
unpinned. That is deliberate: pinning exact patches did not change which versions
get installed — the solver reaches the same ones on its own — but it did make the
file unsolvable on package indexes that differ at all from the one it was written
against (D87). The versions a run actually used are recorded by module 20 in its
provenance manifest, which is where a record of what happened belongs.

If the solve still fails, read the error to its **end** rather than its first
line. A mamba conflict tree names every package in the cycle, so it opens with
things this project never requested — busco, augustus, boost. None of them is the
cause.

```bash
conda env create -f env/adapt.yml
```

Module 06 finds ADAPT's `design.py` by itself: first on the `PATH`, then in
`/opt/mm/envs/adapt/bin/` and `~/miniconda3/envs/adapt/bin/`. If your conda
prefix is elsewhere, pass the path explicitly rather than moving anything:

```bash
conda env list   # read the adapt row, append /bin/design.py
```

**Ten modules sit outside `run_all.sh`**, for three different reasons. Modules
46, 47 and 48 used to be on this list and are now part of the run.

*Contrast tools: they measure the panel against someone else's method and decide
nothing.*

| Module | What it needs | What it gives |
|---|---|---|
| 29 | the `prpa` environment | the panel's primers against what PrimedRPA proposes, with why each one differs (D157) |
| 30 | — | the activity features of all 46 candidates: ADAPT is blind to homopolymers |
| 31 | the `fu-gpu` environment | Fu et al.'s two-branch model over the candidates — **not independent evidence**: it trains on the same Metsky data ADAPT uses |

*Held in reserve, with the bench result that would call for it.*

| Module | What it needs | What it gives |
|---|---|---|
| 37 | the `badgers` environment | artificial guides for the *tcdC* RT027 channel. **Unused on purpose**: the natural discriminant at position 524 works, verified on 37 sequences, so there is nothing for a search to improve on. [`docs/BADGERS.md`](docs/BADGERS.md) states the bench result that would change that (D138) |

*Large downloads. The first two are **not optional before ordering**.*

| Module | What it needs | What it gives |
|---|---|---|
| 41 | downloads a sample | **run this before ordering oligos**: whether any probe appears in more genomes than its own gene. This is what caught `cdtB_crRNA_b` sitting in the CdtLoc remnant (D132) |
| 42 | downloads GBFF | **run this before ordering oligos too**: panel probes against the pseudogenes RefSeq already annotates (D135) |
| 38 | ~31 GB of downloads | panel coverage across AllTheBacteria, 23,544 genomes against RefSeq's 3,547 |

*Figures, which need `matplotlib` and are regenerated when the panel changes.*

| Module | What it gives |
|---|---|
| 43 | the workflow figure in seven stages, with the run's own numbers read from the files (D150) |
| 44 | the validation map: amplicon to scale, the ordered oligos inside it, the full crRNA and the PFS (D156) |
| 45 | the step-by-step pipeline figure and the graphical abstract (D158) |

`33b_cryptic_clades.py` is run by hand with `--genomas`, pointed at the
*Clostridioides* sp. assemblies; it is not in the default run because the eight
accessions would age into the config.

Modules 39 and 40 do run by default, after module 09: the first checks whether
the panel would fire on a pseudogene, the second folds each amplicon as the RNA
the T7 step actually produces.

Neither is needed to reproduce the design, which is why neither is in the
default run.

A third environment, `env/fu-gpu.yml`, is needed only for the Cas13a activity
model in `tools/fu_model/`, which is the one step that uses a GPU. It is separate
because PyTorch and the CUDA runtime are ~3 GB that no pipeline module imports.
Create it only if you intend to run that step; see that folder's README.

```bash
python3 workflow/06_design.py --adapt-bin /your/prefix/envs/adapt/bin/design.py
```

Then activate the main environment and check that everything the pipeline calls
is reachable:

```bash
conda activate sherlock
```

```bash
for t in mafft RNAfold RNAplfold blastn datasets seqkit primer3_core; do printf '%-14s %s\n' "$t" "$(command -v $t || echo MISSING)"; done
```

`run_all.sh` performs that same check before it starts, so a missing tool stops
the run immediately instead of an hour in. `barrnap` is optional: without it
module 11 proceeds with the genomes that ship annotated rRNA and says so (D32).

## Running

```bash
./run_all.sh
```

For a step-by-step walkthrough on the project machine, including the modules that
run outside `run_all.sh` and what each one is for, see
[`docs/LOCAL_RUN.md`](docs/LOCAL_RUN.md).

Modules can be run individually, by prefix, in any combination:

```bash
./run_all.sh 06_design 07_oligos 09_report
```

Most modules take `--genes` to limit the work to one gene, which is the quickest
way to try a change:

```bash
python3 workflow/04_align.py --genes gluD
```

Two things are worth knowing before the first run.

**Module 09 runs twice, and that is deliberate.** Module 21 looks for each gene's
second crRNA inside the amplicon the panel already amplifies, so it needs the
panel module 09 selects; and module 09 puts the cocktails module 21 proposes into
the synthesis list. `run_all.sh` therefore calls 09, then 21, then 09 again. The
second pass takes seconds and re-measures nothing.

**The selection criterion reads module 17's output.** Module 09 compares
candidates by their coverage at RefSeq scale, which module 17 measures. On a
first run that file does not exist yet, so the first panel is chosen without it
and improves once module 17 has run. To have the criterion see every
alternative — not only the chosen one — measure them all once:

```bash
python3 workflow/17_refseq_scale.py --candidatos
```

That takes about 45 minutes and is what lets module 09 rank by a figure measured
over 3,134 genomes instead of 329. Measurements accumulate across runs, so this
only has to be done when the candidate set changes (D48).


### Step by step

`run_all.sh` has the order right, including the part that is not obvious: **module
09 runs twice.** It reads from modules 10, 11, 13, 17 and 21 — all numbered after
it — so a first pass builds the synthesis those modules need, and a second pass
folds their results back in. A single pass yields 19 oligos; the full panel is 27.

What each step needs, if you are running them one at a time:

| Module | Reads from |
|---|---|
| 02 typing | 01 |
| 03 extract_cds | 01, 02 |
| 04 align | 03 |
| 05 accessibility | 04 |
| 06 design | 04 |
| 07 oligos | 03, 06 |
| 08 specificity | 07 |
| **09 report (first pass)** | 04, 05, 07, 08 |
| 10 discriminant | 03 |
| 11 control | 01, **08** |
| 12 controls | 01, 03, 07, 08, 09, 10, 11 |
| 13 folding | 07 |
| 17 refseq_scale | 07 |
| 21 cocktail | 03, 06, 08, 09 |
| **09 report (second pass)** | + 10, 11, 13, 17, 21 |
| **17 refseq_scale (second pass)** | the panel *with* its cocktail |
| **09 report (third pass)** | the coverage the pair actually reaches |

Two consequences worth knowing before re-running anything:

- **Module 17's first pass needs `--candidatos`.** Without it, it measures only
  the six panel probes, so module 09 has no RefSeq-scale coverage for the other
  candidates — and that figure is the **first** criterion in §3 of the design
  rules. Module 09 handles the gap correctly, falling back to design-set coverage,
  but the panel then gets chosen without its stated primary criterion (D107).
- **Module 17 also runs twice, for the same reason.** The first pass measures the
  six panel crRNAs; module 21 then adds a second crRNA per channel, and module 17
  knows how to measure the cocktail but on the first pass it does not yet exist.
  Without the second pass, the RefSeq-scale coverage in the report is the first
  guide alone — 89.69 % for *tcdA* — rather than what the pair reaches (D104).
- **Module 10 does not read the exclusion base**; module 11 does. Change the
  exclusion species and module 11 needs re-running, module 10 does not.
- **Module 08 caches its database.** Adding species to the config and re-running
  it screens against the old database and says so — `base de exclusión ya
  construida: N especies`. Pass `--rebuild`, or the result will look exactly like
  a change that did nothing (D103).

## What each module leaves behind

Every module writes to `data/<nn>_<name>/` and prints a summary to stderr. The
files worth opening are these:

| Module | Key output | What to look at |
|---|---|---|
| 01 | `calidad.tsv`, `manifest.tsv` | 15 of 329 assemblies fall below a common quality filter and are deliberately kept (D35) |
| 03 | `<gene>.fasta`, report | exclusions per gene, split into pseudogene and wrong-product (D29) |
| 04 | `summary.tsv` | identical columns and 28 nt windows identical across all strains |
| 06 | `targets.tsv` | ADAPT candidates, 46 of them |
| 07 | `oligos.tsv` | every candidate's oligos, coverage, GC, homopolymers |
| 08 | `specificity.tsv` | spacer margin and spurious amplicons per candidate; `RIESGO` verdicts |
| 09 | `report.md`, `report.html`, `sintesis.tsv`, `alternativas.tsv` | **the panel**, with what was discarded and why. `sintesis.tsv` is the order sheet; `alternativas.tsv` holds the three best candidates per gene, in order, with the oligos and a warning column |
| 13 | `folding.tsv` | hairpin conserved, spacer free, spacer-repeat cross-pairing |
| 14 | `holdout.tsv` | coverage on 150 assemblies the design never saw, plus ADAPT's own metric |
| 16 | `subtipos.tsv` | coverage per *sequence* group rather than per clade: *tcdB*'s diversity does not follow the strain phylogeny (Shen 2020), so a panel validated by clade can still miss a divergent allele |
| 17 | `cobertura.tsv`, `fallos.tsv` | coverage over the RefSeq set — 3,547 assemblies fetched, 51 unreadable, and 3,134 carrying *gluD*, which is the figure quoted as the set's size because it is the largest denominator any channel has — plus every genome where the site changed |
| 18 | `amplicones.tsv`, `dimeros.tsv` | primer pairs that could amplify in the 78 exclusion species; dimer ranking |
| 20 | `manifiesto.json` | versions, accessions, date, SHA-256 of the result files, commit |
| 22 | `docs/reports/validation_report.md` | every validation figure in one place, versioned in the repository |
| 23 | `sequences/` | the sequences, gathered and ordered for the bench, with `LEEME.md` as inventory. Not versioned |
| 24 | `cepas.tsv`, `resumen.md` | one row per strain with its full metadata, and the set summarised for a methods section |
| 25 | `docs/figures/` | nine figures in PDF and PNG, versioned |
| 26 | `dominios.tsv` | UniProt domain boundaries per gene, in amino acids and in CDS nucleotides |
| 27 | `docs/reports/full_report.md` | the long-form report, versioned |
| 28 | `docs/panel/` | **the oligos themselves**, versioned: `oligos.tsv` to order from, `alternatives.tsv`, and a readable `README.md` |
| 29 | `data/29_primedrpa/contraste.tsv` | the PrimedRPA cross-check, with `motivo_si_no_coincide`: 6 of 13 primers are 38 nt and were outside its 32-nt search, 7 are the same length at another position (D157) |
| 30 | `docs/reports/activity_features.md` | activity features across the 46 candidates: ADAPT is blind to homopolymers |
| 31 | `docs/reports/fu_activity.md` | the trained model's verdict: *cdtB* stays at rank 2, which reverses the recommendation module 30 raised |
| 32 | `docs/reports/clade_coverage.md` | coverage per clade: the divergent lineage is covered as well as the named ones, and *gluD* holds at 100 % across all three |
| 41 | `data/41_site_paralogs/paralogos_de_sitio.tsv` | each probe against its own gene's prevalence: the cdtB cocktail site reads +50.78 pp, every other probe +0.00 |
| 42 | `data/42_annotated_pseudogenes/pseudogenes_anotados.tsv` | probes inside annotated pseudogenes, split into the gene broken in that strain and another locus entirely; *tcdC* reads broken in about 38 % of assemblies (D151) |
| 33 | `data/33_toxinotype/por_toxinotipo.tsv` | coverage by identity stratum: 100 % down to 95 % identity, 46/50 at the 85–95 % divergent edge of *tcdB* |
| 34 | `data/34_panel_dimers/dimeros.tsv`, `amplicones.tsv` | 300 oligo pairs with ΔG and 3'-end involvement, and the folding energy of all 46 amplicons |
| 35 | `data/35_crrna_interference/pares_crrna.tsv`, `reportero.tsv` | dimer fraction of all 55 crRNA pairs at 45 nM, and each spacer against the reporter |
| 36 | `data/36_mismatch_tolerance/tolerancia.tsv`, `desajustes.tsv` | coverage with 0, ≤1 and ≤2 mismatches, and where each mismatch falls in the spacer |
| 21 | `coctel.tsv` | each gene's second crRNA and what it adds |

`data/` is excluded from version control in full: it holds the downloaded
genomes and every intermediate file, which the pipeline rebuilds. The panel
itself is published, in `docs/panel/` (D61).

## If something fails

- **A tool is missing.** `run_all.sh` names it and stops. Activate the
  environment; if it is `primer3_core`, note that module 18's dimer analysis is
  the only step that needs it.
- **ADAPT is not found.** Module 06 looks for `design.py` on the `PATH` and in
  the two usual conda prefixes, then stops with that message. Pass
  `--adapt-bin /path/to/design.py`. Do not activate the `adapt` environment for
  the whole run: it conflicts with the main one, which is why they are
  separate.
- **Module 06 looks hung.** It is not: designing on *tcdA* and *tcdB* (~8 kb
  genes) is the slowest step in the pipeline. It prints progress per gene.
- **`no space left on device` during module 17.** It downloads genomes in
  batches and deletes each batch, but needs headroom. Lower `--lote` or free
  space; `data/08_specificity` and `data/14_holdout` are safe to delete and are
  rebuilt on demand.
- **Coverage figures differ from the ones in this README.** Expected if the
  download date differs: RefSeq grows. `data/20_provenance/manifiesto.json`
  records the date and accessions these numbers come from (D43).

## Pipeline

| Module | Function |
|---|---|
| `01_download.py` | Retrieve and curate assemblies from NCBI Datasets |
| `02_typing.py` | Assign clade from *tcdB* sequence similarity |
| `03_extract_cds.py` | Extract and validate target CDS (ORF integrity, identity) |
| `04_align.py` | Multiple alignment (MAFFT) and per-window conservation |
| `05_accessibility.py` | Target RNA accessibility (RNAplfold) |
| `06_design.py` | Guide design with ADAPT in `complete-targets` mode |
| `07_oligos.py` | RT-RPA primers with T7 promoter; four geometric checks |
| `08_specificity.py` | Cross-reactivity against an exclusion database (BLAST+) |
| `09_report.py` | Panel selection and synthesis list |
| `10_discriminant.py` | RT027-discriminating crRNA on *tcdC*, with Leski et al. activity descriptors |
| `11_control.py` | Internal 16S control, with `barrnap` fallback |
| `12_controls.py` | Synthetic templates for the pilot run |
| `13_folding.py` | crRNA secondary structure (RNAfold) |
| `14_holdout.py` | Validation on assemblies excluded from design |
| `15_16S_catalog.py` | 16S control against 27,657 NCBI type-strain sequences |
| `16_subtypes.py` | Coverage per nucleotide-sequence group, independent of clade |
| `17_refseq_scale.py` | Panel validation against every quality-filtered RefSeq assembly |
| `18_amplicon_insilico.py` | In silico amplification of primer *pairs* against the exclusion set; primer dimers |
| `19_paralogs.py` | Paralogs of the target genes within the genome itself; cross-recognition between channels |
| `20_provenance.py` | Reproducibility manifest: tool versions, accessions, download date, file digests |
| `22_public_report.py` | Gathers the validation figures from the modules that measured them into `docs/reports/validation_report.md`, with no sequences |
| `23_package.py` | Collects the design's sequences and their annexes into `sequences/`, one folder per subject, with an inventory |
| `24_strain_metadata.py` | Strain, country, year, host, BioSample and sequencing technology of every assembly, from NCBI |
| `25_figures.py` | Publication-ready figures of each measured step, in PDF and PNG |
| `26_domains.py` | Functional domains of each panel protein, from UniProt, converted to CDS coordinates |
| `27_full_report.py` | The detailed report: the whole argument in order, citing the figure and the decision behind each claim |
| `28_publish_panel.py` | Writes the panel's oligos into `docs/panel/`, as a TSV to order from and a readable document |
| `29_primedrpa_crosscheck.py` | Cross-checks the panel's primers against PrimedRPA, the tool the field uses, and measures dimerisation with its own criterion |
| `30_activity_features.py` | Measures the feature families that carry Cas13a activity prediction across all 34 eligible candidates, beside ADAPT's own score |
| `31_fu_activity.py` | Scores the candidates with the dual-branch model of Fu et al. 2025, trained locally because the authors publish architecture and data but not weights |
| `32_clade_coverage.py` | Breaks coverage down by *tcdB* clade, because an aggregate figure can hide a small lineage entirely |
| `33_toxinotype_check.py` | Checks the *tcdA* and *tcdB* sites against NCBI sequences outside this project's genome set, stratified by identity to the reference gene |
| `34_panel_dimers.py` | The panel-wide dimer matrix AOAC Appendix Q asks for: every oligo against every other, with DNA parameters and 3'-end involvement, plus each amplicon's folding |
| `35_crrna_interference.py` | The checks that belong to Cas13a rather than PCR: whether a spacer could cleave the reporter in cis, and crRNA dimerisation as an equilibrium fraction at assay concentration |
| `36_mismatch_tolerance.py` | How much of the reported coverage gap is a single mismatch, and whether it falls in a region Cas13a does not forgive |
| `21_cocktail.py` | A second crRNA per gene, inside the existing amplicon: rescue where the first one misses isolates, backup everywhere else. Where no window qualifies, it reports the alternative amplicons instead |

---

## Panel

Six targets, with *tcdB* as the primary toxigenicity marker and *gluD* as the
species marker. Every gene carries a second crRNA. In five of them it sits
inside the same amplicon and shares its primers, costing one oligo: rescue where
the first one leaves isolates uncovered, backup for the channel everywhere else.
*gluD* is the exception: no window in its amplicon clears margin, hairpin and
flanking site at once. A second channel for it, in a separate amplicon with its
own primers, was built and measured and then withdrawn — it buys no coverage at
all, since the single genome its first channel misses is missed by the second too
(D50). It is listed instead as that gene's third-choice candidate, which is the
cheap way to keep it available (D51).

**The panel has no second crRNA in any channel, and that is a conclusion rather
than an omission.** A cocktail must sit inside the same amplicon to share its
primers, and a 92-nt amplicon is 32 nt of forward primer, 28 of site and 32 of
reverse: the only interior position is the one the panel's own site occupies.
Every cocktail published before D177 was either inside a primer footprint — where
the primer, not the gene, guarantees the sequence — or kept alive by a folding
filter that rejected those footprint sites for an unrelated reason. A channel
whose crRNA fails at the bench therefore has **no backup**; getting one means a
second amplicon with its own primer pair, which is a second channel and two more
oligos.

**Twenty-two oligos in total**: 6 crRNA, 14 primers and the two of the 16S
internal control, which module 28 adds when it publishes (D147); module 46's
order sheet adds the reporter, for 23 (D172). Priority order and rationale in
D06, D28, D47 and D48.

| Target | Role | Coverage |
|---|---|---|
| *tcdB* | Primary marker; irreplaceable, since A⁻B⁺ isolates exist | 274/274 with the second crRNA |
| *tcdA* | Recommended alongside *tcdB* by clinical literature | 242/242 |
| *gluD* | Species marker; the GDH antigen used by clinical screening assays | 329/329 |
| *tcdC* | Basis of the ribotype 027 discriminating crRNA | 269/269 |
| *cdtA* | Binary toxin, hypervirulence marker | 111/111 with the second crRNA |
| *cdtB* | Binary toxin, hypervirulence marker | 112/112 |

Coverage is the number of assemblies carrying the target site among those that
carry the gene at all. Absent genes reflect biology — non-toxigenic strains,
strains without the CdtLoc — not detection failure.

---

## Validation

| Check | Result |
|---|---|
| Assemblies used for design | 329 (312 filtered, 12 Chilean, 5 anchors) |
| Assembly quality (CheckM + ANI, from NCBI) | median completeness 98.9%, contamination 0.4%; 15/329 below a standard filter, declared not removed (D35) |
| Candidate designs passing all geometric checks | 46/46 |
| Designs with specificity risk | 6, against a 78-species exclusion set |
| Independent holdout assemblies | 150, none used in design |
| Holdout detection of target site, given the gene | 1.000 for five genes, 0.992 for *tcdB* |
| Synthetic templates | 10, no failures, primer sets mutually orthogonal |
| Alternatives per gene | **all** that pass the hard filters, ranked by the same criterion as the panel, each with an explicit caveat: 10 for *cdtB*, 8 for *tcdA*, 5 for *cdtA*, 4 for *gluD* and *tcdB*, 3 for *tcdC* (module 09) |
| Sequence-group coverage (module 16) | *cdtB*, *gluD*, *tcdA* and *tcdC* cover every group. *tcdB*'s first crRNA misses a group of 7 and one singleton, and *cdtA*'s misses one sequence of a group of 38; both genes' second crRNA covers what the first leaves out |
| RefSeq-scale coverage (module 17) | 3,134 unseen assemblies; 44 site failures with the first crRNA of each gene, 20 once the second crRNA are counted |
| In-silico amplification against the exclusion set (module 18) | no spurious amplicon in any of the 78 species, across all 15 primers |
| Cross-reactivity between channels (module 19) | no crRNA within 8 mismatches of a gene other than its own |
| Unit tests | 39 with data present, all passing. Eight of them re-check the panel's scientific coherence against the decisions that justify it, and skip themselves in a fresh clone, where 31 run |
| Negative control for the template validator | detects 4/4 deliberately broken inputs |

The 16S internal control was additionally checked against the NCBI curated
type-strain database (module 15). Three species out of 27,657 sequences carry
the crRNA site together with both primers; two of them are not *C. difficile*.
The control is therefore sound as a reaction control, and is **not** claimed to
confirm species identity — that role is served by *gluD* (D33, D47).

---

## Scale validation

The panel is validated against **3,134 RefSeq assemblies the pipeline had never
seen** — ten times the design set — after filtering for assembly quality
(completeness >= 95%, contamination <= 5%, ANI taxonomy check passed).
Contig-level assemblies are excluded: 34,455 of the 38,624 public assemblies are
fragmented drafts in which a target gene may be split across contigs, which would
score an assembly defect as a design failure. The design set makes one deliberate
exception: its 12 Chilean isolates are all contig-level, and they are included
because they are the project's own target population — excluding them would mean
designing for *C. difficile* everywhere except where the assay is meant to run.

Coverage separates the two reasons a genome yields no signal: the gene is absent
(non-toxigenic strain, or no binary toxin locus), which is not a failure, from
the gene being present with an altered target site, which is. Gene presence is
voted on by **all 46 candidate designs** of the gene, whether or not they are the
ones being measured, so that the denominator never depends on the design under
test — at least one third must find the gene, and a primer pair counts only when
both primers are present.

Getting this wrong is easy and silent, and it was got wrong four times. Three
early formulations each produced plausible but false numbers, one crediting a
design with 100% coverage that in fact ranks seventh of ten in its gene (D38,
D39). A fourth survived longer: with one probe per gene, a genome where that
design failed left the denominator instead of counting as a failure, so the
design that covered worst scored best. Under it *tcdB* read 100.00% where the
honest figure is 98.64%, and the panel's failures read 22 where they are 47
(D46, D47). The figures below are measured with the independent denominator.

| Gene | Genomes with the gene | Site intact | Coverage |
|---|---|---|---|
| *cdtA* | 705 | 705 | 100.00% |
| *cdtB* | 710 | 707 | 99.58% |
| *gluD* | 3,132 | 3,131 | 99.97% |
| *tcdA* | 2,715 | 2,713 | 99.93% (**99.96%** with the second crRNA) |
| *tcdC* | 2,719 | 2,714 | 99.82% (**99.89%** with the second crRNA) |
| *tcdB* | 2,720 | 2,683 | 98.64% (**99.38%** with the second crRNA) |

Scale validation drove two rounds of change. It first replaced three designs,
halving total failures from 94 to 47: at 329 genomes the *cdtB* design scored
112/112 and looked settled, while at scale it lost 27 genomes. Expanding the
exclusion set (D45) then shifted the specificity margins, and the selection rule
picked a different *cdtB* candidate — same coverage, margin 8 instead of 4.
Revalidating that panel exposed a counting defect of my own: the gene-presence
test accepted a **single** primer as evidence, and without both there is no
amplicon (D46). With it fixed, total failures fall from 47 to **22**, and the
*cdtA*/*cdtB* denominators agree (705 and 708) as they must for two halves of one
locus. Only *cdtB* changed design, so every other gene's improvement comes from
the corrected count alone. All six crRNAs retain an intact repeat hairpin.

Scale coverage enters selection ahead of every other criterion, in half-point
bands so a one- or two-genome difference cannot outweigh specificity margin. The
margin itself saturates at 5 mismatches: no published Cas13a activity model
discriminates beyond four, so treating a margin of 9 as better than 8 would let
surplus headroom outweigh a five-base homopolymer in a primer, which has a known
effect (D38).

## Candidates per gene

The panel takes one design per gene, but the report lists **every candidate that
passes the hard filters**, in the order the panel's own criterion ranks them,
with the oligos in `data/09_report/alternativas.tsv`. How many there are is
itself a fact about the gene, so the list is not capped:

| Gene | ADAPT candidates | Eligible | Dropped for specificity risk | Dropped for low margin |
|---|---|---|---|---|
| *cdtB* | 10 | **10** | 0 | 0 |
| *tcdA* | 10 | **8** | 0 | 2 |
| *cdtA* | 5 | **5** | 0 | 0 |
| *gluD* | 6 | **4** | 1 | 1 |
| *tcdB* | 10 | **4** | 4 | 2 |
| *tcdC* | 3 | **3** | 0 | 0 |
| *tpiA* | 2 | **0** | 1 | 1 |

Two rows explain decisions taken elsewhere in this document. *tcdB* loses four
candidates to specificity risk because it is homologous to *tcsL* in
*Paeniclostridium sordellii*, and the regions ADAPT picks for being conserved
within *C. difficile* tend to be conserved between the two genes as well (D18).
And *tpiA* has **no eligible candidate at all** against the 78-species exclusion
set — one flagged as risky, one below the margin — which is why the species
control is *gluD* (D47).

Each row of the alternatives table carries a caveat column, because an
alternative gets ordered by reading its own row rather than the rest of the
report. It is not decoration: *tcdA*'s second-ranked candidate matches the first
on coverage at scale and has **a hairpin at 0%**, and *cdtA*'s and *gluD*'s
second options sit at 44% (D52).

Where a gene has few candidates, that is what ADAPT found and what the filters
let through — not a parameter waiting to be loosened. The discarded ones fail
either because a primer pair amplifies in an exclusion species and the spacer
recognises the product, or because the spacer sits closer than three mismatches
to a neighbouring species. Neither is recoverable by tuning.

## The sequences, gathered for the bench

The pipeline scatters what it produces across `data/NN_*/`, which suits debugging
and not working: whoever orders the oligos or repeats the design has to know
which module to look in. Module 23 collects it into `sequences/`, one folder per
subject, with `LEEME.md` as inventory:

| Folder | Holds |
|---|---|
| `1_panel/` | the oligos to order, and the full report with their sequences and positions |
| `2_candidatos/` | every eligible candidate per gene with its sequences, plus all 46 designs, their specificity and their folding |
| `3_controles/` | the synthetic templates: one positive per channel, the allele negative and the species negative |
| `4_diseno/` | **what the design was made from**: the validated CDS of each gene, one per isolate, and their MAFFT alignments |
| `5_procedencia/` | accessions, assembly quality, clade per isolate, tool versions and download date |
| `6_validacion/` | the raw validation data, assembly by assembly, behind the figures in the reports |

`4_diseno/` is the folder to start from to redo the design or check a
conservation claim: the complete genomes are 151 MB and are re-downloaded by
module 01, but the extracted CDS are what every later step actually works on.

```bash
python3 workflow/23_package.py
```

**The folder is not in the repository.** It carries the panel's oligos and this
repository is public, so `.gitignore` excludes it; the code that builds it is
versioned, which is what makes it reproducible. The inventory names every file,
what it is for and which module produced it, and says so explicitly when a file
is missing rather than leaving a silent gap (D53).

## Repository layout

```
config/      the pipeline's parameters, with the reasoning in comments
workflow/    25 modules, numbered in execution order
tests/       31 unit tests, including deliberately broken inputs
env/         the two conda environments (ADAPT needs its own)
docs/        DECISIONS.md, plus generated material:
  reports/     design and validation reports, regenerated by the pipeline
  figures/     seven figures in PDF and PNG
data/        everything the pipeline computes — not versioned
sequences/   the sequences gathered for the bench — not versioned
```

The split is by what the file is for, not by what produced it. `docs/` holds
what a reader needs: the decision log, written by hand, and the panel, figures
and reports.

**Three of the seven reports are regenerated from the data and cannot drift from
it** — `design_report.md`, `validation_report.md` and `full_report.md`, written
by modules 09, 22 and 27. **The other four are one-off analyses, written by hand
on a stated data set**, and each says so in its own header:
`primedrpa_crosscheck.md`, `activity_features.md`, `fu_activity.md` and
`clade_coverage.md`. Their numbers come from modules that do run (29 to 32) and
whose output is in `data/`, but the prose around them is not regenerated, so a
change in the panel would leave them stale until someone updates them. Where one
has already been overtaken, it says so at the top rather than quietly
contradicting a later decision.

`data/` and `sequences/` stay out of version control because they are gigabytes
the pipeline can rebuild, not because of what they contain (D61).

## The strains, with their metadata

Every assembly used is recorded with its accession, and module 24 adds what a
methods section needs: strain name, country, collection date, host, BioSample,
BioProject, assembly level, sequencing technology and submitter, cross-referenced
with the clade from module 02 and the quality metrics from module 01.

| | |
|---|---|
| Assemblies | 329 |
| With a strain name | 286 |
| With country of origin | 325 |
| With a collection date | 320 (1935–2026) |
| Countries | South Korea 80, USA 65, Germany 55, Indonesia 17, UK 14, China 14, **Chile 12**, Ghana 12, and others |
| Host | *Homo sapiens* 247, dog 24, horse 2, pig 2 |
| Assembly level | 278 complete, 39 chromosome, 12 contig |

The twelve contig-level assemblies are exactly the twelve Chilean isolates, kept
on purpose: they are the population the assay is meant to run on (D54). One row
per strain in `data/24_strain_metadata/cepas.tsv`, and the set summarised in
`resumen.md` alongside it.

## Figures

Thirteen figures in `docs/figures/`, each drawn from the same files the reports
cite, in PDF (vector) and PNG at **600 dpi**. The nine numbered `fig1`-`fig9` are
the result set, deliberately cut from eleven: two answered the same question and
two others spent a whole panel on six numbers the table already gives (D57). Four
more were added later and do a different job:

| Figure | Shows | Module |
|---|---|---|
| `fig0_workflow` | the pipeline in seven stages, for situating the method | 43 |
| `fig10_validation_map` | **what a reviewer needs before synthesis**: amplicon to scale with its CDS coordinates, the three ordered oligos inside it, the full crRNA, the PFS, and any overlap between the site and a primer | 44 |
| `fig11_pipeline_detail` | the design path step by step, in execution order, with what each module produces and checks | 45 |
| `fig12_graphical_abstract` | the one-look summary: assay chain, channels, scope | 45 |

All of them follow the journal conventions set in D155: Nature column widths,
6-7 pt type, `fonttype 42` so the PDFs carry live text, and the **Okabe-Ito**
palette, which passes the colourblind-safety checks the previous one failed.
Every number in them is read from the run's files, never written into the script
(D150).

| Figure | Shows |
|---|---|
| `fig1_strain_set` | where the strains come from and when they were isolated |
| `fig2_toxin_loci` | the PaLoc and CdtLoc to scale, with every gene oriented and each channel's target marked |
| `fig3_target_map` | where every candidate falls along its gene, with the chosen one highlighted |
| `fig4_coverage_vs_specificity` | each candidate by coverage and margin — why the criterion cannot be a weighted sum |
| `fig5_crrna_folding` | the repeat hairpin against the free spacer, per candidate |
| `fig6_variation_per_gene` | polymorphic sites per 100 nt along each gene, with the amplicon and crRNA site marked |
| `fig7_candidates_per_gene` | how many candidates survive the filters, and to which filter the rest fall |
| `fig8_site_haplotypes` | every haplotype of each chosen site, coloured by nucleotide where they differ |
| `fig9_protein_domains` | UniProt's annotated regions, with every candidate and the panel's target on them |

Four of them carry an argument the tables cannot:

- **`fig6`** puts the genes side by side: *tcdB* is **16% polymorphic** with
  peaks of 37 variable sites per 100 nt, against 3-5% for the rest. That one
  picture explains why it has four eligible candidates where *cdtB* has ten.
- **`fig8`** is the alignment reduced to what matters. Four of the six chosen
  sites have **a single haplotype across the whole set** — every isolate
  identical — and only *cdtA* and *tcdB* vary, at one position each. Those
  positions are coloured by nucleotide; the rest of the site is not, so the
  figure shows the variation without publishing the sequence.
- **`fig9`** puts the targets on the protein. *tcdB*'s sits in the **CROPS
  repeats**, the most variable part of the gene and the region subtyping
  schemes are built on — which is the structural reason behind its coverage
  being the lowest in the panel.
- **`fig4`** shows designs with perfect coverage sitting at margin zero, so the
  two criteria cannot be traded against each other.

None shows a sequence: only positions, measurements, and the bases at positions
that vary. That is why this folder is versioned.

## Published reports

Three documents in `docs/reports/` are generated by the pipeline and versioned
here, so the analysis can be reviewed without running anything:

- **`design_report.md`** — the panel itself: targets, the map along each gene,
  every eligible candidate with its figures, why the rest were discarded, and
  what to settle before synthesis.
- **`validation_report.md`** — every validation figure gathered from the module
  that measured it: holdout, RefSeq scale, sequence groups, in silico
  amplification, cross-recognition between channels, protein domains, and
  provenance.
- **`full_report.md`** — the long version, for someone picking this up cold:
  what the assay has to do, what was designed, how it was checked, what is known
  to be weak and what the bench still has to settle — citing the figure that
  shows each point and the decision that settled it.

None of them lists the oligos in full; those have a place of their own, in
[`docs/panel/`](docs/panel/), with the alternatives beside them (D61).

- **`assay_chain.md`** — the assay chain verified link by link,
  from the T7 promoter to the spacer that reads the transcript (module 47).
- **`commitments.md`** — each project commitment with the file that
  evidences it, and a statement of what cannot be checked (module 48).

## Limitations

- **Nothing has been tested in the laboratory.** All activity values are
  predictions, and no in-silico check is evidence that the assay works.
- **Two methodological departures from the proposal, both defensible, both
  worth stating in any write-up.** The proposal specifies comparative genomics
  *"a través del servidor RAST"*; this pipeline used BLAST against its own
  78-species exclusion set, which is wider but not what the document says. And
  the proposal lists *cdtA/B* as one channel while the panel gives each its own
  (D168). Everything else the document fixes — the direct repeat, the T7
  promoter, the 28-nt protospacer, the crRNA as reverse complement of the
  transcript, the 16S species control — matches character for character, and
  module 48 checks it on every run.
- **The position rules come from a different orthologue.** The HEPN switch at
  spacer positions 5-8 and the central seed at 9-16 govern the whole ranking, and
  they were characterised in **LbuCas13a** (Molina Vargas et al. 2024,
  [DOI](https://doi.org/10.1093/nar/gkad1132), says so in its own abstract). This
  assay uses **LwaCas13a**, from `pC013-huLwCas13a`. They are distinct Cas13a
  orthologues and no published work establishes that the map of sensitive
  positions transfers between them. The pipeline assumes it does; the bench can
  disprove it (D160).
- **The panel reports sequence, not protein.** A *tcdC* positive says the gene or
  its remnant is there, not that a functional anti-sigma factor is: *tcdC* is
  annotated `/pseudo` in about 38 % of strains by two independent measurements
  (D151). For *tcdB* and *gluD* the distinction is nearly academic; for *tcdC* it
  applies to most isolates.
- **About 8 % of divergent *tcdB* escapes the panel**, measured two ways: 4 of 50
  NCBI sequences in the 85-95 % identity stratum (module 33) and the eight cryptic
  *Clostridioides* clades of D102, which carry complete *tcdB* at 88-91 % and are
  seen by no channel. Those isolates would be reported non-toxigenic.
- **No channel has a second crRNA**, so a crRNA that fails at the bench leaves
  its channel silent. A backup has to sit inside the same amplicon to share the
  primers, and a 92-nt amplicon has no interior position free (D177). Getting one
  means a second amplicon with its own primer pair.
- **A probe can be conserved for the wrong reason, and two specificity modules
  will not see it.** `cdtB_crRNA_b`, published for two commits, hit a site in 82 %
  of strains while the CDT locus is in 28 %: it fell in the truncated CdtLoc
  remnant annotated "iota toxin protein Ib" (D132, D134). Module 08 compares
  against other species and module 19 against the other target genes; neither
  looks at the gene's own prevalence. **Module 41 does, and must be run before any
  order.**
- **Target RNA accessibility is unvalidated.** No published study relates
  RNAplfold, or any accessibility measure, to Cas13a cleavage rate or to assay
  limit of detection; ADAPT's own best-performing model used raw sequence with
  no structural input. Here accessibility is the last tie-breaker only, and
  predicted accessibility and predicted activity are nearly independent in this
  dataset (r = 0.137) (D24).
- crRNA folding is predicted for the free RNA. In the reaction the crRNA is
  bound to the protein, which imposes its own conformation, so folding warnings
  are advisory (D26, D08).
- The binary-toxin locus (*cdtA*, *cdtB*) is present in only a minority of
  isolates — 40 of the 150 holdout assemblies and 23% of RefSeq — and is
  frequently a pseudogene. Module 03 distinguishes pseudogene fragments from
  unrelated genes carrying the same annotated product (D29). Coverage for these
  two genes is therefore reported over the genomes that carry the locus, not
  over all genomes.
- Five of the thirteen panel primers fall below the 30% GC that vendors
  recommend, and one carries a homopolymer of five bases. This is
  expected in a 28.9% GC genome and is reported rather than filtered: raising
  the floor would leave much of the genome without primers. The affected
  primers are named in the output so the first suspect is known if one
  underperforms (D36).
- **The species control was the panel's weak point; changing the gene removed
  it.** Against the 78-species exclusion set, the former *tpiA* control produced
  all nine spurious amplicons, every one of them inside Peptostreptococcaceae,
  and in two species its crRNA sat at three mismatches. Replacing it with *gluD*
  leaves **no spurious amplicon in any of the 78 species** and raises the worst
  margin from 3 to 4. *Romboutsia hominis* and *R. maritimum* remain useful
  negative controls for the pilot, but they are no longer a known weakness
  (D45, D47).
- No published threshold for primer-dimer free energy exists for RPA; the
  figures reported by module 18 are ranked and named, not filtered (D41).
- The exclusion database covers 78 species, the whole of Peptostreptococcaceae included (D45). For the protein-coding targets this
  is adequate; the 16S control required the far larger type-strain comparison
  described above.
- ***tcdC* expression is a real risk for the RT027 discriminant.** *tcdC* is a
  negative regulator of the PaLoc and is expressed at much lower levels than the
  toxins. Because the assay starts from RNA, its transcript may be harder to
  detect than those of *tcdA* or *tcdB*. If signal proves insufficient, the
  fallback is to build the discriminant on a *tcdB* site, which is far more
  highly expressed, though no ribotype difference there is as clean as the
  *tcdC* position 524 SNP. Only a pilot run can settle this.

---

## Against what the project committed to

The funded project commits to *"multiplexación con 4 crRNAs"* aimed at the
*tcdA*, *tcdB* and *cdtAB* transcripts and at the *tcdC* regulator, plus *"un
crRNA como control interno de especie"*.

**Module 48 checks this against the files and writes
[`docs/reports/commitments.md`](docs/reports/commitments.md)** — the table below
is a summary of what it computes, not a separate claim maintained by hand. It
also states what it cannot check: the project document is not in this repository,
so what is verified is the list of commitments as this README and the config
record them, which is a paraphrase (D167).

Where each commitment stands, in silico:

| Commitment | Status |
|---|---|
| crRNA for *tcdB* | **done** — in the panel, 271/274 in the design set, 99.38% at RefSeq scale with its second crRNA |
| crRNA for *tcdA* | **done** — 242/242, 99.93% at scale |
| crRNA for *cdtA*/*cdtB* | **done** — both channels, 100% and 99.58% at scale |
| crRNA discriminating RT027 | **done** — built on the position-117 deletion with a synthetic mismatch at spacer position 5, verified against both alleles (D05, D10, D40) |
| Internal species control | **done, on a different gene than proposed** — the project named 16S; the type-strain comparison showed its crRNA does not distinguish *Romboutsia hominis*, a human gut commensal, so species confirmation moved to *gluD* (D33, D47). 16S remains designed and measured as a reaction control |
| RT-RPA primers with T7 | **done** — 15 primers (12 crRNA and 15 primers make up the 27 oligos), every forward carrying the promoter, every amplicon 92-149 nt |
| Synthetic templates for the pilot | **done** — 10 templates including the allele negative and the species negative (D25) |

**The commitment is met, with two departures that should be stated rather than
glossed.** Six channels instead of the four promised, because *cdtA* and *cdtB*
were given one each where the project asked for one between them — a defensible
improvement, but a change to what was funded. And the 16S internal control was
designed and validated from the start yet **was not in the synthesis list until
D147**: the panel carried a species marker the project did not ask for (*gluD*,
D47) and lacked the inhibition control it did.

Validated on 3,134 RefSeq genomes and 23,544 from AllTheBacteria, none of which
the design saw.

What the project promises that **this repository cannot deliver** is equally
worth stating. Sensitivity, specificity and limit of detection are experimental
quantities; nothing here measures them. The positivity threshold comes from the
bench (D25). Interference between co-incubated crRNA is unmeasured in the
literature (D44). And the one thing a computer cannot check at all is whether
the enzyme in the tube behaves as the model trained on Lassa virus says it will.

## What to run on a machine with more memory

Everything here was built in a container with 4 cores, 15 GB of RAM and about
45 GB of free disk. One improvement is out of reach at that size and would
change what the specificity claim is worth:

**Replace the hand-picked exclusion database with a human gut catalogue.**
Specificity is currently measured against 78 species: the three carrying
homologues of the clostridial toxins, and the whole of Peptostreptococcaceae
(D17, D45). That covers the organisms whose *genes* resemble the targets, but
not the organisms that are actually in the sample. The matrix is faeces, and the
risk the assay has to survive is a commensal giving signal — which is exactly
what module 18 found for the old *tpiA* control, with nine spurious amplicons,
every one of them a gut relative (D45).

The catalogue for that is **UHGG**, the Unified Human Gastrointestinal Genome
collection: 204,938 non-redundant genomes from **4,644 gut prokaryotes**, of
which more than 70% have no cultured representative (Almeida et al. 2021, *Nat
Biotechnol* 39:105-114, [doi:10.1038/s41587-020-0603-3](https://doi.org/10.1038/s41587-020-0603-3),
PMID 32690973). Going from 78 species to 4,644 — including the majority that
cannot be cultured and therefore never appear in a hand-picked list — turns the
specificity claim from "does not cross-react with its relatives" into "does not
cross-react with the gut".

Why it needs the bigger machine: a BLAST database over the species
representatives is tens of gigabytes before the pairwise work begins, and both
module 08 and module 18 would run every oligo and every primer pair against it.
Neither fits in 45 GB of free disk; the attempt to use `nt_prok` was abandoned
for the same reason, at 120 GB against 45 free (D45).

**One thing that must not be forgotten when doing it**, and it is the kind of
error that produces a clean, wrong answer rather than a crash: **UHGG contains
*Clostridioides difficile***, split by GTDB into two clusters
(`MGYG000002369` and `MGYG000002370`). Used as-is, every guide in the panel would
look non-specific because it would be hitting its own target. Both clusters have
to be removed, not just the first. The full reasoning is in D37, written in
advance precisely so that this would not be discovered the hard way.

## Future work

Three improvements were identified from the literature and deliberately left
undone, with the reason in each case.

**A defined guide cocktail — attempted and found impossible in this geometry
(module 21, D44, D177).** Three *tcdB* isolates of 274 do not carry the panel
site, and a second crRNA inside the same amplicon would reach them without extra
primers. It cannot be done: a 92-nt amplicon is 32 nt of forward primer, 28 of
site and 32 of reverse, so the only interior position is the one the panel's site
already occupies. Windows at the amplicon's ends do exist, but they fall inside a
primer footprint, where the primer rather than the gene guarantees the sequence —
no backup at all. The cocktails this project published before D177 were all of
that kind. A real second guide requires a second amplicon, which is a second
channel and two more oligos.

**A confirmatory screen against `nt_prok`.** The exclusion set is 29 hand-picked
species. The natural next tier is NCBI's `nt_prok` as a single confirmatory pass
over the final shortlist: 8,990,813 sequences and 128.9 GB uncompressed as of
2026-12-07. Useful but heavy, and it confirms rather than changes a design. A
lighter intermediate is a human gut catalogue — UHGG representatives, or
HumGut's 5,170-genome 95% identity set — with the caveat recorded in D37.

Interference between co-incubated crRNAs in a Cas13a reaction has not been
measured in any published study. That is a real gap in the literature, not an
omission here, and it bounds how far any multiplexing design can be validated in
silico.

---

## A methodological note for reviewers

When re-checking the RT027 discriminant, a hand-made check initially suggested
the RT027 allele was present in 61% of the remaining isolates, which would have
invalidated the crRNA. **The check was wrong, not the design.**

The cause: comparing position 524 across sequences of different lengths. *tcdC*
is 680 nt in RT027 and 699 nt in clade 1, so position 524 in one is not the same
base as position 524 in the other — deletions shift it by 19 nt. Done by
**sequence context** instead of by index, the result is correct: C in 66 of 67
isolates in the group and T in 202 of 202 outside it.

Module 10 compares by context, which is what makes it robust. Anyone reviewing
this design should do the same: **in a gene carrying indels, an absolute index
does not identify the same base in two different sequences.** This is the same
class of error as crossing coordinates between an alignment and an unaligned
sequence. It is pinned in `tests/test_common.py`.

---

## Documentation

- [`docs/DECISIONS.md`](docs/DECISIONS.md) — every design decision, its
  evidence and its citation (D01–D183)

---

## References

Verified in PubMed. Each entry notes where it is used.

**Platform and enzyme**

- Gootenberg JS, Abudayyeh OO, Lee JW, et al. Nucleic acid detection with
  CRISPR-Cas13a/C2c2. *Science* 2017;356:438–442.
  [doi:10.1126/science.aam9321](https://doi.org/10.1126/science.aam9321).
  PMID 28408723. — Platform basis; source of the LwCas13a choice, of the
  single-base discrimination rule (mutation at spacer position 3, synthetic
  mismatch at position 5; D05), and of 16S as a viable target on this platform.
- Abudayyeh OO, Gootenberg JS, Konermann S, et al. C2c2 is a single-component
  programmable RNA-guided RNA-targeting CRISPR effector. *Science*
  2016;353:aaf5573.
  [doi:10.1126/science.aaf5573](https://doi.org/10.1126/science.aaf5573).
  PMID 27256883.
- East-Seletsky A, O'Connell MR, Burstein D, Knott GJ, Doudna JA. RNA targeting
  by functionally orthogonal type VI-A CRISPR-Cas enzymes. *Mol Cell*
  2017;66:373–383.
  [doi:10.1016/j.molcel.2017.04.008](https://doi.org/10.1016/j.molcel.2017.04.008).
  PMID 28475872. — The Cas13a family splits into two functional groups
  recognising orthogonal crRNA sets, so a repeat is orthologue-specific; and
  pre-crRNA processing is not essential for ssRNA cleavage, which supports
  ordering a mature repeat (D08).
- Abudayyeh OO, Gootenberg JS, Essletzbichler P, et al. RNA targeting with
  CRISPR-Cas13a. *Nature* 2017;550:280–284.
  [doi:10.1038/nature24049](https://doi.org/10.1038/nature24049).
  PMID 28976959. — LwaCas13a the most effective of 15 orthologues; source of
  the 28 nt spacer length and of the T7 transcription route for crRNA (D08).
- Kellner MJ, Koob JG, Gootenberg JS, et al. SHERLOCK: nucleic acid detection
  with CRISPR nucleases. *Nat Protoc* 2019;14:2986–3012.
  [doi:10.1038/s41596-019-0210-2](https://doi.org/10.1038/s41596-019-0210-2).

**Design tools**

- Metsky HC, Welch NL, Pillai PP, et al. Designing sensitive viral diagnostics
  with machine learning. *Nat Biotechnol* 2022;40:1123–1131.
  [doi:10.1038/s41587-022-01213-5](https://doi.org/10.1038/s41587-022-01213-5).
  PMID 35241837. — ADAPT, used in module 06.
- Higgins M, Ravenhall M, Ward D, et al. PrimedRPA: primer design for
  recombinase polymerase amplification assays. *Bioinformatics*
  2019;35:682–684.
  [doi:10.1093/bioinformatics/bty701](https://doi.org/10.1093/bioinformatics/bty701).
  PMID 30101342. — Source of the RPA primer rules applied in module 07,
  including the preference for the smallest possible amplicon.
- Piepenburg O, Williams CH, Stemple DL, Armes NA. DNA detection using
  recombination proteins. *PLoS Biol* 2006;4:e204.
  [doi:10.1371/journal.pbio.0040204](https://doi.org/10.1371/journal.pbio.0040204).
  PMID 16756388.
- Katoh K, Standley DM. MAFFT multiple sequence alignment software version 7.
  *Mol Biol Evol* 2013;30:772–780.
  [doi:10.1093/molbev/mst010](https://doi.org/10.1093/molbev/mst010).
  PMID 23329690.
- Lorenz R, Bernhart SH, Höner zu Siederdissen C, et al. ViennaRNA Package 2.0.
  *Algorithms Mol Biol* 2011;6:26.
  [doi:10.1186/1748-7188-6-26](https://doi.org/10.1186/1748-7188-6-26).
  PMID 22115189.
- Bernhart SH, Hofacker IL, Stadler PF. Local RNA base pairing probabilities in
  large sequences. *Bioinformatics* 2006;22:614–615.
  [doi:10.1093/bioinformatics/btk014](https://doi.org/10.1093/bioinformatics/btk014).
  PMID 16368769.
- Schwengers O, Jelonek L, Dieckmann MA, et al. Bakta: rapid and standardized
  annotation of bacterial genomes via alignment-free sequence identification.
  *Microb Genom* 2021;7:000685.
  [doi:10.1099/mgen.0.000685](https://doi.org/10.1099/mgen.0.000685).
  PMID 34739369. — Evaluated and not adopted; see D31 for the measurements.

**Toxin sequence variation**

- Mansfield MJ, Tremblay BJ-M, Zeng J, et al. Phylogenomics of 8,839
  *Clostridioides difficile* genomes reveals recombination-driven evolution and
  diversification of toxin A and B. *PLoS Pathog* 2020;16:e1009181.
  [doi:10.1371/journal.ppat.1009181](https://doi.org/10.1371/journal.ppat.1009181).
  PMID 33370413. — TcdB diversifies by homologous recombination across its
  entire sequence; defines the A1–A7 / B1–B12 subtypes and states that toxin
  sequence variation poses major challenges for diagnostic assay development
  (D34).
- Shen E, Zhu K, Li D, et al. Subtyping analysis reveals new variants and
  accelerated evolution of *Clostridioides difficile* toxin B. *Commun Biol*
  2020;3:347.
  [doi:10.1038/s42003-020-1078-y](https://doi.org/10.1038/s42003-020-1078-y).
  PMID 32620855. — TcdB subtype distribution is not aligned with strain
  phylogeny; defines a separate B1–B8 scheme, **not interchangeable** with
  Mansfield's B1–B12 (D34).

**Clinical and microbiological basis**

- Lemee L, Dhalluin A, Testelin S, et al. Multiplex PCR targeting *tpi*
  (triose phosphate isomerase), *tcdA* (toxin A), and *tcdB* (toxin B) genes
  for toxigenic culture of *Clostridium difficile*. *J Clin Microbiol*
  2004;42:5710–5714.
  [doi:10.1128/JCM.42.12.5710-5714.2004](https://doi.org/10.1128/JCM.42.12.5710-5714.2004).
  PMID 15583303. — Establishes *tpi* as a species-specific marker, the original
  basis for the *tpiA* control that D47 replaced with *gluD* (D28).
- Kouhsari E, Douraghi M, Krutova M, et al. The rising threat of *Clostridium
  difficile* infection: a multicenter study in Iran. Evaluation of a multiplex
  real-time PCR targeting *gluD*, *tcdA*, *tcdB* and *cdtB* directly on stool.
  *Clin Lab* 2019;65(4).
  [doi:10.7754/Clin.Lab.2018.180735](https://doi.org/10.7754/Clin.Lab.2018.180735).
  PMID 30969066. — Validates, on 250 patients, the exact gene combination of
  this panel: 91.45 % sensitivity, 99.54 % specificity, 100 % analytical
  specificity against enteric and non-*C. difficile* strains. The reason the
  species control is *gluD* (D47).
- Davies KA, Davis GL, Barbut F, et al. Diagnostic performance of the Vidas
  *C. difficile* GDH assay as the first step of a two-stage algorithm.
  *J Clin Microbiol* 2015;53:1840–1843.
  [doi:10.1128/JCM.00649-15](https://doi.org/10.1128/JCM.00649-15).
  PMID 25788549. — GDH, the product of *gluD*, as the screening step of the
  recommended two-stage algorithms: sensitivity above 93 %, 95 % agreement (D47).
- Kilic A, Alam MJ, Tisdel NL, et al. Multiplex real-time PCR method for
  simultaneous identification and toxigenic type characterization of
  *Clostridium difficile*. *Ann Lab Med* 2015;35:306–313.
  [doi:10.3343/alm.2015.35.3.306](https://doi.org/10.3343/alm.2015.35.3.306).
  PMID 25932438.
- Drudy D, Fanning S, Kyne L. Toxin A-negative, toxin B-positive
  *Clostridium difficile*. *Int J Infect Dis* 2007;11:5–10.
  [doi:10.1016/j.ijid.2006.04.003](https://doi.org/10.1016/j.ijid.2006.04.003).
  PMID 16857405. — Why *tcdB* cannot be replaced by *tcdA*.
- King AM, Mackin KE, Lyras D. Emergence of toxin A-negative, toxin B-positive
  *Clostridium difficile* strains. *Future Microbiol* 2015;10:1–4.
  [doi:10.2217/fmb.14.115](https://doi.org/10.2217/fmb.14.115).
  PMID 25598331.
- Carter GP, Lyras D, Allen DL, et al. Binary toxin production in
  *Clostridium difficile* is regulated by CdtR. *J Bacteriol*
  2007;189:7290–7301.
  [doi:10.1128/JB.00731-07](https://doi.org/10.1128/JB.00731-07).
  PMID 17693517. — The CdtLoc is replaced by a conserved 68 bp sequence in
  strains lacking the binary toxin (D29).
- Metcalf DS, Weese JS. Binary toxin locus analysis in *Clostridium difficile*.
  *J Med Microbiol* 2011;60:1137–1145.
  [doi:10.1099/jmm.0.028498-0](https://doi.org/10.1099/jmm.0.028498-0).
  PMID 21459907.
- Wolff D, Brüning T, Gerritzen A. Rapid detection of the *Clostridium
  difficile* ribotype 027 *tcdC* gene frame shift mutation. *Eur J Clin
  Microbiol Infect Dis* 2009;28:959–962.
  [doi:10.1007/s10096-009-0731-7](https://doi.org/10.1007/s10096-009-0731-7).
  PMID 19333630. — Basis of the RT027 discriminant (D05).
- Koya SK, Brusatori M, Yurgelevic S, et al. Rapid detection of
  *Clostridium difficile* toxins in stool. *J Surg Res* 2019;244:111–116.
  [doi:10.1016/j.jss.2019.06.039](https://doi.org/10.1016/j.jss.2019.06.039).
  PMID 31279995. — DNA-based NAAT is confounded by asymptomatic colonisation.
- Gerritsen J, Umanets A, Staneva I, et al. *Romboutsia hominis* sp. nov., the
  first human gut-derived representative of the genus *Romboutsia*. *Int J Syst
  Evol Microbiol* 2018;68:3479–3486.
  [doi:10.1099/ijsem.0.003012](https://doi.org/10.1099/ijsem.0.003012).
  PMID 30226461. — Why the 16S control cannot confirm species identity (D33).

**Note on Cas13 orthologues.** Activity-prediction work by Wessels et al. 2020
([doi:10.1038/s41587-020-0456-9](https://doi.org/10.1038/s41587-020-0456-9),
PMID 32518401) is frequently cited in Cas13a contexts but was derived from
**Cas13d**, a different orthologue. This pipeline does not apply its seed-region
rule; the specificity rule used here is the Cas13a-specific one from Gootenberg
et al. 2017.

---

## The design rules

[`docs/DESIGN_RULES.md`](docs/DESIGN_RULES.md) declares them: what the funded
project fixes and the design cannot change, the hard filters a candidate must
pass, the order they are ranked in, what counts as an off-target hit, and what
is measured but deliberately not scored. AOAC Appendix Q asks assay designers to
publish the scoring equation and a re-runnable parameter file; that document is
this project's answer, and it names the two places where the design departs from
the project form and why.

Two companion documents carry what does not belong in a rules file.
[`docs/FAECAL_MATRIX.md`](docs/FAECAL_MATRIX.md) collects what has been measured
about the gut background — zero spurious amplicons for the panel across 66
species, why a 10³–10⁷ abundance excess does not change that, and the species
confirmation that measurement withdrew from the 16S control — and states the
three things only the bench can settle.
[`docs/BADGERS.md`](docs/BADGERS.md) holds the one tool deliberately kept in
reserve, with the bench result that would call for it.

## What to do next

[`docs/roadmap/README.md`](docs/roadmap/README.md) is the design's own
assessment of where it falls short: five places where the pipeline is behind the
current state of the art, what the literature says to do about each, in what
order and on what machine, plus an alternative strategy — orthogonal CRISPR,
Cas13a and Cas12a in one tube — that is already validated on clinical stool.
Every tool named there runs locally on Linux and every claim carries its paper.

The short version: **nothing in the design is unfinished; what is missing is the
bench.**

## What to send to the synthesis house

Everything needed to order the assay and to check the design is in
[`docs/panel/`](docs/panel/):

| File | Holds |
|---|---|
| `oligos.tsv` | the 22 oligos of the panel, with a `veredicto` column |
| `hoja_de_pedido.tsv` | 23 entries: the 22 oligos with scale and purification, each crRNA with its IVT template, and the reporter the assay cannot run without (modules 46, D172) |
| `alternatives.tsv` | **every** eligible candidate of every gene — 42 in all — with coverage, margin and caveats |
| `templates.tsv` | the 9 synthetic templates for the pilot, including the allele negative and the species negative |
| `rt027_discriminant.tsv` | the ribotype 027 discriminant, which ADAPT does not produce and was built by hand |
| `strains.tsv` | the 329 assemblies it was designed on: accession, strain, country, date, host, BioSample, clade |
| `README.md` | all of it in readable form, one block per channel, plus the reporter, the scale and purification, and the reagents that are not oligos (D181) |

That is a deliberate decision, taken knowing this repository is public and that
git keeps history permanently — the design is out, and anyone can use it (D61).

## Data handling

What is not version-controlled is `data/`, which holds the downloaded
genomes and every intermediate file: gigabytes that the pipeline rebuilds from
NCBI, with the accessions and the download date recorded in the provenance
manifest. `sequences/` is likewise local — it is a reorganised copy of material
that is either published in `docs/panel/` or regenerable.

No patient data, clinical records or project documents are in this repository,
and none ever were.

## Citation

If this pipeline contributes to published work, please cite this repository
along with ADAPT (Metsky et al. 2022) and the SHERLOCK platform papers
(Gootenberg et al. 2017; Abudayyeh et al. 2017).

---

## Acknowledgments

This work is part of the project *"Diseño e implementación de una plataforma de
detección molecular sensible y específica de cepas toxigénicas de Clostridioides
difficile desde muestras clínicas, mediante un sistema CRISPR-Cas"* (Concurso
Endowment I+D, UNAB 2025). The authors thank Dr. Iván Calderón Lizana and Dra.
Lillian Acuña Olivares (UNAB) for their experimental expertise in
SHERLOCK/LwCas13a, and Dra. Paola Pidal Méndez and Dra. Erna Cona Trujillo
(Clínica Indisa) for clinical guidance and access to characterized clinical
isolates.

---

## License

MIT License — see the `LICENSE` file.

**Contact:** Fausto Sebastián Cabezas-Mera ·
[fcabezasme@utem.cl](mailto:fcabezasme@utem.cl) ·
[github.com/omicsoldier](https://github.com/omicsoldier)
