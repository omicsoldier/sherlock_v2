# Is the panel tuned to ribotype 027?

**A one-off analysis, written by hand on 2026-12-25.** The figures come from `workflow/32_clade_coverage.py`, whose output is in `data/32_clade_coverage/`; this prose is not regenerated, so a change in the panel would leave it stale.

## Why this was asked

El-Sayed Ahmed et al. 2026 ([DOI](https://doi.org/10.3389/fcimb.2026.1992944))
argue that the organism clinicians face today is not the one that drove the
ribotype 027 epidemics: sequence type 11 and its ribotype 078 sublineage
circulate between livestock and humans at clonal resolution, cryptic clades meet
species-level divergence thresholds, and community-associated disease is roughly
a third of cases.

That matters here because this panel carries a *tcdC* discriminant built
specifically for RT027 (D05, D40), and because an aggregate coverage figure of
99 % can hide an entire small clade. The question is not whether the panel
performs well on average — that was already measured across 3,132 genomes — but
whether it performs evenly across lineages.

## Result: it does not depend on RT027

| Gene | RT012 clade | RT027 clade | Divergent clade |
|---|---|---|---|
| *cdtA* | — | 100 % | **100 %** |
| *cdtB* | — | 100 % | **100 %** |
| *gluD* | 100 % | 100 % | **100 %** |
| *tcdA* | 100 % | 100 % | **100 %** |
| *tcdB* | 100 % | 99.2 % | **97.5 %** |
| *tcdC* | 100 % | 100 % | **100 %** |

The divergent clade — 67 of the 329 assemblies, the group nearest to what the
review calls cryptic — is covered as well as the two named clades. No channel
falls below 95 % in any clade.

The species marker is the one that had to hold, and it does: *gluD* detects
**100 % of all three clades**, which is what a species marker is for. A panel
that lost the divergent lineage at the species channel would misreport it as
"not *C. difficile*", which is worse than missing a toxin gene.

*tcdB* is the only channel below 100 % anywhere, and it fails the same isolates
it was already known to fail (D59): one in RT027 and a handful in the divergent
clade. Its cocktail partner recovers 20 of them across the full RefSeq set (D48).

## One number that looks bad and is not

The lowest figure in the table is *cdtA* at 75 % in the `ausente` clade — the
assemblies with no *tcdB* at all. Three qualifications:

- It is **3 of 4 genomes**. A single isolate moves it by 25 points.
- Those assemblies have no *tcdB*, so they are not toxigenic by this panel's own
  definition. They are not what the assay is meant to call positive.
- *cdtA*'s cocktail partner covers **4 of 4**. The second crRNA exists for
  exactly this, and here it does its job (D48).

*gluD* covers 46 of 46 of them, so they would still be correctly identified as
*C. difficile* — just as non-toxigenic, which is the right answer.

## What this does and does not establish

It establishes that the panel's coverage is not concentrated in one lineage, and
that the species channel holds across all of them. It does **not** establish
coverage of ribotype 078 or ST11 as such: this project's typing is by *tcdB*
clade (D07), not by ribotype or MLST, so "divergent" is a proxy for those
lineages and not a label for them. Confirming RT078 specifically would mean
typing the set by MLST, which is a separate piece of work and is listed in the
roadmap.
