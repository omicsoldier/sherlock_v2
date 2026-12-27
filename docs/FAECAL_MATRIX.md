# The faecal matrix: what has been measured, and what the bench still owes

The assay runs on stool, from an RNeasy PowerFecal Pro extraction. This collects
what the pipeline has established about that matrix, because the evidence is
spread across six modules and as many decisions, and a reviewer asking "did you
think about the gut background?" deserves one place to look.

## What the background does to specificity

**Nothing, as far as 78 species can tell.** Module 08 screens every oligo against
a base of 66 species — the near Clostridia, the genera reclassification split off
from *Clostridioides*, the abundant gut residents and the enteric pathogens — with
a two-layer criterion: a risk counts only where one species yields both a spurious
amplicon and a spacer that recognises it. For the six channels that reach the
panel, **module 18 finds zero spurious amplicons** in that entire base.

**Twelve species were added for this sample type and changed nothing** (D103):
the *Klebsiella oxytoca* complex, because antibiotic-associated haemorrhagic
colitis is the direct differential diagnosis (Yang et al. 2022,
[doi](https://doi.org/10.1128/CMR.00006-21)), and seven enteric pathogens the
reference syndromic panels look for in the same stool (Suleiman et al. 2024,
[doi](https://doi.org/10.3390/microorganisms12112282)). The six channels and their
margins came back identical. One number moved in 46 designs: *cdtB* rango 9, whose
nearest non-target goes from 9 mismatches to 7, and which is not in the panel.

That the base is well chosen rather than merely large is visible in what it
catches: every risk it has ever flagged — *Faecalimicrobium dakarense*,
*Romboutsia hominis*, *Peptacetobacter hiranonis* — is a **close relative**, not
an abundant commensal. Of the 23 species in *C. difficile*'s own family with a
complete RefSeq genome, 18 are already in the base, and the rest are `sp.`
isolates. There are no more close relatives to add (D101) — which is why those
twelve are about the clinical differential and the specimen, not about phylogeny.

## What abundance does, and does not, change

In stool *C. difficile* sits at 10⁴–10⁸ CFU/g while the dominant commensals sit
at 10¹⁰–10¹¹: a 10³ to 10⁷ excess. The intuition is that such an excess should
lower the mismatch threshold a screen can afford.

It does not, and the reason is the two-layer criterion. An abundant commensal
carrying five mismatches in the spacer gives no signal, because Cas13a does not
cut across mismatches in the HEPN switch or the central seed whatever the
template concentration (Molina Vargas et al. 2024,
[doi](https://doi.org/10.1093/nar/gkad1132)). Abundance would matter through
**reagent competition** — a commensal that amplifies consumes primers and lowers
sensitivity for the target — and that is measured: zero spurious amplicons means
no competitor to compete.

## The internal control, and the claim that was withdrawn

The 16S control carries both a reaction control and, originally, a species
confirmation. The second claim did not survive measurement: **three species match
all three elements exactly** — *C. difficile*, *Asaccharospora irregularis* and
***Romboutsia hominis***, the last being a human gut inhabitant. The species
confirmation was withdrawn rather than qualified, and it leaves no gap because
*gluD* already carries species identification (D23).

What 16S keeps is the job it was chosen for, and the reason is the matrix itself:
16S rRNA is on the order of 80 % of total bacterial RNA, so under the partial
inhibition that faecal material causes — the very scenario the control exists to
detect — it keeps signal where an mRNA such as *rpoB*'s may lose it (D04).

## Where the panel would be wrong, and it is not about the matrix

The cryptic clades. Eight `Clostridioides` sp. assemblies carry *tcdB* at 88-91 %
identity over 100 % of its length, and no toxin site in the panel matches any of
them: 3 to 6 mismatches, in the HEPN switch and the central seed. A cryptic
isolate in a sample would read as *gluD* positive, toxins negative — "non-toxigenic"
— while carrying a complete toxin gene (D102). That is a scope limit, true of any
sample type, and it is the one finding here that the bench cannot discover on its
own, because these strains are unlikely to be in a 25-sample pilot.

## What the bench still owes

Three things no in-silico work settles:

1. **Inhibition in practice.** Bile salts, polysaccharides and haem inhibit
   polymerases. The extraction kit is chosen for it; whether it suffices is a
   measurement, and the 16S control exists to make that measurement visible.
2. **Limit of detection in matrix**, as against in buffer. The project targets the
   attomolar range; stool is where that claim either holds or does not.
3. **Whether the RT027 discriminant separates** on real controls. The synthetic
   mismatch in module 10's guide is a design, and BADGERS is held in reserve for
   exactly the case where it does not (D98).
