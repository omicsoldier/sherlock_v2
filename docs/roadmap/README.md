# What to do next, and on what evidence

This is the design's own assessment of where it falls short and what the
literature says to do about it. Written on 2026-12-25, after the panel was
published. Every tool named here runs locally on Linux; every claim is tied to a
paper, and where that paper reports validation figures they are quoted, because
a tool with published bench data is worth more than a better-sounding one
without.

Sources were retrieved from PubMed.

## 1. What is actually missing

Stated plainly, because the rest of this document is about improvements and the
distinction matters: **nothing in the design is unfinished. What is missing is
the bench.** The limit of detection, the sensitivity, the specificity and the
crRNA interference are all unmeasured, and no amount of computation will settle
them. The improvements below make the design better founded; they do not
substitute for the pilot.

With that said, five things in the pipeline are weaker than the current state of
the art, and each has a concrete remedy.

### 1.1 The primers are designed by our own criteria, not by the field's tool

Module 07 applies the RPA design rules from the TwistDx manual directly —
length, GC, hairpin, dimer, amplicon size — and checks the result in silico
(module 18: zero spurious amplicons across 65 species). What it does not do is
use **PrimedRPA**, which is what the field uses.

This matters because PrimedRPA has bench data behind it. Hallur et al. 2025
designed a *Rhizopus arrhizus* RPA assay with it and measured a limit of
detection of **18.58 copies at 95 % probability** by probit regression,
sensitivity 96 % (95 % CI 86.3–99.5) and specificity 95 % (95 % CI 86.1–98.9)
on 110 tissue samples, with no cross-reaction against 31 of 40 non-target molds
and bacteria ([DOI](https://doi.org/10.1016/j.ijmmb.2025.100845), PMID
40203993).

**What to do.** Run PrimedRPA over the same aligned targets and compare its
output against the panel's primers, pair by pair. Agreement is reassuring and
costs nothing to report. Disagreement is the interesting case: it says one of
the two is applying a rule the other is not, and the difference should be
resolved before synthesis rather than after. Cost: hours, locally.

### 1.2 The activity model is two generations behind

Guide activity enters the design twice: ADAPT's own predictor (Metsky et al.
2022) during the search, and the Leski et al. 2023 LwaCas13a model as a
post-hoc check. Both are sequence-based.

Fu et al. 2025 report a dual-branch neural network that **outperforms published
models that rely on sequence features alone**, across two independent Cas13a
data sets. It combines direct sequence encoding with descriptive features, and
identifies 99 informative features out of 1553; by Shapley and Integrated
Gradients analysis the dominant ones are sequence composition, **mismatch type
and frequency**, and the **protospacer flanking site region**
([DOI](https://doi.org/10.1021/acs.jcim.4c02438), PMID 40091632).

Mismatch type and PFS are precisely what this panel turns on. The RT027
discriminant is a deliberate mismatch at spacer position 5 (D05, D40), and the
PFS of every site is recorded but used only as a hard filter. A model that
weights both is a better instrument for the question than the one in use.

**What to do.** Score every published candidate — all 34, not just the panel —
with this model and with Leski's, and report both. Where they disagree, say so:
two models disagreeing on a guide is information the bench can act on, and it is
cheaper to order a second guide than to repeat a pilot. Cost: a GPU-hour, or
CPU-only overnight.

### 1.3 Conservation is measured on an alignment, not on a pangenome

Modules 03 and 04 extract each gene's CDS and align them with MAFFT. That is
sound for six genes, and the scale check on 3,132 RefSeq genomes (module 17)
backs it up. But it inherits whatever the annotation says, and annotation of
prokaryotic assemblies is imperfect.

Tonkin-Hill et al. 2020 built Panaroo precisely for this: a graph-based
pangenome clustering tool that corrects for errors introduced during annotation
— fragmented assemblies, contamination, diverse gene families, mis-assemblies —
errors which, they note, *accumulate over the population* and have profound
consequences when analysing the set of all genes in a species
([DOI](https://doi.org/10.1186/s13059-020-02090-4), PMID 32698896).

This design is exposed to exactly that accumulation. Twelve of the 329
assemblies are contig-level, admitted deliberately because they are the Chilean
strains (D54), and contig-level assemblies are where fragmentation errors live.

**What to do.** Run Panaroo over the 329 assemblies and compare its gene calls
for the six targets against what module 03 extracted. This is a check on the
foundation of every coverage figure in the reports. Needs a cluster or a machine
with real memory; it is the main reason to move off a laptop.

### 1.4 The exclusion set is 65 species, not the gut

Module 08 screens against 65 exclusion species, and module 15 contrasts the
species control against 27,657 NCBI type strains. What it has never been
screened against is the gut as it actually is.

Almeida et al. 2021 assembled the Unified Human Gastrointestinal Genome
collection: 204,938 genomes spanning 4,644 prokaryotic species, of which **over
70 % lack a cultured representative** ([DOI](https://doi.org/10.1038/s41587-020-0603-3),
PMID 32690973). A panel screened only against cultured type strains has not been
screened against most of what is in a stool sample.

This was attempted and blocked: the UHGG host is not reachable from this
environment, and the collection needs more memory than this container has.

**What to do.** On a cluster, screen all 11 crRNA and 13 primers against UHGG.
This is the single most valuable unrun check in this document, because
false-positive risk in a stool assay comes from uncultured gut organisms, and
that risk is currently unquantified rather than low.

### 1.5 Six channels mean six tubes

The panel has six channels. Cas13a's collateral activity cuts any reporter in
the tube once it is activated, so six Cas13a channels cannot be distinguished in
one reaction — they are six separate reactions, and nothing in this repository
pretends otherwise. For a clinical assay that is a real cost: six tubes per
sample, six times the reagent, and six chances to pipette wrong.

The remedy is not computational, and it is in §3.

## 2. In what order, and on what machine

| | Step | Needs | Why first |
|---|---|---|---|
| 1 | PrimedRPA cross-check | laptop | Cheapest, and it checks oligos that are already published |
| 2 | Re-score guides with Fu 2025 | laptop or GPU | Changes which alternative to order if one fails |
| 3 | UHGG specificity screen | cluster | The unquantified risk, and the one a reviewer will ask about |
| 4 | Panaroo pangenome | cluster | Checks the foundation of every coverage figure |
| 5 | Orthogonal CRISPR redesign | bench decision | §3 |

Steps 1 and 2 are worth doing before the pilot, because they can change what is
ordered. Steps 3 and 4 are worth doing before publication, because they are what
a reviewer will ask for. Nothing here blocks the pilot.

## 3. A different strategy: orthogonal CRISPR

The most interesting alternative in the literature is not a better Cas13a
pipeline — it is not using Cas13a alone.

Jiang, Hu and Shen 2023 built **OC-MAB**: multiplex RPA followed by an
orthogonal CRISPR system in which **Cas13a cleaves a labelled RNA probe for
*tcdA* while Cas12a cleaves a labelled DNA probe for *tcdB*, in the same
reaction**, read as dual-channel fluorescence on a qPCR instrument or as a
dual-target lateral flow strip. On 72 clinical stool samples the fluorescence
readout gave **100 % sensitivity (95 % CI 0.90–1) and 100 % specificity (95 %
CI 0.84–1)** against qPCR; the strip readout gave 100 % sensitivity and 96.3 %
specificity. Detection limits were 10¹–10² copies/mL
([DOI](https://doi.org/10.1128/spectrum.01886-23), PMID 37378559).

The same group had already shown multiplex RPA with Cas12a alone for both toxin
genes, with detection limits of 10 copies/μL for *tcdA* and **1 copy/μL** for
*tcdB*, results in 50 minutes, visual readout under a violet flashlight, no
cross-reaction with other diarrhoeal pathogens, and 100 % agreement with
real-time PCR on 10 clinical samples
([DOI](https://doi.org/10.3389/fmicb.2023.1119395), PMID 36970685).

**Why this matters to this design.** The two enzymes cut different chemistries,
so two channels fit in one tube. Six channels become three tubes instead of six.
That is the single largest practical improvement available to this panel, and it
is already validated on clinical stool.

**What it costs.** Cas12a needs a PAM (TTTV for LbCas12a) where Cas13a needs
only a disfavoured PFS, so the sites are not interchangeable: whichever genes
move to Cas12a need their sites redesigned from scratch, against a stricter
constraint. ADAPT does not design Cas12a guides.

**What to do about it.** Not a redesign on spec. Pilot the six Cas13a channels
first, as designed — they exist, they are published, and the bench data is what
decides anything. Then, if multiplexing is the obstacle it looks like, redesign
the two or three channels that would pair best as Cas12a. Doing it the other way
round spends months of design on a problem the pilot may not have.

One caveat worth stating: both OC-MAB papers come from the same group and the
same hospital, and 72 and 10 samples are small. The 100 % figures should be read
as promising rather than settled.

## 4. Tools worth adding

| Tool | For | Evidence |
|---|---|---|
| **PrimedRPA** | RPA primer design | Hallur 2025: LOD 18.58 copies at 95 %, 96 %/95 % on 110 samples ([DOI](https://doi.org/10.1016/j.ijmmb.2025.100845)) |
| **Fu 2025 dual-branch model** | Cas13a guide activity | Outperforms sequence-only models on two independent data sets ([DOI](https://doi.org/10.1021/acs.jcim.4c02438)) |
| **Panaroo** | Pangenome, annotation-error correction | Tonkin-Hill 2020 ([DOI](https://doi.org/10.1186/s13059-020-02090-4)) |
| **UHGG** | Gut exclusion set | Almeida 2021: 204,938 genomes, 4,644 species, >70 % uncultured ([DOI](https://doi.org/10.1038/s41587-020-0603-3)) |

Already in use and worth keeping: ADAPT (Metsky 2022), MAFFT (Katoh 2013),
RNAplfold and RNAfold (Lorenz 2011, Bernhart 2006), BLAST+, barrnap, NCBI
Datasets.

## 5. What validation looks like when this is published

Drawn from the assay papers above, this is what they report and what this
project will be expected to report:

- **Limit of detection by probit regression**, stated at 95 % probability, not
  as the lowest dilution that happened to amplify (Hallur 2025).
- **Analytical specificity against real nucleic acid** from a named panel of
  non-target organisms — 40 in Hallur, and for *C. difficile* the other
  clostridia and the common diarrhoeal pathogens (Jiang 2023).
- **Clinical sensitivity and specificity with 95 % confidence intervals**,
  against a stated comparator, usually qPCR, on a stated number of samples.
- **Time to result**, which for this class of assay is 50 minutes or less.
- **Readout**, including whether a visual or lateral-flow readout agrees with
  fluorescence — in OC-MAB the strip lost 3.7 points of specificity, which is
  the kind of difference only a comparison reveals.

What this repository can contribute to that is the in silico half: coverage
across 3,132 genomes, specificity margins against 65 species, zero spurious
amplicons, and every design decision recorded with the data behind it. That is
the methods section. It is not the results.
