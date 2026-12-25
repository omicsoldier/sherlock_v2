# The dual-branch model's verdict on the panel

**A one-off analysis, written by hand on 2026-12-25.** The figures come from `workflow/31_fu_activity.py`, whose output is in `data/31_fu_activity/`; this prose is not regenerated, and the model behind it was still training when these numbers were taken.

## What was actually run

Fu et al. 2025 ([DOI](https://doi.org/10.1021/acs.jcim.4c02438)) publish the
architecture and the data but **not the trained weights**, so the model was
trained here, from their code, on their LwaCas13a regression set — the same
enzyme this panel uses. The 34 eligible candidates were then encoded by the
authors' own two scripts, unmodified apart from filling in the empty file paths,
and scored.

**State of the model when these numbers were produced:** epoch 12 of 150,
validation Pearson r = 0.654, Spearman 0.685, MSE 0.469 and still improving.
Training was left running. The numbers below are from a model that works but has
not converged, and they should be re-read when it has.

**A limit that no amount of training removes:** Fu's training data comes from
Metsky et al. 2022 — the same work ADAPT's own activity predictor comes from.
These two scores are not independent evidence. They are the same evidence read
through two architectures. Their agreement (Spearman 0.631 across the 34
candidates) confirms the architectures agree, not that the biology is settled.

## The finding that matters: *cdtB* should stay at rank 2

The previous report ([activity_features.md](activity_features.md)) recommended
switching *cdtB* from rank 2 to rank 3, because rank 3 matches rank 2 on every
measured figure while carrying three fewer bases of poly-U, and ADAPT is blind
to homopolymers.

**The trained model does not support that recommendation.**

| *cdtB* | Fu activity | ADAPT | homopolymer | at scale | margin |
|---|---|---|---|---|---|
| r1 | **+0.1784** | 3.5214 | 3 | 96.20 % | 9 |
| r7 | −0.0627 | 3.4590 | 3 | 99.72 % | 4 |
| **r2** (in the panel) | **−0.0784** | 3.5027 | **6** | 99.58 % | 8 |
| r9 | −0.1461 | 3.5599 | 3 | 94.65 % | 9 |
| **r3** (the proposed swap) | **−0.4342** | 3.5004 | 3 | 99.58 % | 7 |

Rank 2 scores **0.356 higher** than rank 3 — an appreciable gap in a set whose
scores run from −0.94 to +0.18. The model that weights sequence composition, and
therefore does see the poly-U, still prefers rank 2.

**Revised recommendation: leave *cdtB* at rank 2.** The homopolymer is real and
the earlier reasoning about it was not wrong in itself; what was wrong was
treating it as decisive without a model that weighs it against everything else.
Now there is one, and it says the rest of rank 2's sequence outweighs its poly-U.

## How stable are these numbers?

Checked rather than assumed, by scoring twice — at epoch 12 and again at epoch 19
— and comparing:

- **The *cdtB* conclusion holds.** Rank 2's advantage over rank 3 did not shrink;
  it grew, from +0.356 to +0.393. Mean change across all 34 candidates was 0.046,
  maximum 0.119.
- **The fine ordering does not hold.** Within-gene rank order changed in **four of
  six genes** between those two epochs. So the table below should be read for its
  broad shape — which channels sit high and which sit low — and not for the exact
  count of candidates above each one. That count is not yet stable, and the
  earlier version of this report stated it without that caveat.

## The panel as a whole

| Gene | In panel | Fu activity (epoch 12) | Candidates scoring higher — *not stable, see above* |
|---|---|---|---|
| *tcdA* | r3 | −0.0088 | 3 |
| *cdtB* | r2 | −0.0784 | 2 |
| *cdtA* | r1 | −0.0927 | **0 — highest of its gene** |
| *tcdC* | r2 | −0.2192 | 1 |
| *tcdB* | r7 | −0.4864 | 2 |
| *gluD* | r2 | −0.5797 | 2 |

Only one channel holds its gene's top-scoring guide. That is expected rather than
alarming: the panel's criterion ranks coverage across 3,132 genomes first and
specificity margin second, and predicted activity is not among its inputs at all
(D52). A guide that detects 99.6 % of isolates with eight mismatches of margin is
worth more than one that is predicted to cut slightly faster.

Two channels are worth watching at the pilot, because they sit low and their
genes have alternatives: *gluD* rank 2 (−0.58, and *gluD* has no viable cocktail
partner, D50) and *tcdB* rank 7 (−0.49, fixed by decision D48 for its CROPS
position). If either gives weak signal, the model says where to look next, and
both genes' alternatives are published.

## What this still does not settle

A trained model is a prediction. The pilot is what decides, and these numbers
change nothing about the panel except what to suspect first if a channel
underperforms.
