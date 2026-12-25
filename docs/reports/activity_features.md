# Activity features across the 34 eligible candidates

**A one-off analysis, written by hand on 2026-12-25.** The figures come from `workflow/30_activity_features.py`, whose output is in `data/30_activity/`; this prose is not regenerated. Its recommendation was later overtaken — see the note below.

## What this is, and what it is not

Fu et al. 2025 ([DOI](https://doi.org/10.1021/acs.jcim.4c02438)) train a
dual-branch network that outperforms sequence-only models for Cas13a guide
activity, and by SHAP and Integrated Gradients identify what carries the
prediction: **sequence composition, mismatch type and frequency, and the
protospacer flanking site region**.

Their code could not be brought into this session, so **their model was not
run and nothing here pretends to be its output**. What was done instead:
measure those three families of features on every eligible candidate, and put
them beside the activity ADAPT predicts. Where the two readings disagree, the
candidate is worth a second look before it is ordered.

## Finding 1: ADAPT does not see homopolymers

| Candidates | Median ADAPT activity |
|---|---|
| Homopolymer ≥ 5 (7) | 3.469 |
| Homopolymer < 5 (27) | 3.481 |

A difference of **0.012** — ADAPT is effectively blind to this feature. Which is
not a defect in ADAPT; it optimises detection across a population, not oligo
behaviour. But it means the panel's selection criterion inherited that blind
spot, because ADAPT's activity is one of its inputs.

Seven of the 34 eligible candidates carry a homopolymer of 5 or more, and
**two of them are in the panel**: *cdtB* rank 2 with six, *tcdC* rank 2 with
five. Both are poly-U in the spacer, which means poly-A in the target. For T7
transcription what matters is the template, not the spacer, so the risk here is
not premature termination — it is self-pairing and slippage.

## Finding 2: *cdtB* rank 3 is the same guide without the poly-U

This is the actionable one.

| | design coverage | at scale | margin | hairpin | spurious | homopolymer | ADAPT |
|---|---|---|---|---|---|---|---|
| **r2** (in the panel) | 112/112 | 99.58 % | 8 | 100 % | 0 | **6 × U** | 3.5027 |
| **r3** | 112/112 | 99.58 % | 7 | 100 % | 0 | **3 × U** | 3.5004 |

Identical on every measured figure — same design coverage, same coverage across
3,132 genomes, same hairpin, zero spurious amplicons, same low-GC primer
caveat — except two: r2 has one more mismatch of specificity margin, and r3 has
**three fewer bases of poly-U**.

The panel took r2, because margin ranks above composition in its selection
criterion (D52). That trade is worth re-examining: the minimum margin this
project requires is 3 (D51), so r3's 7 is not close to the line, while a 6-base
poly-U is the longest homopolymer in the whole panel.

**Recommendation withdrawn — see [fu_activity.md](fu_activity.md).** The trained dual-branch model scores rank 2 well above rank 3, so the panel stays as it is (D67). What follows is the reasoning as it stood before that model was run.

**Superseded recommendation: switch *cdtB* to rank 3.** It gives up one mismatch of margin
that is not needed and removes the panel's worst composition feature. This is a
scientific judgement, not a defect, so the panel has not been changed — the team
decides. Both guides are published in
[`../panel/alternatives.tsv`](../panel/alternatives.tsv), so either can be
ordered.

*tcdC* is a different case: r2 carries five, but r1 has three and r3 has six, and
r2 is the most active of the three by ADAPT while covering more. There is no
free swap there.

## Finding 3: what came out clean

- **No candidate has a disfavoured PFS.** Zero of 34 carry a G at the first
  flanking position, which is the configuration that suppresses LwaCas13a
  cleavage (Abudayyeh et al. 2017). The pipeline already filters on this, and
  the check confirms the filter works rather than discovering anything.
- **Seven candidates have mismatches falling in the HEPN switch or the central
  seed** against some isolates of their own gene. None of them is in the panel.

## What this does not settle

Three families of features measured is not an activity prediction. Fu's model
exists and reports better performance than sequence-only models; running it would
need its code, and that is still worth doing on a machine that can fetch it.
Until then these are descriptors, not scores, and the pilot is what decides.
