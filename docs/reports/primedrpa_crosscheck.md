# The panel's primers against PrimedRPA

**A one-off analysis, written by hand on 2026-12-25.** The figures come from `workflow/29_primedrpa_crosscheck.py`, whose output is in `data/29_primedrpa/`; this prose is not regenerated, so if the panel changes it goes stale until someone updates it. PrimedRPA 1.0 (Higgins et
al. 2019, [DOI](https://doi.org/10.1093/bioinformatics/bty701)) was run over the
same MAFFT alignments the panel was designed on, with the panel's own
constraints, and its output compared primer by primer.

Why this was done: the panel's primers come from ADAPT and are audited by module
07 against the TwistDx rules. PrimedRPA is what the field uses for the same job,
and it has bench data behind it — Hallur et al. 2025 measured a limit of
detection of 18.58 copies at 95 % probability with primers designed by it
([DOI](https://doi.org/10.1016/j.ijmmb.2025.100845)). Agreement costs nothing to
report. Disagreement points at a rule one tool applies and the other does not,
and that is worth knowing before synthesis rather than after.

## What was run

Two runs per gene, because the panel uses two primer lengths: 32 nt and 38 nt.
The first attempt used 32 nt only, and the forward primers could not match by
construction — a 38 nt oligo is never identical to a 32 nt one. That was an
error in how the comparison was set up, not a finding about the panel, and it is
recorded here because it changed the answer: from 9 of 13 primers unmatched to
2 of 13.

Parameters: `--PrimerLength 32|38 --AmpliconSizeLimit 200 --MinGC 20 --MaxGC 70
--NucleotideRepeatLimit 6 --ProbeRequired NO`. Between 168 and 444 candidate
sets per gene.

PrimedRPA needs pandas 1.x; on pandas 2 it fails with
`'DataFrame' object has no attribute 'append'`. It was run in its own
environment rather than by patching a third-party tool.

## Result 1: the primers would pass

**All 13 primers pass PrimedRPA's own filters** — GC between 20 and 70 %, no
homopolymer above 6. Not one would be rejected by the tool the field uses. GC
runs from 28.1 to 44.7 %, which is what a 28.9 % GC genome gives you, and the
longest homopolymer is 5.

## Result 2: eleven of thirteen sit where PrimedRPA also looks

| Agreement | Primers |
|---|---|
| Identical sequence | 1 (*tcdC* reverse) |
| Contained in one of its candidates | 1 (*gluD* reverse) |
| Same region, different cut | 10 |
| Not proposed | 2 (*tcdA* forward, one *tcdB* reverse) |

The two unproposed primers pass every filter; what excludes them from
PrimedRPA's sets is that the panel's primers are anchored — ADAPT places them
around a specific crRNA site, and PrimedRPA has no such constraint. The two
tools are not solving quite the same problem, and the overlap is as close as the
difference in constraints allows.

## Result 3: the finding — dimerisation

This is what the cross-check was for.

| Gene | Panel's worst | Worst PrimedRPA accepts here |
|---|---|---|
| *tcdB* | 50.0 % | 39.5 % |
| *tcdA* | 47.4 % | 39.5 % |
| *gluD* | 43.8 % | 39.5 % |
| *cdtB* | 43.8 % | 39.5 % |
| *cdtA* | 43.8 % | 39.5 % |
| *tcdC* | 42.1 % | 39.5 % |

**Every channel self-dimerises more than any set PrimedRPA accepted in that same
gene.** The worst is *tcdB*'s reverse primer against itself.

Three qualifications, because this figure should not be over-read:

- **The measure is a ceiling, not PrimedRPA's own number.** It was calibrated
  against the scores the tool publishes in its own sets: it agrees exactly on a
  third of them and overestimates by up to 6.2 points on the rest, 3.4 on
  average. Subtracting that, the panel runs about 39 to 47 % against 39.5 %, so
  *tcdC* is borderline rather than over.
- **A 28.9 % GC genome makes this hard to avoid.** Poly-A and poly-T stretches
  are everywhere, and they self-pair. Module 07 already flags homopolymers for
  this reason (D36).
- **High dimerisation costs efficiency, not specificity.** It consumes primer
  and can raise background; it does not create false positives for a different
  organism. Module 18 found zero spurious amplicons across 65 species, and that
  is unaffected.

**What it means in practice.** PrimedRPA found sets with 39.5 % or less in every
one of these genes, which says lower-dimerisation primers exist for the same
targets. So this is actionable: if a channel underperforms at the pilot — weak
signal, high no-template background — dimerisation is now a named suspect with a
measured figure, and a redesign has somewhere to go. It is not a reason to
re-order before the pilot has said anything.

## What this does not settle

Nothing here measures a limit of detection. Two tools agreeing on a primer is
two predictions agreeing, not a result.
