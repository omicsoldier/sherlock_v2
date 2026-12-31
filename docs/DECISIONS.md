# Design decisions

> The decisions still open were settled in the scientific review of 2026-12-23,
> each with its rationale.

Every decision records the context, the evidence behind it and the corresponding
reference. The status says whether the team has confirmed it or whether it is a
proposal awaiting review.

Full references are in the README's [References](../README.md) section.

> **On the numbering.** There is no D20 or D21: those numbers were left unused
> when the document was reorganised; they are not withdrawn decisions. The
> cross-references that pointed at them were redirected to where the content
> actually lives.

---

## D01 — The spacer is the reverse complement of the transcript

> **Superseded in part by D61.** This decision also established that no sequence
> would be published from this repository. The team decided otherwise, and the
> panel is now in [`docs/panel/`](panel/). What that decision was based on, and
> what it costs, is in D61. Everything below about orientation stands.

**Status:** confirmed

**Context.** A crRNA consists of a 5' direct repeat followed by a 28 nt spacer.
For Cas13a to cleave, the spacer must hybridise with the target RNA, which means
it must be its reverse complement.

**Evidence.** ADAPT reports guides in the same orientation as the input
sequences. Its documentation says so explicitly: *"Synthesized guide sequences
should be reverse complements of the output sequences"*. An earlier version of
this pipeline took the `target-sequences` column and used it as it came: all 32
designs ended up inverted, and none of them would have hybridised with the mRNA.

**Reference.** Metsky et al. 2022, *Nat Biotechnol* 40:1123-1131,
doi:10.1038/s41587-022-01213-5. crRNA synthesis protocol: Kellner et al. 2019,
*Nat Protoc*, doi:10.1038/s41596-019-0210-2.

**Decision.** The pipeline reverse-complements ADAPT's output, and an automated
test checks that every spacer hybridises antisense against the reference CDS. A
sense-orientation spacer is an error that halts execution.

---

## D02 — The coordinates ADAPT reports are absolute

**Status:** confirmed

**Context.** In `sliding-window` mode, ADAPT reports the target's position in the
`target-sequence-positions` column. Knowing whether that position is relative to
the window or to the whole alignment is what lets the spacer be placed inside the
RT-RPA amplicon.

**Evidence.** The position is absolute with respect to the input alignment, so
adding the window start shifts every coordinate. Verified empirically: for the
top-ranked *tcdA* candidate the spacer sits at position 752 of the CDS while its
primers amplify from 1243, and the difference matches the window start exactly.
Had the coordinates been "corrected" by adding that offset, most designs would
have fallen outside their own amplicon.

**Decision.** Coordinates are used without correction. A test checks that every
spacer lies between its primers without overlapping them.

---

## D03 — A single pan-*tcdB* crRNA

> **Superseded.** *tcdB* now carries a cocktail of two crRNA sharing one primer
> pair (D49). What follows is the reasoning that led to the single-guide plan.

**Status:** settled in the 2026-12-23 review: one pan-*tcdB* crRNA.
See the README, section 3

**Context.** *tcdB* could be split into two crRNA, one per clade, on the argument
that a single crRNA would drop sensitivity to ≤86 %.

**Evidence.** Across the 277 *tcdB* sequences retrieved there are 244 windows of
28 nt present in 100 % of strains with no differences at all, of which 119 also
satisfy GC 25-65 %, no T homopolymers and no leading G. That coverage includes
the 11 Chilean strains carrying *tcdB*. The longest conserved block spans 56 nt.
The ≤86 % figure came from misclassified groups (see D07), so the case for
splitting does not hold.

**Proposed decision.** A single pan-*tcdB* crRNA, chosen inside the most
conserved block. Ribotype 027 discrimination does not rest on *tcdB* but on
*cdtAB* and *tcdC*. A second backup candidate is synthesised without including
it in the multiplex.

---

## D04 — The internal control is 16S

**Status:** settled in the 2026-12-23 review: 16S, because it serves two purposes
at once (D23). See the README, section 3

**Context.** The funded project defines the internal control as *C. difficile*
16S rRNA, so that a true negative can be told apart from a false negative caused
by inhibitors in the faecal matrix. One alternative is *rpoB*, on the grounds of
cross-reactivity with the microbiota.

**Evidence.** Both genes were measured by the same criterion — 28 nt windows
present in every *C. difficile* strain and absent from 24 gut species, including
the most closely related Peptostreptococcaceae (*Romboutsia*,
*Paraclostridium*, *Terrisporobacter*, *Intestinibacter*):

| | 16S | rpoB |
|---|---|---|
| Genomes with the gene annotated | 316/329 | 289/329 |
| Windows present in 100 % of strains | 1,191 | 710 |
| Absent from the other 24 species | 309 | 623 |
| After GC, poly-T and leading-G filters | 190 | 411 |

*rpoB* offers more specific windows, but one is enough and 16S offers 190. The
argument that motivated the change is avoidable by choosing the region well; it
is not an unavoidable property of the gene.

The decisive criterion is template abundance. 16S rRNA makes up on the order of
80 % of total bacterial RNA, whereas an mRNA such as *rpoB*'s is present in a few
copies per cell. Under partial inhibition — the very scenario the control exists
to detect — 16S keeps signal where *rpoB* may lose it.

**Support in the literature.** The original SHERLOCK paper uses precisely this
gene to tell bacterial species apart: *"We targeted the 16S rRNA gene V3 region,
where conserved flanking regions allow universal RPA primers to be used across
bacterial species and the variable internal region allows for differentiation of
species"* (Gootenberg et al. 2017, doi:10.1126/science.aam9321). With that design
they discriminated *E. coli* from *Pseudomonas aeruginosa* and correctly
classified five pathogens with low cross-reactivity. So 16S is not only an
inhibition control: on this very platform it has already been used to identify
species.

**Proposed decision.** Return to 16S, with two conditions: aim the guide at a
variable region with conserved flanks, following that design, and validate the
chosen window against the UHGG catalogue before synthesis, since only 24 species
were tested here.

---

## D05 — *tcdC*: the position-117 deletion, with the difference in the seed

**Status:** settled: the design is built and verified in module 10, using the
Cas13a rule rather than the Cas13d one that had been cited by mistake, and
measured with the LwaCas13a model descriptors in D40

**Context.** RT027 carries two lesions in *tcdC*: a single-base deletion at
position 117 and an 18 nt deletion. One of them has to be chosen for
discrimination.

**Evidence.** The 18 nt deletion falls inside a repeat
(`GCTGAAGAAGCTAAAAAAGCTGAAGAAGCT`): no 28 nt window over it differs from the
wild-type allele by more than 2 bases, so it does not discriminate. The
position-117 deletion causes a frameshift that produces up to 8 differences
within a 28 nt window.

**References.** Wolff et al. 2009 show that the position-117 deletion *"is well
conserved in all PCR ribotype 027 isolates"* and use it as a discriminating
target (doi:10.1007/s10096-009-0731-7).

**Correction on where to place the difference.** An earlier version of this
decision placed the discriminating difference at spacer positions 15-21, citing
Wessels et al. 2020 (doi:10.1038/s41587-020-0456-9). That citation does not
apply: that work characterises **Cas13d**, and this project's platform uses
**LwCas13a**. The correct source is the original SHERLOCK paper, which for
LwCas13a states the opposite of a central seed region:

> "Cas13a detection achieves maximal specificity while maintaining on-target
> sensitivity when a mutation is in position 3 of the spacer and the synthetic
> mismatch is in position 5"
> — Gootenberg et al. 2017, doi:10.1126/science.aam9321

That is, single-base discrimination with Cas13a is not achieved by placing the
difference in the centre, but near the spacer's 5' end **and adding a second,
artificial mismatch** at position 5. That second mismatch destabilises the duplex
just enough that the wrong allele fails to activate the enzyme while the right
one still does.

**Proposed decision (corrected).** A crRNA aimed at the RT027 allele at position
117, built so that:

1. the difference from the wild-type allele falls at spacer **position 3**;
2. a **synthetic mismatch at position 5** is introduced, matching neither of the
   two natural variants.

ADAPT does not do this: its model looks for maximum-activity guides, not
discriminating pairs with an added mismatch. It has to be built and verified
separately, checking against the real alleles of both groups that the crRNA
tells them apart. A positive signal means RT027.

**Later check.** Running module 05 turned up an independent and more conclusive
test. Taking R20291 (RT027) as the reference, the 28 nt windows spanning the
18 nt deletion turned out to be present **literally** in 100 % of *tcdC*
sequences, wild-type alleles included. The cause is that the deletion occurs
inside a tandem repeat: removing one copy leaves a sequence that is still
contained in the longer version. A crRNA designed over that deletion would give
signal in non-RT027 strains.

---

## D06 — A panel of four crRNA plus the internal control

> **Superseded.** The panel has six channels, not four: *cdtA* and *cdtB* were
> split (D47, D50), and the 16S control entered the synthesis list in D147. What
> follows is the original four-channel plan.

**Status:** settled in the 2026-12-23 review: *tcdB*, *tcdA*, the 16S control and
the RT027 discriminant. See the README, section 3

**Context.** It is easy to end up with 9 targets split across two reactions,
including *tpiA*, which the project does not call for.

**Evidence.** The funded project commits to *"multiplexación con 4 crRNAs"*
aimed at the *tcdA*, *tcdB* and *cdtAB* transcripts and at the *tcdC* regulator,
plus *"un crRNA como control interno de especie (rRNA 16s C. difficile)"*.

**Proposed decision.**

| crRNA | Target | Role |
|---|---|---|
| 1 | *tcdA* | Toxin A |
| 2 | pan-*tcdB* | Toxin B, all strains |
| 3 | *cdtA*/*cdtB* | Binary toxin |
| 4 | *tcdC* pos. 117 | Identifies RT027 |
| IC | 16S | Inhibition and species |

---

## D07 — The clade is assigned by *tcdB* identity, not by presence of binary toxin

**Status:** confirmed

**Context.** One option is to group strains by whether or not they carry binary
toxin, treating that group as though it were the RT027 lineage.

**Evidence.** Binary toxin is not exclusive to RT027: RT078, from another clade,
carries it too. Measuring *tcdB* similarity (k-mer Jaccard, k=21) against R20291
(RT027) and CD630Derm (RT012), the binary-toxin group turned out to be mixed:

| Group by binary toxin | RT027-type *tcdB* | 630-type *tcdB* | divergent *tcdB* |
|---|---|---|---|
| A (binary +) | 66 | 0 | 43 |
| B | 0 | 147 | 18 |
| C | 1 | 2 | 0 |

43 of the 109 strains in the "RT027" group were not RT027. Every design derived
from that partition inherited the contamination.

**Decision.** Clade assignment is done by *tcdB* identity against anchor
references, and the presence of binary toxin is recorded as a separate attribute,
not as a grouping criterion.

---

## D08 — The *direct repeat* sequence

**Status:** **settled, with a correction recorded in D74.** The fix was applied
and its effect measured, but what landed in `config/config.yaml` is not exactly
what this decision recommends: position 21 carries U where the text below
proposes C, and the three leading G were dropped. Both sequences are genuine
natural repeats and they fold identically; D74 has the measurements and the
reasoning for leaving it as it is.

**Context.** The project protocol uses
`GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAAC`, with two extra G relative to the
reference protocol's sequence (`gauuuagacuaccccaaaaacgaagggg acuaaaac`, Kellner
et al. 2019, doi:10.1038/s41596-019-0210-2). That variant matches the one
published by the group in Calderón et al. 2024
(doi:10.3390/microorganisms12020283).

**New evidence.** The project proposal specifies the direct repeat explicitly as
`GGGGAUUUAGACUACCCCAAAAACGAAGGGGGACUAAAAC`, 40 nt long. Other variants in
circulation run to 41 nt, with one G too many at position 33. In other words,
the oligos in use do not match what the project itself defines.

**Verification in the *L. wadei* genome.** Since the three versions differ from
one another, the biological source was consulted: the CRISPR-Cas13a locus this
repeat comes from. Of the 23 RefSeq assemblies of *Leptotrichia wadei*
(taxon 157687), 11 carry a type VI-A array alongside a Cas13a gene of 1,155-1,161
amino acids. The repeats are **36 nt** long, separated by 31-32 nt spacers, and
identical to one another within each array. Across isolates there are ten
variants, differing at positions 9, 10, 15, 20, 21, 22 and 27:

| Repeat | Times |
|---|---|
| `GATTTAGAGTACCCCAAAAATGAAGGGGACTAAAAC` | 11 |
| `GATTTAGAGCACCCCAAAAGTGAAGGGGACTAAAAC` | 8 |
| **`GATTTAGACTACCCCAAAAACGAAGGGGACTAAAAC`** | **4** |
| `GATTTAGAGCACCCCAAAAATGAAGGGGACTAAAAC` | 4 |
| `GATTTAGAGTACCCCAAAAATAAAGGGGACTAAAAC` | 4 |
| (five others) | 1-3 |

The full catalogue is in `config/lwadei_direct_repeats.txt`.

**What this settles.** The core of the project's sequence, once the 5' G are
removed, is **a genuine natural repeat**: the third most frequent one, present in
four isolates. Positions 9 and 21, where it differs from the majority variant,
are two of the seven that vary naturally. It is therefore neither an invented
sequence nor the wrong orthologue.

What does not add up is the length of the poly-G stretch:

```
natural  (36 nt)  GATTTAGACTACCCCAAAAACGAAGGGG ACTAAAAC     4 occurrences
project  (37 nt)  GATTTAGACTACCCCAAAAACGAAGGGGGACTAAAAC     0 occurrences
with 6 G (38 nt)  GATTTAGACTACCCCAAAAACGAAGGGGGGACTAAAAC    0 occurrences
```

Neither version in use appears in any isolate. The pattern — each version with
one more G than the last, inside a homopolymer — is that of a copying error that
accumulated as the sequence was transcribed by hand.

**Proposed at the time:** `GGG` plus the natural 36 nt core, 39 nt in all.
**Not what was adopted** — the Resolution below measured the prefixes and chose
the bare 36 nt core. The paragraphs between here and there describe a state that
no longer holds.

**What this verification does not prove.** The direct repeat has to be compatible
with the particular protein used in the assay. If the work uses recombinant
LwaCas13a from a published construct, the authoritative sequence is the one in
its supplementary material, which could not be consulted here: the full text in
PMC does not include the tables. The genomic analysis is strong, independent
evidence that one G is surplus, but **before synthesis it is worth checking
against the supplementary material of Kellner et al. 2019 or with the enzyme
supplier**. There is also a technical reason to fix it: a run of five or six
consecutive G complicates chemical synthesis of the oligo and favours
G-quadruplex structures.

**In the meantime.** The `config.yaml` kept the project's sequence, as the
reference document, and module 07 compares its core against the catalogue and
warns on every run:

```
WARNING: the direct repeat core (37 nt) matches no known natural repeat.
  in use:      GATTTAGACTACCCCAAAAACGAAGGGGGACTAAAAC
  most common: GATTTAGAGTACCCCAAAAATGAAGGGGACTAAAAC  (36 nt)
  review D08 before ordering synthesis.
```

Changing the sequence is the team's decision, not the pipeline's: it affects all
five crRNA at once.

---

### Resolution

Two things were missing: deciding how many G the 5' end carries, and measuring
what effect each option has. Both are now settled.

**Where the 5' G come from: T7, not biology.** In the genome the repeat is not
preceded by G: the contexts of the four occurrences of the core are `TTGGATGG`,
`GATATAAA`, `TTCTACAT` and `TTTACCAG`. The G are added because the crRNA is made
by in vitro transcription and T7 RNA polymerase initiates on a G. That is how the
work characterising this enzyme describes it: the crRNA are ordered *"as DNA ...
with an additional 5′ T7 promoter sequence"* and transcribed (Abudayyeh et al.
2017, doi:10.1038/nature24049). The same work confirms the 28 nt spacer this
design uses, *"shorter than the 29-30 nt length found in the native L. wadei
CRISPR array"*.

**How many G are advisable: as few as possible.** Measured with RNAfold over the
six crRNA of the panel, taking the structure of the isolated repeat as reference:

| Prefix | Hairpin conserved | Spacer free |
|---|---|---|
| none | **91 %** | **71 %** |
| one G | 90 % | 68 % |
| two G | 52 % | 52 % |
| three G | 59 % | 49 % |
| four G | 80 % | 57 % |

The four-G prefix the protocol carried was the worst of the reasonable options.
And **one** G is enough to transcribe: it is the one T7 places at +1, and it
barely changes the folding. The rest are added out of habit, to raise
transcription yield, at the cost of structure.

**What was put in its place.** Of the ten array variants, the one that best
preserves the hairpin with the panel's spacers was chosen, with no prefix:

```
GAUUUAGACUACCCCAAAAAUGAAGGGGACUAAAAC      36 nt
```

It is not the most frequent in *L. wadei* — that one appears eleven times and
yields 68 % — but the criterion here is structural rather than frequency-based:
Cas13a recognises the hairpin, and the ten variants belong to the same array, so
the enzyme processes all of them. If the crRNA is transcribed rather than bought
as RNA, a single G is prefixed.

**Effect measured over the 40 designs.** This is not a cosmetic change:

| Measure | Before | After |
|---|---|---|
| Designs with folding warnings | 31 | **16** |
| Hairpin 100 % conserved | 26 | **31** |
| Verdict "ok" | 9 | **24** |
| With spacer-repeat cross-pairing | 30 | **14** |
| Whole spacer accessible | 2 | **8** |

Eleven designs improve their hairpin and four get worse. The chosen panel does
not change: the same six genes with the same coverages.

**An honest qualification about the scope of this.** RNAfold predicts the
structure of **free** RNA, and in the reaction the crRNA is bound to the protein,
which imposes its own conformation on the repeat. That the four-G prefix made the
prediction worse does not mean it would not work: published protocols use it and
do detect. The weighty argument for changing it is not the folding but the other
one, the sequence: **the extra G exists in none of the ten natural variants**.
Folding only served to choose among the ten, and to decide the prefix.

**Later support in the literature, and a caveat that comes with it.** A
subsequent literature review located the work that most directly supports this
decision: East-Seletsky et al. 2017, *Mol Cell* 66:373-383
(doi:10.1016/j.molcel.2017.04.008, PMID 28475872). It contributes three things.

1. **The Cas13a family splits into two functional groups that recognise
   orthogonal sets of crRNA.** One orthologue's repeat does not work for another.
   Taking the repeat from the *L. wadei* genome, which is the orthologue this
   assay uses, was therefore the right move, not a matter of tidiness.
2. **Pre-crRNA processing is not essential for ssRNA cleavage** (*"Cas13a
   pre-crRNA processing is not essential for ssRNA cleavage"*). A mature crRNA,
   which is what is ordered for synthesis, does not need the enzyme to process
   it. This supports using the mature 36 nt repeat.
3. **The caveat:** those functional distinctions *"could not be
   bioinformatically predicted"*. It is worth being precise about how far this
   reaches. That work compares **different orthologues**, and prediction fails
   there. What was chosen here was among **ten variants of the same array from
   the same organism**, a different and far narrower problem. Even so, the
   folding criterion used to choose among them has no experimental validation,
   and that citation is the reason not to present it as more than it is.

**What still falls to the team.** Checking against whatever protocol they already
have validated in the laboratory, if any, before ordering synthesis. The
recommendation here rests on the genome and on structure, not on activity data of
our own.

---

## D09 — Genes found by product alias are validated by identity

**Status:** confirmed

**Context.** To locate a gene in a GFF one can use the `gene` attribute, which is
curated annotation, or search for terms in the `product` field. The latter is
needed when the gene carries no name, but the terms are generic.

**Evidence.** Measuring k-mer containment (k=21) of each candidate against the
anchor references, the separation turned out to be complete:

| Gene | Found by `gene` | Minimum containment | Found by alias | Maximum containment |
|---|---|---|---|---|
| tcdA | 257 | 0.771 | 0 | — |
| tcdB | 277 | 0.411 | 6 | 0.000 |
| tcdC | 269 | 0.659 | 0 | — |
| tcdR | 276 | 0.542 | 53 | 0.000 |
| tcdE | 273 | 0.840 | 53 | 0.237 |
| cdtA | 115 | 0.638 | 99 | 0.385 |
| cdtB | 114 | 0.697 | 0 | — |
| cdtR | 263 | 0.589 | 65 | 0.000 |

No alias-captured candidate reached the range of the genuine ones: the aliases
contributed not a single legitimate gene and did contribute 276 false positives.
The specific cases explain it: "ADP-ribosyltransferase family protein" is not
*cdtA*, "DNA-binding response regulator" is not *cdtR*, and "anti-sigma factor
antagonist" is not *tcdR*. Without this filter, *cdtA* entered the design set
with 99 foreign sequences out of 210.

**Decision.** Aliases are still consulted, because a real gene without a name
must be findable, but what they find is accepted only if its containment against
the references reaches 0.40. Candidates found through the `gene` attribute are
not filtered: that annotation is curated and a divergent but legitimate allele
must not be lost. The threshold sits comfortably between the two groups: 0.385 is
the maximum among the false ones and 0.411 the minimum among the genuine.

**Check.** Among the rejected is the CD630Derm reference itself for *cdtA*, with
containment 0.39. That is the right outcome: its CdtLoc is degraded and what the
GFF annotates is not *cdtA*.

---

## D10 — Accessibility is computed with local folding, not over the whole gene

**Status:** confirmed

**Context.** Cas13a only cleaves where the RNA is accessible, so targets with low
secondary structure are preferable. What remains is deciding which molecule that
structure is computed on.

**Evidence.** In the assay Cas13a does not meet the complete mRNA: it meets the
transcript of the RT-RPA amplicon, a few hundred nucleotides long. Folding the
whole gene would predict pairings between bases thousands of nucleotides apart,
which cannot exist in the molecule that is going to be detected. This is also why
it does not contradict the usual objection to 16S (see D04): what is folded is
not the rRNA inside the ribosome.

**Reference.** RNAplfold computes local pairing probabilities *"independent of
the exact positions of the sequence window"* (Bernhart et al. 2006,
doi:10.1093/bioinformatics/btk014), which is the property needed when the exact
amplicon boundaries are not yet fixed.

**Decision.** Folding is computed with RNAplfold over a window on the order of
the amplicon (`accessibility.window`, 240 nt by default), and the probability
that the full 28 nt stretch is unpaired is reported. The value is used to rank
candidates, not as a threshold: in a genome with 29 % GC the absolute
probabilities are low across the whole gene, and what is informative is the
comparison between windows of the same target.

---

## D11 — Primers and guide are designed together, not separately

**Status:** confirmed

**Context.** ADAPT offers a `sliding-window` mode, which finds guides only; the
primers then had to be sought separately. Nothing guaranteed the guide would fall
inside the amplicon, so most designs would end up outside it.

**Evidence.** ADAPT offers a second mode, `complete-targets`, which by its own
description searches for *"primer pairs and guides between them"*, so that each
target contains by construction the primers bounding the amplicon and the set of
guides contained within it. The problem disappears at design time instead of
having to be detected afterwards.

**Reference.** Metsky et al. 2022, doi:10.1038/s41587-022-01213-5.

**Decision.** `complete-targets` is used. Module 07 checks it again
independently, reconstructing the amplicon by searching for the primers over the
reference, without reusing any coordinate from module 06.

**Added consequence.** `complete-targets` accepts `--specific-against-fastas`,
which makes it possible to require that a guide not recognise a given set of
sequences. That is the mechanism for the *tcdC* discriminating crRNA (D05).

---

## D12 — ADAPT reports guides and primers in the target's orientation

**Status:** confirmed

**Context.** When building the oligos, one needs to know, for each sequence ADAPT
delivers, whether it is synthesised as given or inverted.

**Evidence.** The three relevant columns are called `guide-target-sequences`,
`left-primer-target-sequences` and `right-primer-target-sequences`: all three
give the sequence **of the target**, not of the oligo. Verified against the
reference: the left primer appears as given in the CDS, and the right one also
appears as given, not as a reverse complement. Therefore:

| Oligo | How it is synthesised |
|---|---|
| crRNA spacer | reverse complement of `guide-target-sequences` |
| Forward primer | `left-primer-target-sequences` as given, with the T7 promoter at 5' |
| Reverse primer | reverse complement of `right-primer-target-sequences` |

**Decision.** All three conversions are explicit in the code and verified: the
spacer must hybridise with the transcript and both primers must be locatable on
the reference in the expected orientations.

---

## D13 — The checks halt the pipeline, and they are tested with negative cases

**Status:** confirmed

**Context.** A validation module can wave through unusable designs if it checks
the wrong things: searching for the spacer on both strands, for instance, makes
inversion invisible, and checking that the primers amplify says nothing about
whether the guide lies between them.

**Decision.** A failure in any of module 07's four checks — hybridisation,
orientation, position inside the amplicon, and hybridisation with the simulated
transcript — halts execution with a non-zero exit code. It is not emitted as a
warning.

**Check.** A verification that never fails verifies nothing, so it was tested
with deliberately broken designs. A spacer left uncomplemented is caught with
four failures and coverage 0/269; a spacer shifted outside the amplicon is caught
with two failures and coverage 66/269. In both cases the pipeline stops.

---

## D14 — The reference fixes coordinates; it is not the design's target

**Status:** confirmed

**Context.** The pipeline uses R20291 as the reference for expressing positions.
It is tempting to assume as well that the guides ADAPT delivers match that
sequence, and module 06 took it for granted in its first version.

**Evidence.** Running the design over *tcdA*, the check tripped on the eighth
target: the guide differed from R20291 by a single base, the twenty-second of the
28. The chosen variant is present in 178 of 242 isolates and R20291's is not:
ADAPT had picked the majority variant, which is the right thing to do, because
its goal is to cover the set rather than to reproduce an arbitrary sequence. It
was the check that was too strict, not the design.

**Decision.** The reference is used only to give coordinates that are comparable
across modules. The checks are made against the real isolates:

- Module 06 requires the guide to appear in that column in **some** sequence of
  the alignment, counts in how many, and records whether or not it matches the
  reference. Appearing in none would indeed be an indexing error.
- Module 07 picks a **witness sequence**, an isolate carrying both the guide's
  target and both primers, and verifies orientation, amplicon and transcript
  against it.

**Consequence.** It is worth looking at the `igual_a_referencia` column when
reviewing designs: a candidate that does not match R20291 is not suspect, but it
is worth knowing before comparing with work that uses that strain.

---

## D15 — One end may need several primers, and all of them must be synthesised

**Status:** confirmed

**Context.** ADAPT reports primers in the `left-primer-target-sequences` and
`right-primer-target-sequences` columns. Module 06 took the first sequence from
each, with `.split()[0]`, assuming there was only one.

**Evidence.** On verifying the complete panel, two *tcdB* targets failed: no
isolate carried both the guide and the chosen primers at once. The cause was not
a design flaw but that the field contained **two** primers:

```
left-primer-num-primers        2
left-primer-target-sequences   <32 nt, see data/06_design/>
                               <32 nt, see data/06_design/>
```

These are two distinct oligos, not one degenerate primer with mixed bases. ADAPT
proposes them because at that position the population splits between two
variants, and each primer covers one. Keeping only the first discarded half the
intended coverage, and the primer that was kept did not correspond to the same
isolates as the guide: hence they matched in no sequence at all.

**Decision.** The complete set is kept. Module 06 stores every primer separated
by `;` and records how many there are per end; module 07 looks for the
combination that occurs alongside the guide, verifies that **no** primer in the
set is useless — each must exist in some isolate, or it would be an oligo that
hybridises with nothing — and emits them all, each forward with its T7 promoter.

**Practical consequence for synthesis.** A target with two forward primers and
two reverse ones is **four oligos**, not two, and they are mixed in the same
reaction. That has to be counted when budgeting synthesis. In the current panel,
8 of 38 designs are in that situation, 7 of them in *tcdB*, which is the most
variable gene in the set (84.0 % identical columns against 91-97 % in the
others).

**Added check.** Module 07 reports `cobertura_amplicon`: in how many isolates the
guide is flanked by some combination from the set. Across the 38 designs it
matches the spacer's coverage exactly, which indicates that the limiting factor
is always the guide and never the primers.

---

## D16 — For *tcdB*, ranking by activity is not the right criterion

**Status:** settled by the criterion in D19, which ranks by coverage and leaves
activity as a tie-breaker

**Context.** Module 07 ranks candidates by expected activity, which is the
objective ADAPT maximises. For a target whose purpose is **pan-specific
coverage**, that ranking can mislead.

**Evidence.** In *tcdB* the highest-activity candidate is not the one with the
highest coverage:

| Rank | Activity | Coverage | Amplicon |
|---|---|---|---|
| 5 | 3.613 | 257/274 (93.8 %) | 145 nt |
| 9 | 3.418 | **273/274 (99.6 %)** | 119 nt |

Rank 9 leaves out a single isolate of 274, in exchange for 5 % less predicted
activity. For an assay that must be positive in any toxigenic strain, losing 16
isolates of coverage is worse than losing some signal.

**Proposed decision.** For *tcdA*, *tcdB*, *cdtA* and *cdtB*, choose by coverage
and use activity only to break ties. For the *tcdC* discriminating crRNA (D05)
the criterion is the opposite: there, specificity rules.

---

## D17 — Specificity is evaluated in two layers, not one

**Status:** confirmed

**Context.** Specificity is where it is easiest to fool oneself: flagging a target
as problematic in a report achieves nothing if that does not stop the pipeline.
The earlier criterion came down to a single question: does the crRNA resemble
something from another species?

**Why one layer is not enough.** A false positive in SHERLOCK requires two things
at once:

1. that the primer pair **amplifies** something in the non-target species, and
2. that the spacer **recognises** that amplicon.

With no amplicon there is no template for T7, and with no template there is no
RNA for the crRNA to recognise, however similar it may be. Evaluating only the
crRNA's similarity produces alarms that correspond to no real false positive
and — worse — can wave through a primer pair that over-amplifies.

**Decision.** Module 08 evaluates both layers separately against a 29-species
database and declares risk only when they coincide in the same species: there is
a spurious amplicon **and** the spacer recognises it.

**Which species matter.** Not the most abundant in the gut, but those carrying
homologues of the same toxins: *Paeniclostridium sordellii* (TcsL and TcsH,
homologues of TcdB and TcdA), *Clostridium perfringens* (iota toxin, homologue of
CDT) and *Clostridium novyi* (TcnA, homologue of TcdA). The database lists them
first.

**Result.** Of the 38 designs, 4 are flagged as risky, all of them *tcdB* and all
against *P. sordellii*. That the analysis points at precisely the species
carrying the TcdB homologue, and at none of the 25 unrelated microbiota species,
indicates it is measuring what it should.

---

## D18 — In *tcdA* and *tcdB* the species is told apart by the primers, not the crRNA

**Status:** settled by the criterion in D19, which filters by margin before
ranking. The chosen *tcdB* candidate has margin 3 instead of 0

**Evidence.** Measuring each spacer's margin against the exclusion database — the
minimum number of mismatches against any non-target species — the difference
between genes is large:

| Gene | Minimum margin | Median |
|---|---|---|
| tcdB | **0** | 2 |
| tcdA | **2** | 5 |
| tcdC | 5 | 6 |
| cdtA | 5 | 8 |
| cdtB | 6 | 8 |

Two *tcdB* spacers are **identical, 28 of 28 nt**, to sequences in
*P. sordellii*. This was checked by searching for them literally in its genome,
without going through BLAST: the spacers of ranks 1 and 5 appear **complete and
exact** in the *P. sordellii* genome, all 28 nt without a single difference. The
sequences are not reproduced here because this repository is public; they are in
`data/07_oligos/oligos.tsv`, and the check is repeated by running module 08.

Rank 5 is *tcdB*'s **highest-activity** candidate. Its crRNA does not distinguish
*C. difficile* from *P. sordellii* at all: the only thing preventing a false
positive is that its primers do not amplify in that species. That is
single-layer protection, and RPA is known to tolerate mismatches (Piepenburg et
al. 2006, doi:10.1371/journal.pbio.0040204).

**Reading.** *tcdB* and *tcsL* are homologues, and the regions ADAPT picks for
being conserved within *C. difficile* tend to be the ones conserved between the
two genes as well. Maximising coverage and maximising species specificity pull in
opposite directions in this gene.

**Proportion.** *P. sordellii* is not a usual gut inhabitant: it causes mainly
soft-tissue infections and puerperal sepsis. The chance of meeting it in a faecal
sample is low, so this does not invalidate the assay. But it is an avoidable risk
at no cost: there are candidates with margin.

**Proposed decision.** For *tcdB*, choose using all three criteria at once rather
than by activity:

| Rank | Activity | Coverage | Spacer margin | Spurious amplicons |
|---|---|---|---|---|
| 5 | 3.613 | 257/274 | **0** | 0 |
| 9 | 3.418 | 273/274 | 2 | **4** |
| **10** | **3.456** | **266/274** | **4** | **0** |
| 8 | 3.218 | 207/274 | 6 | 0 |

**Correction after applying the systematic criterion.** The above proposed rank
10 by hand. Integrating the three measures in module 09 turns up a better
candidate that had been overlooked, rank 3: it covers **272 of 274** isolates,
six more than rank 10, with margin 3 and no spurious amplicon. That is the one
the pipeline chooses.

| Rank | Activity | Coverage | Margin | Amplicons |
|---|---|---|---|---|
| 5 | 3.613 | 257/274 | **0** | 0 |
| 10 | 3.456 | 266/274 | 4 | 0 |
| **3** | 3.173 | **272/274** | 3 | 0 |

The three are different trade-offs and the difference is not trivial: rank 3
gives the best coverage but the lowest activity of the three, and its margin of 3
is the tightest in the panel. **This is a choice the team should make**, not the
default ranking: if *tcdB*'s signal turns out weak in the pilot assay, rank 10 is
the alternative, with six fewer isolates of coverage and 9 % more predicted
activity.

---

## D19 — Selection is a lexicographic ordering, not a weighted sum

**Status:** confirmed

**Context.** A common way to rank candidates is a weighted sum. The earlier one
here was broken twice over: its weights added up to 0.80 rather than 1, and one
of its terms — accessibility — was not used at all. The weights were set by hand.

**Why that scheme is not repeated.** Beyond the arithmetic error, a weighted sum
has a deeper flaw for this problem: it lets plenty of activity compensate for
poor specificity. A candidate with margin 0 against *P. sordellii* can come out
on top if its predicted activity is high, which is exactly what happened with
*tcdB*'s rank 5. Specificity is not a quality that can be traded off: either the
assay distinguishes the species or it is useless.

**Decision.** Two hard filters and then a lexicographic ordering:

1. Anything flagged as risky by module 08 is discarded.
2. Anything with a margin below `min_margen_spacer` (currently 3) is discarded.
3. Of what remains: coverage, then margin, with activity only as a tie-breaker.

All of it is declared in `config.yaml` under `report`, and the report lists all
38 candidates with their three measures, so the team can see what was discarded
and why. If no candidate for a gene passes the filters, the report says so
instead of keeping quiet.

**Measurable effect.** The resulting panel is not the one activity-ranking would
give. In *tcdA* the most active candidate has margin 2 and the chosen one has
margin **10**, with the same 100 % coverage. In *tcdB*, margin 3 instead of 0.
Ranking by activity would have put two crRNA on the synthesis sheet that do not
distinguish *C. difficile* from *P. sordellii*.

---

## D22 — 16S has several copies per genome, and they are not identical

**Status:** confirmed

**Context.** The genes above are single-copy. 16S is not: across the 316
assemblies with the gene annotated there are **3,515 copies**, twelve in most
genomes.

**What was measured.** In **269 of 316** genomes the copies are **not all
identical**; there are cases with five copies and five distinct variants. The
consequence is blunt:

> Of the 1,447 windows of 28 nt in a reference copy, the number present in all
> 3,515 copies is **zero**.

No 28 nt window of 16S is present in every copy of every isolate. This
invalidates the way the gene was measured in D04's first exploration, which
counted a single copy per genome and gave 1,191 windows "at 100 %": that figure
described genomes, not copies.

**Why it is not an obstacle.** With twelve copies, it is enough that **some**
copy carries the target for there to be signal; in fact multicopy helps
sensitivity. The right criterion is per genome, not per copy. Under it, 1,163
windows remain, 277 of them absent from the 29 exclusion species and 180 after
the oligo filters. The best ones are present in 3,511 of the 3,515 copies, 99.9 %.

**What does have to be checked, and is new.** The crRNA site and the primers must
lie in **the same copy**. If they lie in different copies, what gets amplified is
not what gets recognised. Module 11 verifies this copy by copy and reports it in
`copias_completas`; without that check the design would look valid when it might
not be.

---

## D23 — The 16S control: from two roles to one

**Status:** settled, with one of the two roles withdrawn after verification (D33)

**The design.** Following Gootenberg et al. 2017
(doi:10.1126/science.aam9321), primers in the conserved flanks and crRNA in the
variable region. The best candidate sits at **position 104** of 16S, with a 92 nt
amplicon:

| Measure | Result |
|---|---|
| Genomes with one complete copy (crRNA and both primers) | **315/316** |
| Complete copies | 3,424/3,515 (97.4 %) |
| crRNA present in exclusion species | no |
| Primers present in exclusion species | **yes** |

**Why that last row is the interesting one.** That the primers also appear in the
other 29 species is not a defect: it is what turns this target into two controls
in one.

1. **Reaction control.** The primers are universal, so they amplify the 16S of
   any bacterium in the sample. A faecal sample always carries bacteria: if there
   is no amplification, the reaction failed or there is inhibition, and that can
   be told apart from a true negative.
2. **Species confirmation.** The crRNA recognises only *C. difficile* 16S, so it
   gives signal when the species is present, whether or not it carries the
   toxins.

**Clinical value of the second role.** It separates three situations that are
otherwise conflated: there is no *C. difficile*; there is, but it is not
toxigenic; and there is, and it expresses toxins. A panel that looks only at the
toxins cannot tell the first from the second.

**What remained to be verified, and now is: the second role does not hold.** This
decision anticipated that 29 exclusion species were too few for so conserved a
gene, and named the genera to check: *Romboutsia*, *Paraclostridium*,
*Terrisporobacter*, *Intestinibacter*. Checked against the 27,657 type-strain
sequences from NCBI (module 15), **the crRNA is not exclusive to
*C. difficile***: two further species carry the site and both primers, and one of
them is a human gut inhabitant from *C. difficile*'s own family — *Romboutsia
hominis* when first measured, *Intestinibacter bartlettii* on re-measurement
(D115) — exactly the kind of organism this decision pointed at. The detail is in
D33.

**What stands and what does not.** The first role — reaction control — is
confirmed and solid: the forward primer is exact in 8,567 species from 1,491
genera, so it amplifies the 16S of any bacterium in the sample. The second —
species confirmation — **is withdrawn**: it cannot be maintained that the 16S
crRNA confirms *C. difficile*. That role is filled by **tpiA** (D28), a species
marker validated for this purpose (Lemee et al. 2004,
doi:10.1128/JCM.42.12.5710-5714.2004), which in this set covers 329 of 329
genomes and 150 of 150 validation assemblies.

---

## D24 — What to do with the accessibility module 05 computes

**Status:** settled

**The problem.** Module 05 uses RNAplfold to compute the probability that each
window is unpaired, and that information **was not entering the final
selection**: module 09 ranked by coverage, margin and activity. It is exactly the
flaw held against the first version, and an easy mistake to make: leaving a term
in the code that one believes is applied and is not. Computing something and not
using it is the same as not computing it, only more deceptive.

**What was measured before deciding.** If accessibility were redundant with
ADAPT's activity model, the right move would be to stop computing it. It is not:

> Pearson correlation between accessibility and predicted activity, over the 38
> designs: **r = 0.14**.

They are nearly independent, so accessibility carries information that activity
does not contain.

**Why it is still not a principal criterion.** ADAPT's activity model is trained
on experimental Cas13a data (Metsky et al. 2022,
doi:10.1038/s41587-022-01213-5), whereas the relationship between
RNAplfold-predicted accessibility and real Cas13a activity is not established in
the literature consulted. Giving it weight would mean treating an unverified
relationship as settled.

There is also a numerical reason. The values run from 0.0000 to 0.0035, with
median 0.0001: the probability that 28 nucleotides are unpaired simultaneously is
minute in any folded RNA. Only the relative ordering means anything; the
magnitude does not.

**Decision.** It is used as the **last tie-breaker**, after coverage, margin and
activity, and it is reported in the candidate table so that it stays in view.
With the current data it does not change the chosen panel, because there are no
ties in the first three criteria. What matters is that it is a decision taken and
written down, not a weight believed to be applied and not applied.

---

### Added note: accessibility has no experimental validation

A later literature review looked for support for this criterion, and the result
is worth writing down unsoftened: **no published study relates RNAplfold, or any
other accessibility measure, to Cas13a's cleavage rate or to an assay's limit of
detection.** The idea of avoiding structure in the target circulates as settled,
but its traceable origin is a heuristic sentence and patent text, not an
experiment.

There is also a datum from ADAPT itself that carries weight: trained on 19,209
LwaCas13a guide-target pairs, the best-performing model was a convolutional
network **over the raw sequence**, which beat all nine models tested, including
those carrying hand-built features. ADAPT's model **does not use structure as an
input** (doi:10.1038/s41587-022-01213-5).

This does not force accessibility out of the pipeline, but it does forbid
presenting it as more than it is. It stays as it is — last tie-breaker, behind
everything else — and labelled **not validated**. The correlation of 0.137
measured here between accessibility and predicted activity agrees with that
reading: they are nearly independent.

---

## D25 — Which synthetic templates are needed, and of what kind

**Status:** settled

**Why they are RNA and not DNA.** The template is built as double-stranded DNA
with its own T7 promoter, to be transcribed in vitro into RNA. A DNA control
would enter the reaction **after** reverse transcription and would leave exactly
the first step of the assay unvalidated — the step that distinguishes this design
from a conventional NAAT. The control has to travel the same path the sample
will.

**The nine templates.**

| Template | What it is for |
|---|---|
| Five positives, one per toxin crRNA | that each crRNA gives signal |
| 16S control positive | that the internal control works |
| RT027 allele positive | that the discriminant gives signal with its ribotype |
| **Allele negative** | that the discriminant does **not** give signal with the other allele |
| **Species negative** | that the panel does not respond to *P. sordellii* |

The two negatives are what decide whether the design works. The allele negative
is the only one that demonstrates the discriminating crRNA tells the ribotype
apart rather than merely detecting *tcdC*: it is the same template with **a
single base** changed at the discriminating site. The species negative attacks
the risk module 08 found: the homologous region of *P. sordellii*, at 86.6 %
identity against the *tcdB* amplicon, located with BLAST. Since the *tcdB* crRNA
does not separate the two species on its own (D18) and RPA tolerates mismatches
(Higgins et al. 2019, doi:10.1093/bioinformatics/bty701), the claim that the
primers do not amplify there is a prediction of the pipeline, not a fact: this
template is what puts it to the test.

**The 25 nt flank** on either side of the amplicon is real genomic sequence, not
filler. The RPA recombinase invades the duplex to place the primer, so a primer
starting at the exact end of the template has less room to do so.

**What is verified on the finished template**, rather than on coordinates: the
footprints of both primers are complete; the crRNA site is in the transcript;
**the spacer complements the transcript and not the template**, which is the
error that invalidates an entire design without giving any signal; and no primer
pair amplifies a foreign template, because if two controls cross-amplify then
cross-tube contamination passes for legitimate signal. All nine templates pass
the four checks and the orthogonality check.

**The negative test.** A verifier that never fails verifies nothing, so it was
given four deliberately broken templates: without a promoter, with the body
inverted, truncated over a primer footprint, and with the crRNA site deleted.
**All four are caught**, and the inverted one produces the exact inversion
warning. It lives in `tests/prueba_negativa_12.py`.

**A detail that came up while building them.** The 16S control template was taken
from CD630Derm rather than from the project's reference genome, because the
module's filter did not locate the copy in the latter. (An earlier version of
this note said the reference lacked 16S; that is false, it does have it: see
D31.) It does not affect the design, because what gets synthesised is the
conserved window and not the genome, but it is worth knowing if anyone tries to
reproduce that template from the reference and cannot find it.

**What these templates still do not settle.** The positivity threshold. What
fluorescence signal counts as positive, with how many replicates and at what read
time, is not decided on a computer: it comes from measuring the positives against
the no-template negatives in the pilot itself. The templates are the
precondition for fixing that threshold, not the threshold.

---

## D26 — The crRNA's folding needed checking

**Status:** settled, with a new module (13)

**What was not being looked at.** A crRNA is not just any sequence: the direct
repeat forms a hairpin that the enzyme recognises in order to load the guide, and
the spacer has to stay available to pair with the target. If joining the two
makes the spacer pair with the repeat, the crRNA may fail to load or fail to
recognise its target, however perfect the spacer looks on paper. **No module was
checking this.** Module 05 measures the accessibility of the *target* RNA, which
is a different question: there one looks at whether the site in the transcript is
free; here, at whether the guide itself is well formed.

**How it is measured**, with RNAfold (Lorenz et al. 2011,
doi:10.1186/1748-7188-6-26): the repeat alone is folded to obtain its reference
structure, the complete crRNA is folded, and **position by position** it is
compared which of the repeat's paired bases remain paired with the same partner.
In addition, the spacer bases left free and those pairing with the repeat are
counted.

**That the criterion separates candidates was clear in the first gene it was
applied to.** In *tpiA*, the candidate with the **best coverage (329/329)**
leaves the repeat's hairpin **completely deformed**, with 9 spacer bases paired
to the repeat and only 39 % of the spacer free; the 326/329 one keeps it intact.
Without this check the first would have been chosen on coverage.

**How far this prediction reaches, and how far it does not.** RNAfold folds the
crRNA **free in solution**, and in the assay the crRNA is bound to the protein,
which stabilises the hairpin and may rescue an unfavourable fold. That is why
this **does not discard** a candidate: it warns. It does differ from D24's
accessibility in one respect: here there is a concrete, known mechanism behind it
— the hairpin is the element the enzyme recognises — not just an unverified
correlation. It is reported as a warning and enters selection ahead of
accessibility, but behind coverage and margin.

---

## D27 — The primers have low GC, and it cannot be otherwise

**Status:** settled; it is information for the bench

**The finding.** Five of the panel's ten primers are **below 30 % GC**, and the
lowest reaches 21.9 %. The configured lower bound is 0.20, where the usual
recommendation for RPA is 30-70 %.

**Why this is not an oversight.** Measured on the data itself:

| | GC |
|---|---|
| Complete R20291 genome | **28.9 %** |
| The target genes as a set | **28.0 %** |
| *tcdA* | 27.3 % |

*C. difficile* is an AT-rich organism. Demanding primers at 30-70 % GC over a
genome at 28.9 % would rule out most of the gene, and in the most conserved
regions there would probably be none at all. A primer at 25 % GC **is in line
with the organism**, not out of norm.

**What this implies for the pilot**, which is the actionable part: the primers
sit at the low end of the usual range for RPA, so if amplification yield turns
out poor, the most likely cause is composition rather than design, and what needs
adjusting is the reaction temperature or the primer concentration — not a search
for other sequences. The laboratory should know this in advance so as not to
discard a sound design.

---

## D28 — Include *tpiA* as the species marker

**Status:** settled, recommended and incorporated into the panel. Superseded by
D47, which replaces *tpiA* with *gluD*

**Why it was raised.** The species control was settled with 16S (D04, D23), but
*tpi* is **the established species marker** for *C. difficile* in molecular
diagnostics, not just any alternative:

- Lemee et al. 2004 (doi:10.1128/JCM.42.12.5710-5714.2004) design a multiplex PCR
  over *tpi* as a *"species-specific internal fragment"* alongside *tcdA* and
  *tcdB*, validated with 72 *C. difficile* strains and 11 *Clostridium* species.
  It is, clause by clause, the same panel as this project's.
- Kilic et al. 2015 (doi:10.3343/alm.2015.35.3.306) take it to real-time
  multiplex PCR with *tpi*, *cdtA*, *tcdA* and *tcdB*, at 95.6 % sensitivity and
  98.6 % specificity against toxigenic culture.

**What was measured here.**

| Measure | Result |
|---|---|
| Isolates with *tpiA* annotated and validated | **329 / 329** |
| Excluded by identity or by ORF | **0** |
| Identical columns in the alignment | 92.1 % |
| Windows of 28 nt identical across all 329 | 116 |
| Coverage of the chosen candidate | **329 / 329** |
| Margin against the 29 exclusion species | **6** |

It is **the only gene in the panel present in all 329 isolates with not a single
exclusion**, which is exactly what one expects of a species marker. And although
it is a housekeeping gene — present in many bacteria — the crRNA keeps a margin
of 6 mismatches against the exclusion species, so specificity does not suffer.

> **Caveat added later.** That last claim held against 29 exclusion species. With
> 65 it does not: the margin drops to 3 and the *tpiA* control turned out to
> produce nine spurious amplicons, all within Peptostreptococcaceae. That is what
> led to replacing it with *gluD* in D47.

**What it adds over 16S.** The two advantages that decided the recommendation:

1. **It is single-copy.** It escapes D22's problem entirely: no 12 copies per
   genome, no 269 of 316 isolates with copies differing from one another, and
   nothing to check about crRNA and primers landing in the same copy.
2. **It is validated as a species marker** in two independent clinical studies,
   whereas using 16S for this is an adaptation of the SHERLOCK paper — correct,
   but not specific to *C. difficile*.

**What 16S does and *tpiA* does not.** The 16S primers are universal, so they
amplify any bacterium in the sample and reveal total inhibition (D23). *tpiA*
cannot do that: if it reads negative, it does not distinguish "there is no
*C. difficile*" from "the reaction failed".

**Recommendation.** *tpiA* **enters the panel as the species marker**, and 16S is
kept as an inhibition control if the budget allows one more crRNA. If only one
could be chosen, *tpiA*: confirming the species with the established marker
outweighs detecting total inhibition, which is in any case rarer than partial
inhibition, which neither of them detects. For inhibition, the methodologically
correct answer is not a gene from the sample but an external control added to it,
and that falls outside computational design.

---

## D29 — A pseudogene is not a different gene, and the report should say so

**Status:** settled

**What was visible.** Module 03's report flagged 82 *cdtA* isolates as "discarded
by identity (0.39)", just below the 0.40 threshold. Eighty-odd cases all landing
right at the threshold does not look like coincidence, and the first reading is
that the filter is losing valid genes by three hundredths.

**What they really are.** They measure **526 nt against the 1,392** of complete
*cdtA*, and share 45 % of its k-mers. They are not another gene: they are **the
same gene, degenerate**. One of them is CD630, an RT012 without functional binary
toxin. It is described in the literature: some strains carry *"cdtAB
pseudogenes"*, and those in which not even that remains have the whole CdtLoc
replaced by a conserved 68 bp sequence (Carter et al. 2007,
doi:10.1128/JB.00731-07).

**The filter is right; the message misleads.** Discarding a truncated pseudogene
is exactly what it should do: including it would put a fragment in the alignment
and falsify conservation. But calling it "discarded by identity" suggests
something recoverable was lost.

**What was changed.** The report now distinguishes two situations, by length
relative to the reference and by identity:

| Case | Message | *cdtA* |
|---|---|---|
| Short and with homology | "gene fragment, probable pseudogene" | **84** |
| Normal length, no homology | "another gene with the same annotated product" | **15** |

The 15 in the second group have identity 0.00 and lengths from 1,305 to 1,419 nt:
they are different ADP-ribosyltransferases that annotation gave the same product.
That group alone justifies the identity filter.

---

## D30 — Validate the panel on genomes the design never saw

**Status:** settled, with a new module (14)

**The problem.** All the coverage in the report is measured over the same 329
assemblies the panel was designed on. That is not an error — conservation is
measured where it is measured — but it leaves a question unanswered: if the
windows were chosen **because** they are conserved in that set, will they stay
conserved in isolates the design never saw? Measuring accuracy on the data
something was fitted to always overestimates it.

**What can be used.** Module 01 discards scaffold- and contig-level assemblies,
and rightly so: an 8 kb gene can be split across contigs and yield a truncated
CDS. But asking whether a **28 nt** window is present does not require the gene
to be complete. Those thousands of discarded assemblies are good for exactly
that.

**The result**, over 150 assemblies drawn at random from those the design did not
use:

| Gene | With the site | With the amplicon | Among those carrying the gene |
|---|---|---|---|
| ***tpiA*** | **150/150** | **150** | **1.000** |
| *cdtA* | 40/150 | 40 | **1.000** |
| *cdtB* | 40/150 | 40 | **1.000** |
| *tcdA* | 128/150 | 126 | **1.000** |
| *tcdC* | 128/150 | 126 | **1.000** |
| *tcdB* | 127/150 | **127** | 0.992 |

What this supports: **coverage holds up outside the design set**. Among the
isolates carrying each gene, the site is present in 99.2 % to 100 %. *tpiA*
appears in **all 150**, which independently confirms its value as a species
marker (D28).

> **Correction of a figure and of its explanation.** The first measurement gave
> **0.360** for *cdtA* and **0.977** for *tcdB*, and this decision went so far as
> to explain the 0.360 by D29's truncated pseudogene: the anchors would fall
> inside the fragment and count as evidence of the gene, while the crRNA site
> would no longer exist. The explanation was plausible and **it was false**. The
> real cause was two defects in the module, not biology: one of *cdtA*'s four
> anchors appears in 111 of the 150 assemblies when the gene is present in 40, so
> on its own it put 71 genomes without the gene into the denominator; and
> *tcdB*'s amplicon was counted using the wrong separator, which left it at 0 of
> 150 when it is present in 127. Once fixed — the site or **two** anchors are
> required, and the separator module 07 actually writes is the one read — the
> figures are those in the table. This is written down because a convincing
> biological explanation was, for a while, the reason the bug went unlooked-for
> (D39).

**What this validation cannot say.** A site absent from a fragmented assembly may
genuinely be missing or may fall in a gap, so each figure is a **floor**, not an
exact measure. That is why the fraction among isolates with evidence of the gene
is reported: it is the one that does not depend on how complete the assembly is.

**A methodological detail that took two attempts.** The first version decided
whether the gene was present by searching for a stretch of the spacer itself,
which is circular: an absent site drags the anchor with it and the gene appears
to be missing whenever the site is. The second used fixed 30 nt anchors from the
CDS, which also fails in a variable gene like *tcdB*, with only 84 % identical
columns: it gave a fraction of 6.25, impossible by definition, which gave the
error away. The final version accepts any evidence of the gene — anchor, site or
primer footprint — so that the fraction cannot exceed 1 by construction.

---

## D31 — Re-annotate with Bakta?

**Status:** settled — **no**, and the measurement is the reason

**The question.** The pipeline depends on the annotation shipped with the
assemblies (PGAP for RefSeq, the submitter's for GenBank), and a fair number of
genes appear as "not annotated": 72 in *tcdA*, 60 in *tcdC*, 115 in *cdtA*, 215
in *cdtB*. A uniform re-annotation with Bakta (Schwengers et al. 2021,
doi:10.1099/mgen.0.000685) — which is taxon-independent and, according to its
authors, *"outperforms other tools in terms of functional annotations"* — might
recover genes the original annotation missed, and give consistent nomenclature
along the way.

**How it was decided.** Not by opinion, but by checking whether those genes are
really in the sequence. If they are there and not listed, annotation is the
problem and re-annotating would help; if they are not there, annotation is right
and re-annotating would only add a heavy dependency.

**First measurement, with internal probes.** It looked promising: in *tcdA*, 6 of
12 isolates with the gene "not annotated" carried internal sequence of the gene.
The probes were checked beforehand against the paralogues to rule out an
artefact — *tcdA* and *tcdB* share only 12 k-mers of 21 nt, 0.17 %, so at
nucleotide level they are not confusable.

**Second measurement, and the decisive one: look for the ends too.** A gene that
shows up internally but whose ends cannot be located **is not complete**.
Requiring both ends, of 125 cases tested only **2** yielded a complete ORF.

**The most concrete check, on the Chilean strains**, which matter most to this
project. Seven of the twelve come from GenBank, with less uniform annotation, and
between them they account for 13 unannotated panel genes:

| Verdict | Cases |
|---|---|
| **Genuinely absent** (0/3 internal probes, 0/2 ends) | **12** |
| Present and complete, a real annotation failure | **1** |

One of them, GCA_049907385.1, has **none** of the five toxin genes in its
sequence: it is a non-toxigenic strain, which is biology, not an annotation
failure.

**Decision.** Bakta would not improve the design. The genes that are missing are
missing: annotation is getting it right, and re-annotating would produce the same
results after installing the tool and downloading its database. One recoverable
gene out of thirteen in the Chilean strains, and two out of a hundred and
twenty-five in the global sample, do not justify that dependency. Besides, module
03 already validates by sequence identity, so annotation is only the search
mechanism, not the inclusion criterion.

**Where there would be a gain, and what to do instead.** In the rRNA: of the 13
genomes without annotated 16S, **11 of 12 checked do have it in the sequence**,
and seven of those are the Chilean GenBank strains. There, annotation genuinely
fails. But Bakta is not needed for that: `barrnap` would do, which is what Bakta
uses internally for rRNA and weighs a fraction. It was not added because module
11 works with the 316 genomes that do carry it and its criterion is per genome,
not per copy (D22); it is noted here in case recovering those thirteen ever
becomes of interest.

**Correction.** An earlier note in D25 said the project's reference genome had no
annotated 16S. **That is false: it does have it.** The control template was taken
from CD630Derm for a different reason — a module 12 filter that failed to find
the copy — not because the reference lacked the gene.

---

## D32 — barrnap for the genomes without annotated 16S: what it added and what it did not

**Status:** settled, with the result measured

**Starting point.** D31 noted that annotation does fail for the rRNA: of 13
genomes without annotated 16S, 11 of 12 checked have it in the sequence, and
seven are Chilean isolates deposited in GenBank. `barrnap` was added, which
locates rRNA using Rfam covariance models and is what full annotators use for
this.

**The result, plainly: barrnap rescued no copy at all.** Run over the genomes
without annotation, what it finds in them are stretches of 500 to 700 nt, not
copies of 1,500. The reason lies with the assembly, not the tool: in a fragmented
assembly the rRNA repeats collapse and the 16S ends up split across contigs. The
length filter discards them, and rightly so.

**What did recover four genomes was something else: the threshold.** Measuring the
3,547 annotated copies in the set — median 1,503 nt, 98.9 % between 1,450 and
1,550 — showed that the lower bound of 1,400 was excluding legitimate copies of
**1,398 and 1,399 nt**, clipped by one or two nucleotides by the prediction.
Lowering it to 1,350 admits them without letting in the real fragments, which in
the cases seen do not exceed 1,186 nt.

| | Genomes with a complete copy |
|---|---|
| Before | 316 / 329 |
| With the threshold at 1,350 | **320 / 329** |
| barrnap's contribution | **0** |

**Where barrnap did prove useful, though not for what it was added for.** The
fragments the design discards serve to answer a different question: is the crRNA
site present in those isolates? That does not need the whole copy. Of the 9
genomes without a complete copy, **the site is present in 8**:

> **Effective site coverage: 328 of 329 genomes.**

The complete amplicon is not confirmed in any of those 8, but not because it is
missing: the contigs are cut exactly where the primers go. That is a limitation
of the assembly, not of the design.

**Decision.** `barrnap` is kept as a fallback, for two reasons: it performs that
verification, which improves the coverage figure that can be defended, and it
will be useful for future assemblies that are better closed but unannotated. It
is optional: if it is not installed, the module says so and carries on with the
annotated genomes.

**The two figures should not be confused.** 320 of 329 is the set over which
conservation is measured, which is what should be used for design. 328 of 329 is
the site's coverage, which is what matters for knowing how many isolates the
control would detect. The first is deliberately more conservative.

---

## D33 — The 16S control checked against the type-strain catalogue

**Status:** settled — it closes the gap D23 left open, with a result that forces
a correction to it

**Why it was needed.** The internal control was designed on 16S and validated
against 29 exclusion species. For the bacterium's most conserved gene that is too
few: 29 species say nothing about the thousands that live in a gut. D23 noted
that before synthesis it had to be checked against a broad catalogue.

**What it was checked against.** NCBI's `16S_ribosomal_RNA`, the curated database
of 16S sequences from bacterial and archaeal type strains: **27,657 sequences**.
This was chosen over a metagenomic catalogue because it is curated by type
strain — each entry has a reliable taxonomic identification, which is what is
needed to name whatever gives signal. It is automated in module 15.

**The right question.** Not how many species share *some* stretch — in a gene like
this it will always be thousands — but how many carry **at once** the crRNA site
and both primers, which are the only ones that could give full signal.

| Element | Species with partial alignment | With exact match |
|---|---|---|
| crRNA site (28 nt) | 2,899 | **22** |
| Forward primer | 2,345 | **6** |
| Reverse primer | 16,507 | **544** |

**The result that matters: three species carry all three elements.**

> *Clostridioides difficile*, ***Asaccharospora irregularis*** and
> ***Intestinibacter bartlettii***.

Allowing one mismatch in any of the three brings the total to **five**, adding
*Terrisporobacter glycolicus* and *Terrisporobacter mayombei*. All are
Peptostreptococcaceae, *C. difficile*'s own family, which was to be expected and
confirms the result is not an artefact.

**These figures were re-measured on 2026-12-28 and the third species changed**,
from *Romboutsia hominis* to *Intestinibacter bartlettii*. The earlier numbers
came from an older 16S control; this run used the one module 11 currently selects
(position 609, 3,513 of 3,521 copies). The conclusion is unchanged, because the
argument never depended on which species it was: *I. bartlettii* is as much a
human gut inhabitant as *R. hominis*, isolated from human faeces and named for
it. What changed is a name, not a finding (D115).

**Why this matters clinically.** Neither species is an environmental passer-by.
*Intestinibacter bartlettii*, the current third, was described from human faeces
— the genus name says where it lives — and *Romboutsia hominis*, the previous
one, is *"the first human gut-derived representative of the genus Romboutsia,
isolated from ileostoma effluent"* (Gerritsen et al. 2018,
doi:10.1099/ijsem.0.003012). Either way the organism lives in precisely the
sample where *C. difficile* is sought, and a crRNA that does not distinguish it
cannot be presented as species confirmation.

**Consequence for the design.** None for the control itself: it remains valid and
necessary as a **reaction control**, and for that role the result could not be
better — the forward primer covers 8,567 species from 1,491 genera, so any faecal
sample will give signal and an absence means extraction failure or inhibition,
not a true negative. What is withdrawn is the **second role** D23 attributed to
it.

**And why that leaves no gap.** Because species confirmation is already covered,
and better, by **tpiA** (D28): a single-copy gene, a marker validated for this
purpose (Lemee et al. 2004, doi:10.1128/JCM.42.12.5710-5714.2004), with coverage
of 329/329 in the design set and 150/150 in the independent validation. The role
is not lost; it moves to a target that can sustain it.

**Methodological lesson.** The check was carried out because the very decision
proposing the design wrote down its weak point instead of assuming it was sound.
The decisions in this repository should go on declaring what they have left to
verify.

---

## D34 — Coverage by sequence group, not by clade

**Status:** settled — check added (module 16) and passed

**The problem the literature raises.** Module 02 groups isolates by clade and
module 06 designs over the complete set, but neither answers a question that two
2020 papers raise expressly for *tcdB*: whether each crRNA's site covers the
gene's real diversity, which **does not follow the strain's phylogeny**.

Shen et al. (*Commun Biol* 3:347, doi:10.1038/s42003-020-1078-y, PMID 32620855)
subtype TcdB across 3,269 genomes and conclude that *"the distribution of TcdB
subtypes was not completely aligned with the phylogeny of C. difficile"*, because
*tcdB* genes *"not only frequently mutate, but also continuously transfer and
exchange among C. difficile strains"*. Mansfield et al. (*PLoS Pathog*
16:e1009181, doi:10.1371/journal.ppat.1009181, PMID 33370413), over 8,839
genomes, describe how *"TcdB has diversified through extensive homologous
recombination throughout its entire sequence"*, whereas TcdA varies mainly in the
number of repeats in its C-terminal region. The same authors write that *"toxin
sequence variation poses major challenges for the development of diagnostic
assays"*, which is exactly the risk this pipeline has to rule out.

**The concrete consequence.** Selecting genomes by clade does not guarantee that
*tcdB*'s diversity has been covered. A global coverage of 99 % could hide an
entire sequence group without the site.

**What was added.** Module 16 groups isolates by **nucleotide identity of the
gene itself** — 21-mer Jaccard ≥ 0.90, without looking at the typing — and
measures the site's coverage within each group. A whole group without the site is
flagged however small it is, because it is a blind spot and not a rounding error.

**Result:**

Re-measured on 2026-12-28 against the panel the re-ranking selected (D109):

| Gene | Sequences | Groups | Groups fully covered | Coverage |
|---|---|---|---|---|
| *gluD* | 329 | 6 | **6/6** | 100.0 % |
| *tcdC* | 269 | 6 | **6/6** | 100.0 % |
| *tcdA* | 242 | 4 | **4/4** | 100.0 % |
| *cdtB* | 112 | 4 | **4/4** | 100.0 % |
| *cdtA* | 111 | 3 | 2/3 | 99.1 % |
| *tcdB* | 274 | 8 | 6/8 | 98.9 % |

In *tcdB*, the gene the literature singles out as the most recombinant, the two
groups that fail are **tiny**: group 6 holds two sequences, and 271 of 274 carry
the site. *cdtA* lost a group when the ranking moved it to rango 1 — the trade
that bought 0.28 points at RefSeq scale costs one sequence of 38 in one group
here, and the cocktail guide recovers it (D110).

**The previous version of this table was stale**, showing *cdtA* at 3/3 and
listing *tpiA*, which the panel no longer carries as a channel. Like D33's
figures, it was measured once and never re-measured, because module 16 only runs
inside `run_all.sh` (D115).

**What this module does not do.** It does not reproduce either of the two
published subtyping schemes, and it is worth saying why. They are **amino acid**
classifications and **they are not interchangeable**: Shen defines B1-B8 over
3,269 genomes; Mansfield, B1-B12 over 8,839. Any subtype declared must name its
scheme. Here **nucleotide** diversity is measured, which is what the crRNA and the
primers act on, so this module's groups are not equivalent to subtypes and must
not be presented as such.

---

## D35 — Assembly quality: audited, not trimmed

**Status:** settled — audit added to module 01, set left intact

**What was added and why.** NCBI Datasets publishes, per assembly and at no cost,
two metrics the pipeline had been ignoring: `checkm_info` — completeness and
contamination, computed with CheckM v1.2.4 using the species' own marker set —
and `average_nucleotide_identity.taxonomy_check_status`, which says whether the
assembly's taxonomic identification agrees with its ANI against the type genomes.
They are now consulted in module 01 and stored in `calidad.tsv`. CheckM does not
need to be installed to have them.

**What they say about the set.** Of the 329 assemblies, **15 would not pass a
common filter** (completeness < 95 %, contamination > 5 %, or ANI other than
`OK`). Among them, four have the ANI taxonomy check at **`Failed`**, meaning
their identification as *C. difficile* is doubtful, and one drops to **84.2 %
completeness**. The set's median, by contrast, is good: completeness 98.89 % and
contamination 0.40 %.

**The decision: the set is not trimmed.** The reason is not convenience; it is
that the effect was measured and there is none:

| Gene | With all 329 | Excluding the doubtful ones |
|---|---|---|
| *tpiA* | 329/329 | 316/316 |
| *tcdC* | 269/269 | 264/264 |
| *tcdA* | 242/242 | 241/241 |
| *cdtB* | 112/112 | 109/109 |
| *cdtA* | 111/111 | 108/108 |
| *tcdB* | 272/274 | 266/267 |

No coverage changes appreciably. And there is a deeper argument: trimming the set
**would improve the figures without making them truer**, because it shrinks the
denominator. An incomplete assembly that *does* carry the crRNA site is perfectly
valid evidence that the site exists in that strain; incompleteness can only lose
sites, not invent them. Keeping the set is therefore the conservative choice.

**A detail the audit does explain.** Of the two *tcdB* assemblies lacking the
crRNA site, **one — `GCF_945861085.1` — is precisely one of the four with ANI
`Failed`**. In other words, part of the panel's single coverage failure is
probably not biological variation in *C. difficile* but a problem with the
assembly or its identification. The honest figure is still 272/274, but now it is
known what lies behind the two.

**What is left declared.** The metrics are published in `calidad.tsv` so that
whoever reviews the design can apply whatever filter they prefer and see for
themselves that the conclusions do not depend on that choice. That is preferable
to making the decision for them without saying so.

---

## D36 — Primer composition in a genome at 28.9 % GC

**Status:** settled — measured and flagged; the panel does not change, and why is
explained

**Starting point.** A literature review pointed out two things about RPA primers
in this organism. First: **there is no primary source explaining why RPA fails on
AT-rich templates**; the rules in circulation — GC from 30 to 60 %, avoid below
30 % — are manufacturer material, not published results. Second, which is
verifiable and more useful: **none of the RPA primer design tools in common use
filters homopolymers by default**, and in a genome at 28.9 % GC poly-A and poly-T
stretches are frequent.

**What is in the panel.** Measured over the hybridising part, not counting the T7
promoter:

| | Panel | All 40 designs |
|---|---|---|
| Primers below 30 % GC | **4 of 12** | 35 of 40 designs |
| With a homopolymer of 5 bases or more | **3 of 12** | 15 of 40 designs |
| Longest homopolymer | 6 nt | — |

The most exposed primer is `cdtA_rv1`: 25.0 % GC **and** a run of six identical
bases.

**Why it is not used as a filter.** The pipeline's threshold was already
`[0.2, 0.7]`, more permissive than the manufacturers' (0.30) and than ADAPT's own
(0.35). Raising it to 30 % would leave much of a genome that sits at 28.9 %
without primers: it would demand of the design a composition the organism does
not have. What was done instead was to measure it, warn about it and use it as a
tie-breaker.

**Where the tie-breaker goes, and why there.** Ahead of crRNA folding, which may
look counter-intuitive and has a concrete reason: the predicted folding
corresponds to **free RNA**, and the enzyme imposes its own conformation on the
repeat when it binds it, so a poor prediction may have no consequence at all. RPA
amplification, by contrast, happens **with no protein to correct** a primer at
25 % GC or with six identical bases in a row. And behind coverage and margin,
which are what decide the outcome.

> **Later correction (D47).** That ordering was right against folding as D24
> treats it, but it had been placed ahead of the repeat's hairpin as well, which
> is a different matter: the hairpin is the element the enzyme recognises to load
> the guide. Folding now goes ahead of composition.

**The panel does not change, and for the right reason.** Alternatives with
perfect composition exist, but every one of them loses on a higher criterion:

| Gene | Chosen | Better-composed alternative | Why it loses |
|---|---|---|---|
| *cdtA* | r2: 111/111, margin 8 | r4: no low GC, homopolymer 4 | 110/111: one genome fewer |
| *cdtB* | r1: 112/112, margin 10 | r7: perfect composition | margin 6 against 10 |
| *tcdA* | r3: 242/242, margin 10 | r8 | 178/242 |
| *tcdB* | r3: 272/274, margin 3 | r2 | 74/274 |
| *tcdC*, *tpiA* | — | none | — |

Trading coverage or specificity margin for a primer's composition would be a poor
bargain, and the ordering of criteria prevents it. *cdtA* is the only arguable
case: a six-base homopolymer is accepted in exchange for **a single genome** of
coverage. It is noted here in case the laboratory prefers the other option, which
is a legitimate decision.

**What this contributes, to be exact.** Not a different panel, but that whoever
orders the oligos knows in advance which four primers fall below the
manufacturer's recommendation and which one carries the long run. If any of them
fails in the pilot, the first suspect is already identified and will not have to
be hunted for.

---

## D37 — If UHGG is ever used as the exclusion database, it has to be pruned

**Status:** noted in advance; does not affect the current pipeline

**Why this is written now.** The current exclusion database is 29 hand-picked
species, listed under `exclusion_species` in the configuration file, and an
obvious improvement is to replace it with a human gut microbiota catalogue. The
natural candidate is **UHGG**, from MGnify: version 2.0.2 offers 4,744 species
representatives, a manageable size. Before doing that, one thing has to be known
that is not obvious.

**The trap.** **UHGG contains *Clostridioides difficile***. There are two
clusters:

- `MGYG000002369` — *s__Clostridioides difficile*, 377 genomes
- `MGYG000002370` — *s__Clostridioides difficile_A*, the second species GTDB
  splits the taxon into

Using it as-is as an exclusion database would make **every** guide in the panel
look non-specific, because they would be hitting their own target. The failure
would not raise an error: it would give a clean, wrong result, which is the worst
kind of failure. **Both** clusters have to be removed, not just the first.

**What else is worth doing.** Exclusion should **vary by target gene**, because
the dangerous organisms are not the same ones:

- For the toxin genes, what matters are the carriers of homologues of the large
  clostridial toxins — *Paeniclostridium sordellii* (TcsL, TcsH), *Clostridium
  perfringens* (iota toxin), *Clostridium novyi* (TcnA) — which are
  taxonomically distant but carry the closest nucleotide homologues. All three
  are already in the current database, and module 08 detects precisely
  *P. sordellii* against *tcdB*, confirming that the current panel points where
  it should.
- For ribosomal targets the taxonomic neighbours rule, and for that module 15
  already uses NCBI's 27,657 type strains, a better instrument than UHGG.

**Current status.** No migration has been made. The 29-species database covers
the two categories the literature points to and the panel passes its checks. This
decision exists so that, the day it is expanded, the pruning is not forgotten.

---

## D38 — Validation against all of RefSeq: three measurement errors and a better panel

**Status:** applied — module 17; the panel changes in three genes and its failures
are halved

**Starting point.** The pipeline designed on 329 genomes and validated on 150
more. Of the species' 38,624 public assemblies it was using 1 %.

**Which set, and why not all 38,624.** Of those, **34,455 are contigs**:
fragmented surveillance assemblies in which a gene can be split across two.
Counting them as design failures would attribute an assembly defect to the crRNA.
The right set is **RefSeq**: 3,547 curated assemblies, of which **3,514 pass** the
quality filter (completeness ≥ 95 %, contamination ≤ 5 %, ANI taxonomy check
correct). Discounting those already used leaves **3,207 new genomes**, ten times
the design set.

**The measurement needs no annotation** — searching for the site on both strands
is enough — but it does need a correct denominator, and that is where the
difficulty lay. A genome may give no signal because **the gene is not there** —
non-toxigenic strain, or no binary locus — which is not a failure, or because
**the gene is there and the site has changed**, which is. Separating the two
properly took three attempts, and it is worth writing down why, because all three
versions gave plausible results and two were false.

**Error 1: each design measured against its own denominator.** The first version
took the gene to be present if the design being measured found its site or its
primer. That way each design is measured against a different denominator, and the
one favoured is precisely the one that recognises fewest genomes, because the
ones it misses do not enter its denominator instead of counting as failures.
Under that method *cdtB* r6 gave **100.00 %** and looked like the gene's best.
With a common denominator it has four failures and there are six better designs.

**Error 2: union of probes.** The second version took the gene to be present if
**any** design of the gene found it. One design whose site appears outside the
gene is then enough to inflate every other design's denominator, and with *cdtB*
that happens: its r10 design hits in 92 % of genomes when binary toxin is present
in a quarter of strains. Result: coverages of 31 % in correct designs.

**Error 3: the majority rule, and a primer counted ten times.** The third version
required a majority of the probes, with two defects. With two candidates,
"majority" amounts to unanimity, which is why *tpiA* — housekeeping, present in
almost every strain — came out absent in 291 genomes. And the fallback to the
primer when no site appears counted **one vote per candidate**, when all
candidates of a gene share the panel's primer: ten votes at once, enough to
declare present a gene for which not a single site appears. That inflated *cdtB*'s
denominator by 65 genomes. It was checked by downloading them: **65 of 67 have no
*cdtA* or *cdtB* site at all**, that is, they do not carry the binary locus.

**The criterion that remained.** The gene is present if **at least a third** of
the gene's probes find it, never fewer than one, and the fallback to the primer
counts **once**. It is robust at both extremes: it neither demands unanimity with
few candidates nor lets one anomalous design decide for the rest. The check that
it works is that *cdtA* and *cdtB*, which sit in the same locus, now give almost
equal denominators — 725 and 730 — where before they differed by 70.

**The resulting panel, and what changes:**

| Gene | Before | Failures | Hairpin | | Now | Failures | Hairpin | Margin |
|---|---|---|---|---|---|---|---|---|
| *cdtA* | r2 | 2 | 0.444 | → | **r5** | **0** | **1.000** | 5 |
| *cdtB* | r1 | 27 | 1.000 | → | **r7** | **2** | 1.000 | 6 |
| *tcdB* | r3 | 58 | 1.000 | → | **r7** | **38** | 1.000 | 3 |
| *tcdA* | r3 | 2 | 1.000 | = | r3 | 2 | 1.000 | 10 |
| *tcdC* | r2 | 5 | 1.000 | = | r2 | 5 | 1.000 | 8 |
| *tpiA* | r1 | 0 | 1.000 | = | r1 | 0 | 1.000 | 6 |

**The panel's failures drop from 94 to 47**, and all six hairpins are intact,
where *cdtA*'s had been degraded to 0.444.

**An adjustment to the selection criterion, with reasons.** Coverage at scale
enters ahead of everything else, in half-point bands so that a difference of one
or two genomes does not sacrifice specificity. And the specificity margin
**saturates at 5**: above four or five mismatches no published Cas13a model
distinguishes anything — Gootenberg demonstrates discrimination with two, one
synthetic and one natural, and Leski's model is trained over zero to four — so a
margin of 9 is not better than one of 8 in any measurable sense. Treating them as
different made one surplus unit of slack weigh more than a five-base homopolymer
in a primer, which does have a known effect. With saturation, *cdtB* picks r7,
the only design of the gene with impeccable primer composition: none below 30 %
GC and no run of more than three identical bases.

**A pipeline bug this uncovered.** When a design with **two reverse primer
variants** entered the panel — differing by one nucleotide, because the
population carries both — module 12 declared *tcdB*'s synthetic template invalid.
It was not: the template is built from one strain, which carries one of the two,
and the module always checked the first. It now requires that **some** variant be
complete. The bug had been there from the start, without showing itself because
no design in the earlier panel had more than one variant.

**Status.** 6 crRNA of 64 nt, all with the direct repeat; 13 primers — one more,
because of *tcdB*'s second variant; 10 templates with no failures; 31 tests
green.

---

## D39 — The same error three times: one probe is not evidence enough

**Status:** fixed in modules 12, 14 and 17

**The pattern.** Taking validation to scale turned up the same error three times
in three disguises, and it is worth writing down because it is easy to repeat and
gives no symptom: **deciding a biological fact with a single probe**.

| Where | What was decided with one probe | What went wrong |
|---|---|---|
| Module 12 | whether the synthetic template contains the primer | it declared a correct template invalid, because it checked only the first of the primer's two variants and the template's strain carries the other |
| Module 14 | whether an assembly carries the gene | one of *cdtA*'s four anchors appears in 111 of the 150 assemblies when the gene is present in 40, and on its own it put 71 genomes without the gene into the denominator: the figure fell from 1.000 to 0.36 |
| Module 17 | whether a genome carries the gene | the fallback to the primer counted one vote per candidate when they all share the same one, and ten votes at once declared present a gene for which not a single site appears: 65 genomes without the binary locus counted as *cdtB* failures |

**Why it is invisible.** In all three cases the result is plausible. A template
that "fails" a check, a coverage of 0.36 in an accessory gene, an accessory gene
present in more strains than expected: none of the three figures shouts that
something is wrong. The first version of the measurement at scale even gave
**100.00 %** to a design that, measured properly, is seventh of ten in its gene.

**The rule that remains.** Wherever presence is decided, **concurrence** is
required: two anchors in module 14, a third of the probes in module 17, any of
the variants in module 12. And the design's own oligos do not count as evidence
that the gene is there, because a 30 nt stretch can appear outside its gene and
because it makes the measurement circular.

**How it is checked that it is now right.** Three contrasts, none of them based on
the measurement itself:

- *cdtA* and *cdtB* sit in the same locus, so their denominators should be almost
  equal: they are, 725 and 730, where before they differed by seventy.
- Binary toxin should appear in roughly a quarter of strains: it comes out in
  23 % of the RefSeq assemblies and in 40 of the 150 in the holdout.
- *tpiA* is housekeeping and should be in practically all of them: 3,198 of
  3,207.

**Effect on the published figures.** The holdout becomes 1.000 in five of the six
genes and 0.992 in *tcdB*, and *tcdB*'s amplicon goes from being found in 0 of the
150 assemblies to being found in 127 — the same separator bug fixed in module 12.

---

## D40 — The discriminating crRNA, measured with the second LwaCas13a model

**Status:** applied — module 10 reports the descriptors; the design does not
change

**Why this model and not another.** Only two activity models trained on
**LwaCas13a**, the enzyme in this assay, exist: ADAPT's, which the pipeline
already uses for design, and Leski et al. 2023's, a RuleFit classifier with 95 %
accuracy and AUC 0.97 over collateral activity (doi:10.1038/s41598-023-33494-4,
PMID 37081092). Everything else in circulation — cas13design, TIGER, DeepCas13 —
is trained on **RfxCas13d**, a different orthologue, and does not apply here.

**What that model measures.** According to the paper, the descriptors that weigh
most on whether a guide-target pair gives signal are, in order: the **number of
mismatches**; the **interquartile range of their positions**, where 14 means an
even spread along the spacer and departing from 14 means they are clustered; the
**position of the mismatch closest to the 5' end**; and the **identity of the
nucleotide at the first protospacer flanking site**.

**The *tcdC* discriminating crRNA, measured this way:**

| | Against its own allele (RT027) | Against the other allele |
|---|---|---|
| Mismatches | 1, the synthetic one | 2 |
| Position of the most 5' one | 5 | 3 |
| Distance between extremes | — | 2 |
| IQR | — | **1.0**, against 14 |
| PFS #1 | A | A |

The PFS is favourable: LwaCas13a prefers that nucleotide not to be G. And there
are no three consecutive mismatches in the seed region, a configuration with
which, in that work, **no pair gave positive signal**.

**The finding that matters.** The paper locates the spacer regions that weigh
most, and one of them is **5-8**, which it identifies as *"the HEPN-nuclease
switch 5-8 region responsible for inducing collateral RNase activity"*. This
design's synthetic mismatch is at **position 5**, that is, inside that switch.

That does not contradict the Gootenberg rule that put it there (D10): it explains
it. Position 5 works for discrimination precisely because it touches the
mechanism that generates the signal, so that one mismatch lowers it and two
suppress it. But it has a consequence worth writing down before the experiment:
**the design also lowers the signal of its own target**, not only that of the
allele it means to exclude. By how much, no calculation says. If RT027's signal
turns out too low in the pilot, the first parameter worth moving is the position
of the synthetic mismatch, outwards from region 5-8 and without entering the
central seed 8-16.

**What is not done, and why.** Activity is not predicted with this model. It is
trained on a virus — Lassa — just as ADAPT's is, and it is not published in
directly usable form. What the module does is write down the descriptors it would
be measured with and warn which critical regions the mismatches fall in, which is
actionable information without faking a prediction we do not have.

---

## D41 — In silico amplification: what oligo-by-oligo analysis does not see

**Status:** applied — module 18; a real non-specific amplicon appears and is shown
not to give signal

**The gap.** Module 08 checks that **each oligo separately** resembles nothing in
the exclusion database, and the panel passed. But an RPA does not amplify from
one oligo: it amplifies when **two** land on the same template, facing each other
and at a distance the polymerase can cover. Two oligos that individually look
harmless can form an amplicon between them in a non-target organism, and that
check was missing.

**Why isPcr is not used.** It is the usual tool — PathoGD uses it, for example —
and it is not available in this environment's conda channels, but the underlying
reason is different: **isPcr simulates a PCR**. It requires near-exact matching at
the 3' end because that is what Taq needs in order to extend. RPA works with a
recombinase, tolerates more mismatches and does not depend on that terminal
match, so isPcr would give an optimistic answer. The module uses BLAST with a lax
threshold — 80 % identity over at least three quarters of the oligo — and then
imposes the geometric conditions, which is what the reaction really requires:
convergent orientation and fewer than 1,000 nt between the two sites, the limit
the configuration file already set for spurious amplicons.

**What it finds.** Of the panel's 13 primers, 21 sites in 12 sequences of the
exclusion database, and **one possible amplicon**: the species marker's two
primers would amplify 92 nt in *Romboutsia ilealis* at 96.9 % identity. That
organism is in the exclusion database precisely for being a gut commensal, and
module 08 did not detect it because neither oligo, on its own, passes its
threshold.

**Why it does not invalidate the panel, and how that is checked.** A false
positive requires **both layers** to fail: the RPA must amplify and the crRNA must
recognise what was amplified. The module measures the second rather than assuming
it: the crRNA site has **5 mismatches** in that organism, spread along the 28
positions rather than clustered at one end. With five mismatches Cas13a does not
cleave — the discrimination Gootenberg describes operates with one or two, and
Leski's model is trained over zero to four — so **the reaction would amplify
without giving signal**.

What it does imply, noted for the pilot: if *R. ilealis* is abundant in a faecal
sample, **it would consume species-control primers** without producing signal,
which can lower that control's sensitivity in exactly the most heavily loaded
samples. It is a competition effect, not a specificity one, and it shows up in
the pilot by comparing the control's signal across samples.

**Dimers.** All 91 oligo pairs in the panel are evaluated with primer3, including
each oligo with itself. The most stable is a primer with itself, at ΔG
−9.68 kcal/mol and Tm 32.6 °C. **None is discarded**: the ΔG rules in circulation
are from PCR, and there is no validated threshold for RPA, which works at
37-42 °C with single-strand binding proteins that change the equilibrium
entirely. What the module does is rank them and name the most stable, so the
laboratory knows which to look at first if a reaction gives signal without
template.

---

## D42 — Paralogues: the pangenome question this panel actually needed

**Status:** applied — module 19; measured rather than installing a whole
pangenome pipeline

**The gap.** All the specificity analysis looked **outwards**: the oligos against
other species (module 08) and the primer pairs against them (module 18, D41).
Looking inwards was missing. If *C. difficile* carries a paralogue of a target
gene in its own genome, a crRNA could recognise both copies, and then that
channel's signal no longer means what the panel says it means.

The question was not idle. *tcdA* and *tcdB* are recognised paralogues: both are
large glucosyltransferases of the same family and share domain architecture. And
*cdtA* and *cdtB* are the two components of a binary toxin with homologues
described in other *Clostridium* species.

**Why neither Panaroo nor PPanGGOLiN was installed.** Panaroo is not in this
environment's conda channels; PPanGGOLiN is. But the underlying reason is that
what they would contribute here does not repay what they cost. Both require
**re-annotating the whole set** and return a classification — persistent, shell,
cloud — that this pipeline already has measured directly and over more genomes:
the species marker appears in 329 of 329 design genomes and in 3,198 of 3,198 in
the validation at scale (D38), and the toxin genes in the subsets biology
predicts. What those tools would add on top of that is precisely paralogue
detection, and that is measured over the sequences with no annotation in between.
So it is done that way, and it is stated that the pangenome classification was
obtained by other means.

**First result, and it is the unexpected one.** No pair of target genes reaches
70 % nucleotide identity over 100 nt or more — not even *tcdA* with *tcdB*. They
are paralogues at the protein and domain-architecture level, but at nucleotide
level they have diverged enough that a permissive BLAST does not pair them. For
an assay that works on RNA, which is what matters here, that divergence is the
one that counts.

**Second result, the decisive one.** What matters is not whether the genes
resemble each other, but whether **any crRNA in the panel recognises a gene that
is not its own**. All 48 possible crRNA-against-foreign-gene pairs are measured:

| crRNA | gene examined | Minimum mismatches |
|---|---|---|
| *tcdB* | *cdtB* | 7 |
| *tcdC* | *cdtB* | 8 |
| *tcdC* | *tcdE* | 8 |

The minimum across the 48 pairs is **7 mismatches**. The pipeline requires 3
against other species (`min_margen_spacer`) and warns below 5
(`max_mismatches_spacer`), so 7 sits comfortably above both thresholds. At that
distance Cas13a does not cleave: **each channel's signal means what the panel
says it means.**

**Note on the thresholds.** This module's first version warned below 8, a number
that came from nowhere: it had simply been chosen. With it, the *tcdB*/*cdtB*
pair triggered a false alarm. The thresholds are now read from the configuration
file, where the rest of the pipeline keeps them, and are no longer written by
hand in each module.

---

## D43 — Reproducibility: versions, accessions, date and a comparable metric

**Status:** applied — module 20, and ADAPT's metric added to module 14

**What was missing for someone else to repeat this.** An in silico design is not
reproducible merely because the code is published. Three more things are needed,
and none was written down: the **exact versions** of the tools that produced it,
the list of **accessions** it was computed over, and the **date** they were
downloaded, because public databases grow and the same command, tomorrow, does
not return the same set. Without the date, the coverage figure can neither be
reproduced nor refuted.

Module 20 writes all three, plus the SHA-256 fingerprint of the files that define
the result and the code's commit, with a warning if there are uncommitted
changes:

| | |
|---|---|
| ADAPT | v1.6.0 (in its own environment, D06) |
| MAFFT | 7.526 |
| BLAST+ | 2.17.0+ |
| ViennaRNA (RNAfold, RNAplfold) | 2.8.0 |
| primer3 | 2.6.1 (core), 2.4.0 (python) |
| seqkit / datasets / barrnap | 2.14.0 / 18.44.1 / 1.10.5 |
| Biopython | 1.88 |
| Genomes | 329 accessions, downloaded up to 2026-12-23 |

It does not replace a container or a DOI-bearing deposit: it prepares them. What
it writes is exactly what has to be archived or cited.

**A metric that can be compared.** The pipeline measured its coverage with a
criterion of its own. ADAPT, the tool that designed the guides, reports its own
as the **fraction of genomes detected at an objective of 85 % or more** (Metsky
2022). Module 14 now reports both, so that the holdout figure is legible to
someone who knows ADAPT and not only to someone who reads this repository: **all
6 of 6 genes reach that objective** across the 150 independent assemblies, with
the lowest at 0.992.

**What this does not fix.** The versions are recorded, not pinned: the module
reads them, it does not impose them. Pinning them properly requires a container
or a resolved environment file, and that is packaging work, not design work.

---

## D44 — A second crRNA for *tcdB*, inside the amplicon already being amplified

**Status:** proposed, with the panel's filters passed; integrating it into the
panel is the laboratory's decision. Settled in D48, which fixes *tcdB* at r7 and
puts the cocktail into the synthesis list

**The gap.** Three isolates of 274 do not carry the panel's *tcdB* site, and they
are what keeps its coverage at 98.9 % while the other five genes are at 100 %.
They belong to two subtype groups module 16 had already flagged.

**Why a defined cocktail and not a degenerate base.** There is no published
evaluation of degenerate positions in Cas13a crRNA. A degenerate position in a
synthesised oligo is physically a mixture with uncontrolled stoichiometry and no
per-member activity prediction, so the weakest member sets the limit of detection
without anyone knowing which it is. Two separate oligos each have their own known
activity and coverage.

**The restriction imposed, and why.** The module looks for the second site **only
inside the amplicon the panel already amplifies**. A second crRNA elsewhere in
the gene does exist — ADAPT's r10 candidate, at 4213-4362, also reaches all
three — but it would require **two primers of its own and a second region to
amplify in the same reaction**, with competition between amplicons into the
bargain. That is a different decision, and it is not taken here.

**The trap, which is the instructive part.** Of the 11 windows in the amplicon
that reach all three orphans, **three cover all 274 isolates**, which is perfect
coverage. All three have **specificity margin 0**: they are conserved outside the
species too, which is precisely why they are so conserved within it. Had the
criterion been coverage, a site would have been chosen that does not distinguish
*C. difficile* from its neighbours.

**The result.** Of the 11 windows, nine are discarded: six for margin 0, two for
disturbing the repeat's hairpin, one for having G at the flanking site, the
nucleotide LwaCas13a tolerates worst. What remains is site **+91 of the
amplicon**:

| | Value |
|---|---|
| Coverage on its own | 273/274 |
| **Cocktail coverage with the current crRNA** | **274/274** |
| Specificity margin | 4 (the panel requires 3) |
| Repeat hairpin | **intact, 36/36** |
| Flanking site #1 | A (favourable: not G) |
| Mismatches against the panel's nearest gene | 7 (*tcdA*) |
| Mismatches against the cocktail's other site | 22 |
| Separation between the two sites | 50 nt, no overlap |
| Cost | **one oligo**; it shares the panel's primers |

**What has not been done.** It has not been integrated into the synthesis file.
Interference between crRNA co-incubated in a Cas13a reaction **is not measured in
any published study** — competition for the protein, reporter depletion
kinetics — so the cocktail gains in silico coverage in exchange for an
experimental unknown. Two crRNA sharing an amplicon and 50 nt apart is the least
risky configuration available, but the decision to synthesise it belongs to the
laboratory, not the pipeline.

---

## D45 — The whole family in the exclusion database, and what it uncovered

**Status:** applied — 29 species become 65; the panel does not change, but the
species control now carries a measured risk

**Why the family and not a microbiota catalogue.** The plan was to expand the
exclusion database with a gut catalogue, UHGG or HumGut. Their servers are not
allowed from this environment, and `nt_prok` is **120 GB** against 45 GB free
(NCBI metadata queried live: 8,990,813 sequences, 43 volumes, 2026-12-07). But
there was a better option for the risk that really matters:
**Peptostreptococcaceae**, *C. difficile*'s own family. A close relative
resembles it in sequence far more than any gut organism, and the earlier list
held only five of them. NCBI serves 41 reference species; 37 were missing. The
database goes from 29 to **65 species**.

**What did not change.** None of the 37 new species puts at risk the five
channels that decide the diagnosis. The toxin genes are exclusive to
*C. difficile*, and that is now confirmed against its closest relatives: **zero
spurious amplicons** for *tcdA*, *tcdB*, *tcdC*, *cdtA* and *cdtB*.

**What did change, and it is the finding.** The **species control**'s crRNA moves
to `RISK`. The nine spurious amplicons module 18 finds with the expanded database
are **all its own**, and all within the family:

| Organism | crRNA mismatches |
|---|---|
| *Romboutsia maritimum* | **3** |
| *Romboutsia hominis* | **3** |
| *Romboutsia sedimentorum* | 4 |
| *Asaccharospora irregularis* | 4 |
| *Romboutsia ilealis* | 5 |
| *Faecalimicrobium dakarense* | 5 |
| *Romboutsia timonensis* | 6 |
| *Romboutsia weinsteinii* | 6 |
| *Tepidibacter mesophilus* | 7 |

It was foreseeable and it is inherent: *tpiA* is a housekeeping gene, and a
housekeeping gene is conserved precisely among relatives. What used to be an
assumption is now a measurement.

**The two cases at 3 mismatches, with D40's descriptors.** In *R. hominis* the
mismatches fall at positions 11, 14 and 23, with IQR 6.0. Two of the three are
inside the **central seed 8-16**, which Leski et al. describe as hypersensitive
to mismatches, and that works in our favour: those are the positions that
penalise cleavage most. But that work's model is trained over 0-4 mismatches and
classifies with 95 % accuracy, which means **some pairs with three mismatches do
give signal**. The outcome is not predicted: it is left measured.

**Why the design is not changed.** *tpiA* has only two candidates, and neither
meets both conditions. The panel's covers **329/329** with spacer margin 3, but
amplifies in nine relatives. The other amplifies in none, but loses three genomes
and its spacer sits at **a single mismatch** from 26 species, so it entrusts all
specificity to the primers never failing. Between a risk confined to two species,
with the mismatches in the region that tolerates them worst, and one spread over
26 that depends on a single layer, the first is kept.

> **Settled in D47.** This dilemma was resolved by changing the gene rather than
> the window: *gluD* has no spurious amplicon in any of the 65 species.

**The actionable part.** *Romboutsia hominis* and *Romboutsia maritimum* are the
two **obligatory negative controls for the pilot**. If the species control gives
signal with them, the gene has to change, not the window. And it is worth
remembering that the diagnosis does not hang on this channel: a positive control
with all five toxin channels negative is reported as absence of toxigenic
*C. difficile*, which is the right conclusion even if the control reacted with a
relative.

---

## D46 — One primer does not make an amplicon: the same error, a fourth time

**Status:** fixed; the panel changes design in *cdtB* and coverage at scale
improves in every gene

**How it surfaced.** Expanding the exclusion database (D45) changed the
specificity margins, and the selection criterion — coverage, then margin, then
activity (D19) — chose a different candidate for *cdtB*: the one that had margin
6 dropped to 4 with the 36 new species, and another with **margin 8** moved to
the top, with the same 112/112 coverage and an equally intact hairpin. The panel
changed one crRNA and two primers.

Revalidating at scale, *cdtB* collapsed to **29.91 %**. But the numerator had not
fallen: 708 genomes with the site, against *cdtA*'s 705. What had grown was the
denominator, from 730 to **2,367**.

**The contrast that gave it away** is the one D38 established: *cdtA* and *cdtB*
are the two components of the same binary locus, so **a genome carrying one
carries the other**. *cdtA* measured 705 with zero failures; *cdtB* claimed to
have the gene in 1,662 more genomes. Impossible.

**The cause.** Four of the genomes flagged as failures were downloaded and
examined one by one: none has the *cdtA* site, nor the *cdtB* site, nor *cdtA*'s
primers. The only thing they have is **one of *cdtB*'s two primers**. The module
counted them as "the gene is present" on that single match, and put them in the
denominator as design failures.

The bug was in two places in the code, and it is the usual one:

1. Reading the panel, only the **forward** primer was stored (`partidor_fw_T7`);
   the reverse one was never read.
2. The fallback asked with `any(...)` about the stored primers, that is, **one
   was enough**.

Without both primers there is no amplicon. Fixed: both are read and both are
required. (With a sentinel, too, because an absent primer leaves an empty string
and `"" in text` is always true, which would have left the bug open by another
route.)

**This is the fourth time.** D39 already collected three appearances of the same
error in three modules: one probe, one anchor, one primer counted per candidate.
Now, one primer of two. In all four the resulting figure was plausible and the
error only emerged through an external contrast that did not depend on the
measurement itself. D39's rule — require concurrence, and check against something
independent — was not enough because it was applied to the sites and not to the
primers.

**The figures, before and after.** The old measurement had an inflated
denominator in every gene, not only in *cdtB*; the corrected criterion removes the
genomes that got in through a lone primer:

| Gene | Coverage before | Coverage now | What changed |
|---|---|---|---|
| *cdtA* | 100.00 % | 100.00 % | nothing |
| ***cdtB*** | 99.73 % | **100.00 %** | design **and** criterion |
| *tcdA* | 99.93 % | 99.96 % | criterion only |
| ***tcdB*** | 98.63 % | **99.26 %** | criterion only |
| *tcdC* | 99.82 % | 99.96 % | criterion only |
| *tpiA* | 100.00 % | 100.00 % | nothing |

The panel's total failures go from **47 to 22**. The attribution is separable
because only *cdtB* changed design: the improvement in the rest is entirely down
to the corrected criterion. In *tcdB*, for instance, the denominator falls from
2,718 to 2,703 — the fifteen genomes that were getting in through a lone primer.

> **Rectified in D47.** These figures were themselves measured with a circular
> denominator: with one probe per gene, a genome where that design fails left the
> denominator instead of counting as a failure. The true figure is 47 failures,
> not 22. The correction is described in D47.

---

## D47 — The species marker moves from tpiA to gluD, and two defects in the selection criterion

**Decision.** The species control is no longer *tpiA* but *gluD*, the glutamate
dehydrogenase gene. Reviewing it also turned up two errors in the order module 09
uses to choose between candidates; fixing them changed the chosen design in four
of the panel's six genes and improved coverage in all of them.

**Why it was reviewed.** D45 left a loose end: the nine spurious amplicons module
18 finds when the exclusion database is expanded to 65 species were **all
*tpiA*'s**, and all within Peptostreptococcaceae. In two species — *Romboutsia
hominis* and *Faecalimicrobium dakarense* — the crRNA sat at just three
mismatches. As was written then: if the species control gives signal with them,
the gene has to change, not the window. D28 had justified *tpiA* by saying that
"the crRNA keeps a margin of 6 mismatches against the exclusion species, so
specificity does not suffer". That premise was measured against 29 species and
stopped holding with 65.

**What was compared.** Five single-copy genes annotated in the assemblies were
measured — *gluD*, *recA*, *gyrB*, *slpA* and *tpiA* itself — by presence across
the 329 genomes, number of 28 nt windows identical in all of them, and best margin
against the 65 exclusion species:

| Gene | Genomes | Identical windows | Best margin | Median |
|---|---|---|---|---|
| **gluD** | 327 annotated | **361** | **11** | 4 |
| recA | 327 | 65 | 8 | 2 |
| tpiA | 329 | 116 | 6 | 1 |
| gyrB | 329 | 73 | 2 | 0 |
| slpA | 327 | 0 | — | — |

*slpA* is ruled out from the start: it has not a single 28 nt window identical
across all genomes, which was to be expected because it is the gene used for
strain typing, hypervariable by design. *gyrB* is the worst despite being
annotated in all 329.

**The two genomes without annotation.** *gluD* appeared in 327 of 329 GFF files,
two fewer than *tpiA*. This is not absence of the gene: in GCF_000152665.1 and
GCF_001447175.1 all three fragments of the reference gene that were searched for
are present in the assembly. It is an annotation failure, not a content one, and
module 03 extracts *gluD* from all 329 with zero exclusions. *gluD*'s only
apparent disadvantage did not exist.

**Clinical support.** *gluD* encodes the GDH antigen, which is the first step of
the two-stage algorithms recommended for *C. difficile* diagnosis: Davies et al.
2015 validate it as a screening test with sensitivity above 93 % and 95 %
agreement (doi:10.1128/JCM.00649-15, PubMed PMID 25788549). More pertinent still,
Kouhsari et al. 2019 validate in stool a real-time multiplex PCR with **exactly
this project's panel** — gluD, tcdA, tcdB and cdtB — over 250 patients: 91.45 %
sensitivity, 99.54 % specificity, and 100 % analytical specificity against enteric
and non-*C. difficile* strains (doi:10.7754/Clin.Lab.2018.180735, PubMed PMID
30969066). *tpiA* is validated too (Lemee 2004, Kilic 2015), so the change does
not swap a doubtful marker for another: it swaps one validated marker for another
validated one that also measures better.

**The result that closes the question.** With *gluD* in the panel, module 18 finds
**no** spurious amplicon in any of the 65 exclusion species, against *tpiA*'s
nine. In module 14's independent set it covers 150 of 150. At RefSeq scale it
covers 99.97 %. *tpiA* is kept in the config with a context role: it is still
designed and measured, because it serves for comparison, but it does not enter the
synthesis list.

**First defect in the criterion: the small set's coverage broke ties ahead of the
margin.** The ordering key began with coverage at scale, and continued with
coverage in the design set ahead of the specificity margin. In *cdtA* that
separated two candidates by **a single genome out of 111** — one covered 110 and
the other 111 — and that was enough to prefer a margin of 3 over one of 8, when at
scale both cover 705 of 705. The nine-tenths-of-a-point difference in the small
set was noise; the five mismatches of slack were not. Now, when a measurement at
scale exists and ties, the design set's coverage goes behind the margin; when
there is none, it stays in front, because then it is the only coverage measure
available.

**Second defect: crRNA folding went behind primer composition.** D26 says folding
enters "ahead of accessibility, but behind coverage and margin", and the code's
comment repeated it, but in the ordering tuple it ended up after the primers' GC
and homopolymer. The consequence showed in *cdtA*: the criterion was choosing a
design with the repeat's hairpin deformed to 44 % and eleven spacer bases paired
against the repeat, in exchange for better-composed primers. The hairpin is what
the enzyme recognises in order to load the guide: if it deforms there is no
reaction for a comfortable GC to rescue, whereas a primer at 25 % GC amplifies
worse but does amplify. Folding now goes ahead of composition. All six crRNA in
the panel keep their hairpin at 100 %.

**Why the two defects surfaced together.** Neither was visible with the 29-species
database, because the margins were looser and ties were rarer. Expanding the
database to 65 species tightened the margins, ties multiplied, and the
tie-breaking order began to decide in earnest. Both errors had been in the code
since D36 and D38 without visible consequence.

**Third defect, and the most deceptive: the denominator of the validation at
scale depended on the design being measured.** Module 17 decides whether a gene is
present in a genome by a vote of the gene's probes. Measuring all candidates there
are ten per gene and the denominator comes out common, which is what D38 was
after. But measuring only the panel there is **a single probe per gene**, so the
gene was declared present if that same design found it: a genome where the design
fails left the denominator instead of counting as a failure, and the design that
covered worst was the one that scored best. With *tcdB* the difference was 36
genomes, and the same design gave **100.00 %** measuring the panel and **98.68 %**
measuring all candidates. The second is the right one. Now the gene's presence is
always voted on by all 46 designs from module 07, whether they are being measured
or not, and the two ways of measuring give the same figure.

This forces a correction to previously published figures: the 22 failures that
appeared in the README were measured with the circular denominator, and the true
number is **47**. The number rises because the measurement stopped hiding
failures, not because the panel covers less.

**Comparison with the same yardstick.** Measuring both panels with the common
denominator, the change of criterion and of control leaves:

| Gene | Previous panel | New panel | Difference |
|---|---|---|---|
| *cdtA* | 99.72 % | **100.00 %** | +0.28 |
| *cdtB* | 99.58 % | 99.58 % | = |
| control | *tpiA* 100.00 % | *gluD* 99.97 % | −0.03 |
| *tcdA* | 89.72 % | **99.93 %** | **+10.21** |
| *tcdB* | 97.94 % | **98.68 %** | +0.74 |
| *tcdC* | 99.82 % | 99.82 % | = |

The large gain is in *tcdA*, where the previous design was losing ten points for
having been chosen with the small set's coverage ahead of the margin. The control
gives up three hundredths of a point in exchange for going from nine spurious
amplicons to none, which was the reason for the review.

---

## D48 — tcdB returns to r7 with its second crRNA, and the cocktail enters the synthesis list

**Decision.** *tcdB* is fixed at design r7 and the second crRNA module 21 proposes
for it becomes part of the panel. The cocktail shares the first one's primers, so
the channel changes neither chemistry nor amplicon.

**Why, and what it costs.** The criterion corrected in D47 took *tcdB* to r10,
which beats r7 by one mismatch of margin (4 against 3). At scale **a single genome
out of 2,720** separates them, which is noise; but r10 admits no rescue: the only
window reaching its eight orphans has the hairpin at 34/36 and PFS G, which
LwaCas13a disfavours. With r7, module 21 finds window +91: joint coverage
**274/274**, margin 4, hairpin **36/36** intact, PFS A, 22 mismatches from the
first site and 50 nt of separation without overlap, and 7 mismatches against
*tcdA*, the nearest foreign gene.

**How it is fixed, so that it stays reproducible.** The criterion was not touched:
`panel.fijados` was added to the config, naming the design with its reason beside
it. A fixed design beats the automatic ordering **only if it still passes the hard
filters** — fixing by hand breaks ties among candidates that are already eligible,
it does not bypass specificity — and if it does not pass them, the module warns and
uses the criterion. The reason the automatic ordering cannot settle this is
fundamental: it evaluates each candidate separately, and rescuability is a
property of the pair, not of the design.

**Which cocktail enters is also decided in the config.** Module 21 proposes a
second crRNA whenever it finds a viable window, and `panel.coctel` names the ones
that enter. Each is one more oligo to order, so the list does not grow by itself.

**Three measurement failures this uncovered, all three of the same kind: the
panel being measured was not the panel being synthesised.**

- **Coverage at scale was being overwritten.** Module 17 replaced its file on every
  run, so measuring only the panel erased the other candidates' measurements, and
  module 09 was left without the data it compares alternatives with: it went back
  to deciding by the design set's coverage and **recovered the designs that very
  comparison had discarded** — *tcdA* returned to the r4 at 89.72 %. Measurements
  now accumulate, and each key is rewritten only if the run measures it again.
- **The holdout could not see the cocktail.** It took only the rows of type
  `crRNA`, so the second crRNA did not count and the isolates it exists to rescue
  went on counting as failures.
- **The validation at scale could not see it either.** Same as the holdout.

**What the cocktail actually contributes, measured in all three sets.** In the
design set it completes coverage to 274/274, which is what it was chosen for. In
module 14's independent set it **rescues nothing**: the single assembly *tcdB*'s
first crRNA misses is missed by the second as well, and the figure stays at 0.992.
At RefSeq scale, by contrast, it does rescue: *tcdB* goes from **98.64 %** with the
first crRNA to **99.38 %** with both, recovering **20 of the 37 genomes** the first
one misses. That is the figure that decides the comparison with r10, which stops at
98.68 % and admits no second crRNA:

| | r10 (automatic criterion) | r7 + cocktail (fixed) |
|---|---|---|
| Coverage at scale | 98.68 % | **99.38 %** |
| Design set | 266/274 | **274/274** |
| Sequence groups | fails one of 7 | fails one of 2 |
| Oligos | 19 | 20 |

Measuring the cocktail was necessary to know this: with module 14 alone the
conclusion would have been that it contributes nothing, and with the design set
alone, that it completes coverage to 100 %. Neither describes well what it does.

---

## D49 — A second crRNA for every gene, and a code review

**Decision.** Module 21 now looks for a second crRNA in **every** gene of the
panel, not only where the first one leaves isolates uncovered. Five of the six
genes get one; *gluD* does not, for reasons measured below. The synthesis list
goes to **24 oligos: 11 crRNA and 13 primers**.

**Why a backup and not only a rescue.** Until now a second crRNA was sought only
for genes with orphan isolates, and a gene with complete coverage was skipped on
the grounds that it needed nothing. That reads the problem too narrowly. A second
crRNA is also the channel's **backup**: if the first fails at the bench — a
variant the design never saw, a bad oligo batch, a site that folds up in the
reaction — a gene with a single crRNA goes silent and the channel says nothing at
all. With two, the channel still reports. The cost is one oligo per gene, and
none of them needs new primers, because the site is sought inside the amplicon
already being amplified.

**The filter that matters: no overlap.** A backup window must not share bases with
the first site. If it overlaps, it also shares the variant that would break the
first one, and it stops being a backup. The module rejects any window closer than
one spacer length to the panel's site.

**What was found.**

| Gene | Site | Coverage on its own | Margin | Hairpin | PFS |
|---|---|---|---|---|---|
| *cdtA* | +2 | **111/111** | 7 | intact | A |
| *cdtB* | +60 | 112/112 | 8 | intact | C |
| *tcdA* | +63 | 242/242 | 9 | intact | T |
| *tcdB* | +91 | 273/274 → **274/274 joint** | 4 | intact | A |
| *tcdC* | +57 | 269/269 | 8 | intact | A |

All five keep the repeat's hairpin intact and clear the margin the panel
requires. Worth noting in *cdtA*: its backup covers 111/111 where the primary
covers 110/111, so the pair closes that channel's single gap as well.

**What the five backups add at RefSeq scale**, measured over the same 3,132
genomes as the rest of the panel:

| Gene | First crRNA | With the second | Genomes rescued |
|---|---|---|---|
| *tcdB* | 98.64 % | **99.38 %** | **20** |
| *tcdC* | 99.82 % | **99.89 %** | 2 |
| *tcdA* | 99.93 % | **99.96 %** | 1 |
| *cdtA* | 100.00 % | 100.00 % | 0 |
| *cdtB* | 99.58 % | 99.58 % | 0 |

Twenty-three genomes in total; the panel's failures drop from 48 to 25. Only
*tcdB*'s second crRNA buys coverage worth the name. The other four buy
redundancy, which is what they were added for: in *cdtA* and *cdtB* the first
crRNA already reaches every genome carrying the gene, so a second one cannot
raise the figure and is there purely as the channel's backup. Stating that
plainly matters more than the totals: four of these five oligos are insurance,
not sensitivity.

**Why *gluD* gets none, and what the alternative would be.** Its amplicon offers
ten non-overlapping windows and not one of them passes all three conditions: the
two with an intact hairpin have margin 1 and PFS G; those reaching margin 3
deform the hairpin to 27/36 or 16/36. This is the same tension D47 measured in
the gene — it is conserved outside the species as well as within it. A second
crRNA for *gluD* would have to go in one of the five alternative amplicons from
module 06, with **its own pair of primers**: three more oligos, and a second
region competing in the same reaction. That is a different decision and the
module only reports it.

**Code review, done with a linter and then by running everything.** Three real
errors, as opposed to style:

- **A late-binding closure in the selection criterion** (module 09). The ordering
  function captured the loop variable that says whether there is data at scale.
  It worked because the sort happens in the same iteration, but it was one edit
  away from silently ranking by the wrong criterion.
- **A mismatch counter with no length check** (module 10). It was a local
  duplicate of `common.mismatches` without its guard: given sequences of
  different lengths it returned a partial count in silence. Those two numbers are
  what sustain the RT027 allele discrimination, so a short count would have
  declared discriminating a crRNA that is not. It now delegates to the function
  that validates.
- **An invalid annotation** in `common.die`, which named a type that was never
  imported. Harmless at runtime only because the module postpones annotation
  evaluation.

Dead code was removed as well, including **a loop that opened a file and did
nothing** (`for r in ...: pass`) in module 12, and `strict=True` was added to the
`zip` calls that compare sequences of equal length, so that a future change of
range fails loudly instead of returning a short count.

**One thing worth recording about the review itself.** Removing what the linter
reported as an unused variable broke module 12: the name was the initialisation
of a dictionary used further down, and only the line of the dead loop should have
gone. Running the module caught it immediately. The linter finds candidates; only
execution confirms them.

---

## D50 — A second channel for gluD, with primers of its own

**Decision.** *gluD* gets a second crRNA after all, but not as a cocktail: as a
**second channel**, in a different amplicon with its own primer pair. Three more
oligos instead of one. The synthesis list goes to **27 oligos: 12 crRNA and 15
primers**.

**Why it could not be a cocktail.** D49 measured it: of the ten non-overlapping
windows in *gluD*'s amplicon, none clears margin, hairpin and flanking site at
once. The ones with an intact hairpin sit at margin 1 with PFS G; those reaching
margin 3 deform the hairpin to 27/36 or 16/36. That is the tension D47 found in
this gene — it is conserved outside the species as well as within it — and no
choice of window inside that amplicon escapes it.

**Which candidate, and why not the obvious one.** Module 06 offers five
alternatives for *gluD*. Put through the panel's own filters:

| Candidate | Design coverage | Margin | Spurious amplicons | Hairpin | At scale |
|---|---|---|---|---|---|
| r1 | 329/329 | 4 | 0 | **0.444** | 99.97 % |
| **r3** | **329/329** | **3** | **0** | **1.000** | **99.90 %** |
| r4 | 289/329 | 6 | 1 | 1.000 | 89.78 % |
| r5 | 327/329 | 2 | 2 | 0.000 | 100.00 % |
| r6 | 328/329 | 3 | 9 | 1.000 | 100.00 % |

r1 is the one that looks best on paper — full coverage, margin 4, nothing
spurious, the highest coverage at scale of the viable ones — and it is
**discarded for its hairpin at 44 %, with six spacer bases paired against the
repeat**. That is exactly the failure D47 corrected in *cdtA*: a deformed hairpin
is a guide that may never load, and no other figure compensates for it. r5 and r6
fail too, one on margin and the other with nine spurious amplicons in the family.
What is left is **r3**, at the cost of a margin of 3, the panel's minimum.

**That it is really a second channel, not a disguised cocktail.** Three
measurements, because a backup that shares anything with the first one is not a
backup:

| | |
|---|---|
| Amplicons | 1-93 against the panel's 293-384: **200 nt apart, no overlap** |
| Mismatches between the two spacers | **21 of 28** |
| Spurious amplicons, 15 primers against 65 species | **0** |
| Cross-amplification between channels | **0** |
| Mismatches against any foreign gene | ≥ 7 |
| Synthetic templates | 11, no failures, all primer sets mutually orthogonal |

**What it buys at scale: nothing, and that is the finding.** Measured over the
same 3,132 genomes, the second channel covers **99.90 %** (3,129 of 3,132) against
the first channel's 99.97 % (3,131). More to the point, the genomes they miss
overlap:

| | |
|---|---|
| Genomes the first channel misses | 1 (`GCF_004314885.1`) |
| Genomes the second channel misses | 3, **including that same one** |
| Covered by the pair | 3,131 of 3,132 = **99.97 %** |

The single genome the panel's crRNA does not reach is not reached by the second
channel either, and the second adds two misses of its own. **The pair covers
exactly what the first channel covered alone.** So this channel contributes no
coverage whatsoever — unlike *tcdB*'s cocktail, which recovers twenty genomes for
one oligo.

**What it costs, stated plainly.** Three oligos rather than one, and a second
region competing for enzyme and nucleotides in the same reaction. Competition
between amplicons in a multiplex RPA is not something this pipeline can predict,
and the pilot is what will say whether running the two *gluD* channels together
costs sensitivity in either.

**So the honest balance is this.** The second *gluD* channel is pure redundancy:
its only value is that the species control keeps reporting if the first crRNA
fails at the bench — a bad oligo batch, a site that folds up in the reaction, a
variant none of the 3,132 genomes shows. That is a real risk for the one channel
that tells the operator whether the sample contains *C. difficile* at all, and
whether the whole result can be read. But it is insurance bought with three
oligos and an unmeasured competition effect, and it is the worst cost-to-coverage
ratio in the panel. Keeping it or dropping it is a laboratory decision; the
config names it, and removing one line removes the three oligos.

**Three measurement gaps this opened, and the same lesson as D48.** The second
channel introduces a new row type in the synthesis list, and three modules did
not know it existed, so once again **the panel being measured was not the panel
being synthesised**:

- Module 17 did not measure it, since it only recognised `crRNA` and
  `crrna_coctel` rows.
- Module 14 did not count it either.
- Module 12 built no template for it — and a channel in the panel with no
  positive control is a channel the pilot cannot validate.

All three now read it. The lesson is the one already written in D48, and it
repeated because adding a channel type is exactly the kind of change that leaves
the measuring modules behind.

---

## D51 — The best candidates per gene, and the second gluD channel withdrawn

**Decision.** The report now lists, for each gene, the **three best candidates in
order of preference**, each with the figures the bench needs to choose between
them and an explicit warning of what is wrong with it. The second *gluD* channel
added in D50 is withdrawn: the alternatives table does the same job for a
fraction of the cost. The panel returns to 24 oligos.

**Why a list of alternatives is the right answer, and a second channel was not.**
The request was to have several good candidates per gene. There are two ways to
read that, and they are not equally sound:

- **Several crRNA in the same reaction.** That is what a cocktail or a second
  channel does. It buys coverage only where the first crRNA actually misses
  isolates, and every extra amplicon competes for enzyme and nucleotides in a
  multiplex whose interference this pipeline cannot predict.
- **Several candidates ranked, to order and test.** The bench picks the first,
  and if it underperforms — weak signal, a bad oligo batch, poor amplification —
  it orders the next one down and swaps it. No competition, no new amplicon in
  the reaction, and the panel keeps its size.

The second reading is what a laboratory needs in order to work, and it is what
`alternativas.tsv` and the report's new table provide. The cocktails stay,
because those do buy coverage where it was missing (D49), but *gluD*'s second
channel bought none: measured over 3,132 genomes, the one genome its first
channel misses is missed by the second as well (D50). Three oligos and an
unmeasured competition effect for zero coverage is not a trade worth making when
the same design can simply be listed as the gene's third option.

**The table lists what matters and warns about what is wrong.** Ordered by the
same criterion that chooses the panel — and using the same function, so that the
two cannot drift apart — with coverage in the design set, coverage at RefSeq
scale, specificity margin, spurious amplicons, hairpin and activity. The warning
column is the part that earns its place: *tcdA*'s second-best candidate matches
the first on coverage at scale (99.93 %) and carries **a hairpin at 0 %**, and
*cdtA*'s and *gluD*'s second options sit at 44 %. An alternative gets ordered by
reading its own row, not the rest of the report, so each row says plainly what it
costs: deformed hairpin, margin at the minimum, low-GC primers, long
homopolymer.

**What this does not change.** The panel itself, the cocktails, and every
coverage figure. The alternatives are documentation of what else exists and in
what order to try it, not a change to what gets synthesised. Only the first of
each gene goes on the order sheet — except *tcdB*, where the fixed design (D48)
is the second in the list and the table says so rather than hiding it.

---

## D52 — Every eligible candidate, why there are no more, and reports in the repository

**Decision.** Three changes, all aimed at the same thing: that the work can be
reviewed from the repository without running it.

1. The report lists **every candidate that passes the hard filters**, not a fixed
   number, with a column stating what each one has against it.
2. A table says, per gene, where that number comes from: how many ADAPT found,
   how many are eligible, and how many fell to each filter.
3. Two generated documents are versioned in `docs/`: the full design report and a
   validation report that gathers the figures from the seven modules that measure
   them. Neither carries sequences.

**Why the cap of three was wrong.** It had been set at three alternatives per
gene, which looked tidy and hid the most informative fact: *tcdC* has only three
eligible candidates in total, while *cdtB* has ten. A fixed list cannot
distinguish "these are the best three of ten" from "these are all there are", and
those two situations call for different decisions at the bench. How many eligible
candidates a gene has is a property of the gene, so the list now runs to whatever
it runs to.

**Where the numbers come from.**

| Gene | ADAPT candidates | Eligible | Risk | Low margin |
|---|---|---|---|---|
| *cdtB* | 10 | **10** | 0 | 0 |
| *tcdA* | 10 | **8** | 0 | 2 |
| *cdtA* | 5 | **5** | 0 | 0 |
| *gluD* | 6 | **4** | 1 | 1 |
| *tcdB* | 10 | **4** | 4 | 2 |
| *tcdC* | 3 | **3** | 0 | 0 |
| *tpiA* | 2 | **0** | 1 | 1 |

Two of these rows explain decisions taken earlier. *tcdB* loses four candidates
to specificity risk, which is D18's finding restated: it is homologous to *tcsL*,
and the regions conserved within *C. difficile* tend to be the ones conserved
between the two genes. And *tpiA* has **no eligible candidate at all** against 65
exclusion species — one risky, one below margin — which is the clearest statement
of why the species control had to change gene (D47). Neither group is recoverable
by loosening parameters: they are designs that do not distinguish *C. difficile*
from its neighbours.

**The caveat column earns its place.** An alternative gets ordered by reading its
own row, not the rest of the report. *tcdA*'s second-ranked candidate ties the
first on coverage at scale, 99.93 %, and carries **a hairpin at 0 %**; *cdtA*'s
and *gluD*'s second options sit at 44 %. Each row now says so, along with margin
at the minimum, low-GC primers and long homopolymers.

**Why the reports go in the repository, and what they leave out.** `data/` is
excluded from version control because it holds the panel's sequences, which this
project does not publish (D01). The side effect was that the repository carried
the code and the decisions but none of the figures they rest on. The two
documents in `docs/` fix that: the design report is the full report with the
sequence block replaced by a note saying where the sequences are, and the
validation report is assembled from the measuring modules' own output. Both are
regenerated by the pipeline, so they cannot drift from the data — and module 22
states in each section which module it read, saying so plainly when a file is
absent rather than omitting the section.

**One thing the publishable report had to be taught.** Module 17 accumulates
measurements across runs on purpose (D48), so its file keeps channels that have
since been withdrawn — *gluD*'s second channel among them. The first version of
the public report listed it as part of the panel. It now filters against the
current synthesis list: a report that advertises a withdrawn channel is worse
than no report.

**Two stale claims fixed on the way.** The design report's closing section still
said the RT027 discriminating crRNA "is not yet designed" and that the internal
control was "pending a decision between 16S and rpoB". Both were settled long ago
— module 10 builds and verifies the discriminant (D05, D40), and the control is
*gluD* (D47). The section now also names the pilot's obligatory negative controls
and states that the positivity threshold comes from the bench, not the computer.

---

## D53 — The sequences gathered in one folder, and a repository review

**Decision.** A new module collects the design's sequences and their annexes into
`entrega/`, organised by subject rather than by the module that produced them.
The folder is excluded from version control; the code that builds it is not.

**The problem it solves.** The pipeline leaves what it produces in `data/NN_*/`,
which is right for debugging and wrong for working. The oligos to order are in
`09_report/`, the templates to transcribe in `12_controls/`, the sequences the
design was made from in `03_cds/`, and their quality in `01_download/`. Whoever
is going to order the synthesis, or repeat the design, has to know the pipeline's
internal layout to find any of it. That is a reasonable thing to ask of whoever
wrote the pipeline and not of whoever uses its output.

**What goes in, and the one folder that matters most.** Six folders: the panel to
order, every eligible candidate with its sequences, the synthetic templates, the
design's source sequences, provenance, and the raw validation data. The one to
start from for any re-analysis is `4_diseno/`: the validated CDS of each gene,
one entry per isolate carrying it, with their alignments. The complete genomes
are deliberately left out — 151 MB that module 01 re-downloads — because every
step after extraction works on the CDS, not on the genomes.

**Why it is not in the repository, and why that is not a loss.** It carries the
panel's oligos, and this repository is public (D01). What is versioned is the
module that builds it, so anyone with the pipeline can reconstruct the folder
exactly; what is not versioned is the one thing the project does not publish. The
inventory names every file, what it is for and which module produced it, and says
so explicitly when a file is absent instead of leaving a silent gap.

**What the review of the repository turned up.** Checked the linter over every
module, ran the tests, compiled all 23, verified that every module `run_all.sh`
names exists, that every file the README cites is real, that every decision cited
anywhere exists, and that the README's figures match the data they describe.

- **Two dangling references in the code.** `10_discriminant.py` cited D20 and
  D21, which do not exist — the numbers left unused when the document was
  reorganised. The content is in D05 and D40 for the Cas13a discrimination rule,
  and in D12 for how each oligo is synthesised. Redirected. The document's note
  explaining that D20 and D21 do not exist was right; two citations in the code
  had simply been missed when the rest were fixed.
- **One unused import** in the new module, and one `zip` over guides and their
  positions in `06_design.py` without `strict=`: those two lists must be
  pairwise, and if they ever stop being so the mismatch should fail loudly rather
  than silently truncate.
- **Everything else held.** All 31 tests pass, the figures in the README match
  `cobertura.tsv`, `holdout.tsv` and `alternativas.tsv`, and no file or decision
  cited in the documentation is missing.

Two of the review's own alarms were false and are worth recording so they are not
chased again: a grep for decision references reads `D63` out of the strain name
`CD630Derm`, and the check for files cited in the README flags every output
listed by its bare name in the per-module table, where the folder lives in the
adjacent column.

---

## D54 — Strain metadata, repository layout, and figures

**Three changes**, each closing a gap that only shows when someone tries to use
the repository rather than run it.

**1. The strains were recorded as accessions, not as strains.** The pipeline kept
each assembly's accession, its paths and its quality metrics, which is what it
needs to work. But describing the set in a paper asks for something else: which
strain, from which country and year, from which host, sequenced how and deposited
by whom. All of it was in NCBI and none of it in the repository, so the strain
table had to be rebuilt by hand. Module 24 now fetches it in one call per hundred
accessions and cross-references it with the clade from module 02 and the quality
from module 01.

What it turned up about the set: 286 of 329 carry a strain name, 325 a country,
320 a collection date spanning **1935 to 2026**, and 291 a host — 247 of them
human, 24 dogs, and a handful of horses and pigs. The origins are South Korea
(80), the USA (65), Germany (55), Indonesia (17), the UK and China (14 each),
**Chile (12)** and Ghana (12).

Two things that looked like inconsistencies and were not. The first summary
reported seven Chilean assemblies where the project has twelve: NCBI writes the
origin sometimes as `Chile` and sometimes as `Chile:Santiago`, so counting the
whole string split one country into two rows. Fixed by counting on the part
before the colon. The second: the set contains twelve contig-level assemblies
although the pipeline says it excludes contigs — and those twelve **are** the
twelve Chilean isolates, admitted deliberately because they are the population
the assay is meant to run on. Excluding them would mean designing for
*C. difficile* everywhere except where the assay will be used. The exception was
real and documented nowhere; it is in the README now.

**2. The layout mixed what is written with what is generated.** `docs/` held the
decision log beside two reports the pipeline rewrites on every run, which invites
editing a generated file by hand. Reports now live in `docs/reports/` and figures
in `docs/figures/`, and the folder of gathered sequences was renamed from
`entrega/` to `sequences/`, since the rest of the documentation is in English.

**3. There were no figures.** The pipeline's numbers lived in tables, and a table
of 46 rows does not show what a figure shows at once. Module 25 draws seven, from
the same files the reports cite so that figure and text cannot disagree, in PDF
for a journal and PNG at 300 dpi for a draft. The colours stay legible in
greyscale, because many journals still print in black and white.

The one worth looking at first is `fig4_coverage_vs_specificity`: every candidate
placed by coverage and by margin, which makes D19's argument visible in one
glance — there are designs with perfect coverage and margin zero, so no weighted
sum can trade one against the other. And `fig7_candidates_per_gene` shows at a
glance why some genes have ten alternatives and others three.

**A bug the figures caught in their own code.** The gene bars in the target map
came out 60 nt long for genes of 8 kb: the length was measured by reading the
first line of the FASTA, and FASTA files wrap at 60-80 columns. It is the kind of
error that only a drawing reveals — the number was never printed anywhere, so
nothing else would have contradicted it. Fixed by reading the whole first record.

Also fixed: the figures were drawn in Spanish while the rest of the documentation
is in English, which would have made them unusable in a submission.

---

## D55 — Figures redrawn, and two modules that destroyed what they publish

**Decision.** The figure module was rewritten with explicit drawing rules, two
new figures were added — the toxin loci and the conservation profile — and two
modules were stopped from overwriting versioned documents when there is nothing
to put in them.

**Why the first figures did not serve.** They were legible but not usable. Value
labels ran off the plotting area in the coverage chart; points landed on top of
one another in the two scatter plots, so a dozen candidates looked like three;
every bar repeated "%" and a fraction that the axis already implied; and all of
it was drawn in Spanish while the rest of the documentation is in English, which
would have made them unusable in a submission.

The rules are now written at the top of the module: no text the axis already
says, value labels inside the bar where they fit, colour only where it
distinguishes something, and overlapping points separated by a computed offset
rather than by hoping transparency hides the problem.

**Two figures that carry an argument the tables cannot.**

- **The toxin loci**, PaLoc and CdtLoc drawn to scale with every gene oriented
  by strand, the panel's genes in colour and the rest in grey, and each
  channel's target marked on its gene. It shows in one glance what the panel
  covers and what it leaves out of each locus — *tcdR*, *tcdE* and *cdtR* are
  there, and are not targets.
- **The conservation profile**, one panel per gene with the amplicon shaded and
  the crRNA site marked. This one answers a question the tables leave implicit:
  the targets sit on conserved plateaus rather than anywhere. It also makes
  visible why *tcdB* is the hard gene — its profile is visibly the most ragged,
  while *gluD* is almost flat at 1 — which is the same fact that D52's table
  states as "four eligible candidates against ten".

**A defect in the first version of that figure, worth recording.** Each panel had
its own x scale but only the bottom axis was labelled, so *tcdB* at 7.1 kb and
*tcdC* at 0.7 kb appeared to share a range. A figure that invites a false
comparison is worse than no figure; every panel now carries its own axis and its
length in kilobases.

**And a real reproducibility bug the figures uncovered.** Both the public report
and the figures are versioned, and both modules began by clearing what they were
about to rewrite. Run in a fresh clone — before any genome has been
downloaded — they emptied the figures folder and replaced the validation report
with one saying "Not measured" in every section. Anyone cloning the repository
and running `./run_all.sh` to see what it does would have destroyed the published
documents in their copy, and one distracted commit would have destroyed them in
the repository.

Both now refuse: they check that the data exist before touching anything, and
say which modules to run first. Verified by cloning the repository, running them
with no data and confirming that `git status` reports nothing changed. The
general rule this leaves: a module that writes into version control must treat
"I have nothing to write" as a reason to stop, not as a document to write.

---

## D56 — Everything in English, and three figures that show the alignment itself

**Decision.** The design report, the figure inventory and the gene descriptions
in the config are now in English, which leaves no Spanish in anything the
repository publishes. Three figures were added: polymorphism density, the
alignment across each chosen site, and the nearest exclusion species per channel.

**What was still in Spanish, and why it mattered.** The validation report had
been written in English from the start, but the **design report** — the main
document, the one with the panel, the candidates and the reasons — was generated
entirely in Spanish, because the strings live in module 09 and the earlier
translation pass covered documents, not code. The figure inventory and the gene
descriptions in `config.yaml` were in the same position: Spanish text reaching an
English document through a generator.

**Two stale claims found while translating**, both in text that had been
published for some time:

- The coverage note said the margin was measured against **29 species**. It has
  been 65 since D45. The figure is now read from the config rather than written
  into the sentence, so it cannot go stale again.
- The 16S control was still described as *"reaction control and species
  confirmation"*. D33 withdrew the second role after the type-strain comparison
  showed the crRNA does not distinguish *Romboutsia hominis*. It now says
  reaction control, and names the decision that withdrew the rest.

**The three new figures.** The first two answer questions the tables leave
implicit, and they answer them in opposite directions:

- **Polymorphism density** counts variable sites per 100 nt along each gene.
  Side by side, *tcdB* is **16 % polymorphic** with peaks of 37 variable sites
  per 100 nt, against 3-5 % for every other gene. That single picture is the
  reason behind D52's table: a gene that varies everywhere offers fewer windows
  that are both conserved and specific.
- **The alignment at the site** is the raw data, one row per isolate, across the
  chosen 28 nt and 35 nt of flank. The boxed sites are clean and the flanks are
  not, which is the whole point of choosing that window. In *tcdC* the design
  misses a polymorphic column by one nucleotide.
- **The nearest exclusion species** replaces each margin with the name of the
  organism behind it: *P. sordellii* at 3 mismatches for *tcdB*, and no close
  relative at all for four of the six channels.

**A bug the alignment figure found in its own drawing code.** The first version
painted a variable column *inside* the *tcdC* site, which would have meant the
269/269 coverage was wrong. Checked against the conservation table: all 28
columns of that site are invariant. The error was in the figure — it cut the
alignment using a **reference coordinate**, and the alignment carries gaps, so
the box sat a few columns off. Both coordinates are in the conservation file, so
one is now translated into the other.

It is worth stating what that near-miss means in general: a figure drawn from
the same data as a table can still contradict it, and when it does, the figure is
the one to check first. Here the table was right. The value of drawing it was
finding that out.

---

## D57 — Eleven figures cut to eight, and nucleotide colour where it can be read

**Decision.** Three figures were removed and two merged, leaving eight. The
panoramic alignment was replaced by a haplotype view with nucleotide colouring
at the positions that vary.

**What was cut, and on what grounds.** Rougier et al.'s second rule is to
identify the figure's message (*PLoS Comput Biol* 2014,
doi:10.1371/journal.pcbi.1003833, PMID 25210732); two figures with the same
message mean one is surplus.

- **Conservation profile and polymorphism density** answered the same question —
  where does the gene vary — from two directions, one as a smoothed majority
  fraction and the other as a count of variable sites. The count is the more
  direct of the two, so it stays and inherits the shaded amplicon from the one
  that goes.
- **Coverage at scale** spent a full panel on six bars between 98.6 % and 100 %,
  which on any sensible axis are indistinguishable. Six numbers that the
  validation table already gives, drawn at a scale that hides their differences.
- **Nearest exclusion species** named the closest organism per channel, and for
  four of the six there is no close relative to name. A figure where two thirds
  of the rows say "none" is a sentence, and it is now a sentence.

**On colouring alignments by nucleotide.** The idea is right, but only at a
scale where the colours can be read, and that is not the panoramic view: 329
rows by 98 columns puts each cell below a pixel, and four hues at that density
are noise, not information. The binary view — same as the reference or not — was
the legible choice there.

What makes the coloured version work is a fact measured for this decision: the
chosen sites have **one to three haplotypes**, not 329 distinct rows. *cdtB*,
*gluD*, *tcdA* and *tcdC* have a **single haplotype across the whole design
set**; *cdtA* has two and *tcdB* three. Collapsed to haplotypes, the whole panel
fits in nine rows, each with its isolate count, and nucleotide colour is
perfectly legible.

**The constraint that improved it.** Colouring all 28 positions by nucleotide
would publish the target sequence, which is what the crRNA recognises and what
this repository does not publish (D01). So only the positions where haplotypes
differ are coloured — one or two per gene. That is also the only thing the
figure needs to show: the rest of the site is identical in every isolate, which
the uniform grey says better than 28 coloured cells would.

The result reads as the argument it is: four of six sites are invariant across
every isolate in the set, and the two that are not vary at a single position
each, in 1 of 111 and 3 of 274 isolates.

---

## D58 — Protein domains, and the long-form report

**Decision.** Two additions: the functional domains of each panel protein, taken
from UniProt and drawn as a figure, and a third report that tells the whole
argument in order.

**Why domains.** The pipeline knew where each target falls in its gene but not
what part of the protein that is, and for interpreting a design that matters. A
target on TcdB's glucosyltransferase domain does not mean the same as one on the
C-terminal repeats, which are the most variable part of the gene and the region
the published subtyping schemes are built on.

Module 26 asks UniProt for the annotated regions and converts them from amino
acid to CDS nucleotide. It invents no boundaries: *gluD*, *tcdC* and *cdtA* have
no annotated regions and are drawn flat, which is the honest result. The
four-domain architecture of the large clostridial toxins is described in
Albesa-Jové et al. 2010, *J Mol Biol* 396:1260-70
(doi:10.1016/j.jmb.2010.01.012, PMID 20070948), which is what UniProt's
annotation reflects.

**What it showed, and it is worth knowing.** *tcdB*'s panel target sits at amino
acid 2332 — **inside the CROPS receptor-binding repeats**. That is the
structural reason behind a number already in the reports: *tcdB* has the lowest
coverage of the panel, the most ragged variation profile and the fewest eligible
candidates, and its target is in the part of the protein that varies most.

Of its four eligible candidates, **two sit in the translocation region and two
in CROPS**. The one the automatic criterion picked before D48 fixed the channel
to r7 — r10 — is one of the translocation pair. So there is now a structural
argument pointing at r10 and an empirical one pointing at r7 plus its cocktail,
which covers 99.38 % at scale against r10's 98.68 %.

**The measurement wins, and it is worth saying why.** A target in a conserved
domain is an argument about where variation is *expected*; coverage over 3,132
genomes is a measurement of where it *is*. Where the two disagree, the
measurement decides. The domain fact is recorded because it explains the
measurement rather than contradicting it — and because if the pilot shows *tcdB*
behaving worse than its coverage predicts, this is the first place to look.

**The long-form report.** The design report says what the panel is and the
validation report says how well it holds up, but neither tells the story end to
end: someone picking this up cold had to read both plus the decision log and
assemble the argument themselves. Module 27 writes that argument once, in order
— what the assay has to do, what was designed, how it was checked, what is known
to be weak, what the bench must settle — citing the figure that shows each point
and the decision that settled it. Like the others it computes nothing, reads the
same files, and refuses to write when there is no panel to describe (D55).

---

## D59 — tcdB stays in CROPS: the domain argument does not survive measurement

**Decision.** *tcdB*'s target stays where it is, at r7 inside the CROPS repeats.
The structural argument for moving it to the translocation region was reasonable
and the data do not support it.

**The argument that prompted this.** D58 found that *tcdB*'s target sits in the
C-terminal repeats, the region published subtyping schemes are built on, and
that two of its four eligible candidates sit in the translocation region
instead. The inference was natural: a target in a region known for variation
will age worse as new strains appear, so prefer the conserved region.

**What the measurement says.** Variable sites per kilobase, over the 274 *tcdB*
sequences in the design set:

| Region of *tcdB* | SNP/kb |
|---|---|
| Glucosyltransferase | **215** |
| Four-helical bundle | 152 |
| **CROPS repeats** | **149** |
| Autoprocessing | 128 |
| Translocation | **122** |

CROPS is **not** the most variable region of the gene at nucleotide level — the
glucosyltransferase domain is, by a wide margin. The reputation of the repeats
comes from protein-level subtyping and from length polymorphism in TcdA, not
from nucleotide divergence in *tcdB*.

And locally, around each candidate:

| Window | r7 (CROPS) | r10 (translocation) | r3 (translocation) |
|---|---|---|---|
| ±200 nt | **147** | 170 | 110 |
| ±500 nt | **138** | 160 | 128 |
| ±1000 nt | **149** | 151 | 131 |

r10 sits in a hot spot inside a cold region. Its neighbourhood is *more*
variable than r7's at every window below a kilobase, which is the scale that
matters for a 28 nt site inside a 123 nt amplicon.

**So the recommendation stands on what was already measured**: r7 with its
cocktail covers 99.38 % at RefSeq scale against r10's 98.68 %, and r10 admits no
viable second crRNA (D48). The domain observation explains why *tcdB* is the
hard gene — it varies everywhere, 16 % of its positions against 3-5 % in the
rest — but it does not single out CROPS as the thing to avoid.

**Worth keeping as a method note.** The domain hypothesis was plausible, cheap
to state and wrong, and it would have cost coverage had it been applied without
checking. Region-level reputation is not a substitute for measuring the
nucleotides at the position in question.

---

## D60 — Scientific coherence as a standing test, and a cleanup

**Decision.** The coherence review that was run by hand is now eight unit tests,
two dead functions were removed, and the README states where the project's
commitments stand.

**Why the review had to become a test.** Each module checks what it has just
computed, which catches errors at the moment they are made. Nothing checked that
the panel **already written** still agrees with the decisions that justify it —
and that is exactly what a change of criterion, a gene replacement or a config
edit can break without any module looking again. This project changed the
species gene, fixed a *tcdB* design by hand, added second crRNA and rewrote the
selection order; any of those could have left the synthesis sheet inconsistent.

Run by hand, all of it passed: every crRNA carries the config's direct repeat and
measures repeat plus 28 nt; every spacer is the reverse complement of a target
present in its CDS (D01); the T7 promoter is on every forward primer and on no
reverse (D12); every site sits inside its amplicon without touching the primers
(D02, D11); no channel is below the specificity minimum (D19); and there are no
spurious amplicons (D41). It is now `tests/test_coherencia_panel.py`, and it
skips itself when there is no panel, so a fresh clone does not fail on it.

**The cleanup.** Two functions defined and never called: `longest` in module 02,
left behind when the module changed criterion, and a local `to_rna` in module 10
that duplicated one in module 07. Both removed, with the import each left
orphaned. The linter reports nothing across 27 modules and 39 tests.

**Where the project stands, stated plainly.** The funded project commits to four
crRNA — *tcdA*, *tcdB*, *cdtAB*, *tcdC* — plus an internal species control. All
of them are designed, with six channels rather than four, each carrying a second
crRNA where one qualified, and validated on 3,132 genomes the design never saw.
One commitment is met on a different gene than proposed: the control was to be
16S, and the type-strain comparison showed its crRNA does not distinguish
*Romboutsia hominis*, a human gut commensal, so species confirmation moved to
*gluD* (D33, D47).

What cannot be delivered from here is worth repeating in the same breath:
sensitivity, specificity and limit of detection are experimental quantities, the
positivity threshold comes from the bench (D25), crRNA interference is unmeasured
in the literature (D44), and no computation can say whether the enzyme in the
tube behaves as a model trained on Lassa virus predicts.

---

## D61 — The panel is published

**Decision.** The oligos are now in the repository, in `docs/panel/`: a TSV to
order from, the eligible alternatives for every gene, and a readable document
saying what each oligo is and how well it performs. This reverses the part of
D01 that kept every sequence out of version control.

**Who decided, and on what basis.** The team, after being told plainly what it
costs: this repository is public, git keeps history permanently, and a sequence
committed once cannot be unpublished by deleting it later. That matters for
novelty if a patent is intended, for priority if a paper is intended, and for
who may use the design before its authors do. The decision was taken anyway, and
it is a legitimate one — published oligo sequences are the norm in diagnostic
papers, and a design nobody can obtain is a design nobody can check or build on.

**What is published, and what is not.** The design: 24 oligos of the panel and
every alternative candidate per gene, with coverage, margin and caveats beside
each. Not published, and for a different reason: `data/`, which holds the
downloaded genomes and the intermediate files — gigabytes the pipeline rebuilds
from NCBI, with the accessions and the date in the provenance manifest. That
exclusion was never about confidentiality and does not change.

No patient data, clinical records or project documents are in this repository,
and none ever were.

**What had to change besides adding the files.** The claim that sequences are
not published was written in seven places: the README's data-handling section
and its layout description, three generated reports, the figure inventory, and
the comment in module 09 explaining why the public report strips the sequence
block. All of them now say where the panel is. The figure that colours only the
positions where haplotypes differ keeps doing so — but for legibility, not
confidentiality: the rest of the site is identical in every isolate, and uniform
grey says that better than 28 coloured cells.

**A note on what publishing does not change.** The panel is computational. It
has not been validated at the bench, its limit of detection is unknown, and the
caveats in the reports apply to anyone who picks it up — the direct repeat still
carries one G more than any natural *L. wadei* repeat (D08), crRNA interference
is unmeasured (D44), and the RT027 discriminant lowers its own signal by design
(D40). Publishing a design makes it checkable; it does not make it validated.

---

## D62 — Everything publishable is published, and an integrity pass

**Decision.** `docs/panel/` now carries the templates, the RT027 discriminant
and the strain list alongside the oligos and the alternatives. Six files, which
is everything a reader needs to order the assay or check the design.

**What was added to what D61 published.**

- **The 10 synthetic templates.** Without them the panel cannot be piloted: two
  of them — the allele negative, identical to its positive but for the single
  discriminating base, and the species negative, built from the homologous
  region of *P. sordellii* — are what decide whether the design works at all
  (D25).
- **The RT027 discriminant.** ADAPT does not produce it; it is built by hand on
  the position-117 deletion with a synthetic mismatch at spacer position 5
  (D05). Publishing the panel without it would publish five channels of six.
- **The 329 assemblies**, with accession, strain, country, collection date,
  host, BioSample and clade. The genomes themselves stay out — gigabytes NCBI
  serves — but the accessions are what make any figure here reproducible (D43).

**On completeness, since it was asked.** Every eligible candidate of every gene
is published: 10 for *cdtB*, 8 for *tcdA*, 5 for *cdtA*, 4 each for *gluD* and
*tcdB*, 3 for *tcdC*. Checked against the specificity table rather than assumed:
34 eligible designs, 34 published. *tpiA* has none, which is why it is not a
channel (D47, D52).

**The integrity pass.** Linter and tests across 28 modules; every module
`run_all.sh` names exists and every module that exists is run; every file cited
in the documentation resolves; and the figures in the README match the data they
describe. Two things needed fixing:

- A loop variable left unused when the conservation profile and the
  polymorphism density were merged into one figure (D57).
- The author's GitHub account was wrong in two places in the README — it reads
  `omicsoldier`, which is also where this repository lives.

Two alarms were false and are recorded so they are not chased again: a check for
figures in the README fails on text split across two lines, and a grep for
decision references reads `D63` out of the strain name `CD630Derm`.

---

## D63 — Deep audit: three modules that crashed instead of explaining

**Decision.** Modules 17, 19 and 21 now stop with a message when the panel is
missing, as every other module already did. Two claims in the README were made
precise.

**What the audit checked.** Not a re-run of the usual tests, but the things
nobody had looked at since the panel became public:

- **The published oligos against their source.** All 24 match
  `sintesis.tsv` exactly; every declared length matches its sequence; the
  alphabet is right for each chemistry; every crRNA is repeat + 28 nt and its
  reverse complement is present in the gene's CDS; the T7 promoter is on every
  forward and no reverse; and every primer is locatable on its own gene in the
  expected orientation.
- **The templates, which had never been audited this way.** Each carries T7 and
  its declared transcript length is right; each positive contains its own crRNA
  site and both its primers; the allele negative differs from its positive by
  **exactly one base**, which is the whole point of it; and no template would
  amplify with another channel's primers.
- **The decision log.** 60 decisions, D01 to D62, no duplicates, no dangling
  citations. The gaps at D20 and D21 are the documented ones.
- **A clean clone from GitHub**, which is the only way to see what a reader
  actually receives.

**What it found.** Three modules — the scale validation, the paralogue check and
the cocktail — opened `sintesis.tsv` without checking it exists, so in a fresh
clone they died with a traceback. Every other module says what is missing and
which module to run. For someone cloning the repository and trying it out, a
traceback reads as broken code rather than absent data, and that is the first
impression the repository makes.

**Two claims made precise.** The README said "39 unit tests"; 39 is the number
with data present, and a fresh clone runs 31 because the eight coherence tests
skip themselves when there is no panel. And the author's GitHub account was
wrong, which D62 already records.

**What held.** Everything else: the linter across 28 modules, every internal
link in the README, the whole tail of the pipeline from module 09 to module 28
run end to end, and the published panel still identical to its source after all
of it.

**A note on the audit's own false alarms**, now three times recorded: a grep for
decision references reads `D63` out of `CD630Derm`; a check for figures in the
README fails on text split across two lines; and a pattern looking for a status
line misses D01, whose status sits below the note added by D61. None of the
three is a defect, and each has cost time more than once.

---

## D64 — A roadmap, and what it concedes

**Decision.** `docs/roadmap/README.md` records where this pipeline is behind the
field, with the paper behind each claim and the bench figures where they exist.
It was written after the panel was published, which is the right order: it
assesses something finished rather than promising something unbuilt.

**What it concedes.** Five things, none of which was known to be weak until the
literature was checked against the code rather than against memory:

- **The primers are ours, not PrimedRPA's.** Module 07 applies the TwistDx rules
  directly and module 18 confirms the result, but PrimedRPA is what the field
  uses and it has bench data: 18.58 copies at 95 % probability by probit, on 110
  samples. Running both and comparing costs hours.
- **The activity model is two generations behind.** ADAPT's predictor and
  Leski's model are both sequence-based; Fu et al. 2025 beat sequence-only
  models using mismatch type and the PFS region as features — which is exactly
  what the RT027 discriminant turns on.
- **Conservation rests on annotation.** Panaroo exists because annotation errors
  accumulate over a population, and 12 of the 329 assemblies are contig-level by
  choice (D54), which is where fragmentation errors live.
- **The exclusion set is cultured organisms.** UHGG is 4,644 gut species, over
  70 % of them uncultured. A stool assay screened only against type strains has
  an unquantified false-positive risk, not a low one. This was attempted and
  blocked by memory and network (D56).
- **Six channels are six tubes.** Cas13a's collateral activity means they cannot
  share a reaction, and nothing here pretended otherwise.

**The alternative strategy, and why not now.** OC-MAB puts Cas13a on one target
and Cas12a on another *in the same tube*, reading RNA and DNA probes
separately — 100 % sensitivity and specificity on 72 clinical stool samples.
Six channels would become three tubes, which is the largest practical gain
available. But Cas12a needs a PAM where Cas13a needs only a disfavoured PFS, so
any channel that moves needs its site redesigned under a stricter constraint,
and ADAPT does not design Cas12a guides. The pilot comes first: redesigning for
a multiplexing problem the bench has not yet confirmed would spend months on a
hypothesis.

**What the roadmap does not concede**, and this is the part worth keeping in
view: the design is not unfinished. Every improvement listed makes it better
founded. None of them measures a limit of detection, and that is what is
actually missing.

**A caveat recorded about the evidence itself.** Both orthogonal-CRISPR papers
come from one group at one hospital, with 72 and 10 clinical samples. Their
100 % figures are promising, not settled, and the roadmap says so rather than
quoting them flat.

---

## D65 — PrimedRPA cross-check: the primers pass, and the dimerisation shows

**Decision.** Module 29 cross-checks the panel's primers against PrimedRPA. The
panel does not change. The report is in
[`docs/reports/primedrpa_crosscheck.md`](reports/primedrpa_crosscheck.md).

**What it confirmed.** All 13 primers pass PrimedRPA's own filters — not one
would be rejected by the tool the field uses — and 11 of 13 sit in regions
PrimedRPA also selects, one of them an identical sequence. The two it does not
propose pass every filter; they differ because ADAPT anchors primers around a
chosen crRNA site and PrimedRPA has no such constraint. The two tools are not
solving the same problem, and the overlap is as close as that allows.

**What it found.** Every channel self-dimerises more than any set PrimedRPA
accepted in that same gene: 42 to 50 % against 39.5 %, worst in *tcdB*. Three
things keep this in proportion. The measure is a ceiling — calibrated against
PrimedRPA's own published scores, it agrees exactly on a third and overestimates
by up to 6.2 points on the rest, so corrected the panel runs about 39 to 47 %
and *tcdC* is borderline rather than over. A 28.9 % GC genome makes poly-A and
poly-T self-pairing hard to avoid (D36). And high dimerisation costs efficiency,
not specificity: the zero spurious amplicons across 65 species (module 18) are
unaffected.

It is still actionable. PrimedRPA found sets at or below 39.5 % in every one of
these genes, so lower-dimerisation primers exist for the same targets. If a
channel underperforms at the pilot — weak signal, high no-template background —
dimerisation is now a named suspect with a measured figure, and a redesign has
somewhere to go. That is a better position than discovering it at the bench with
nothing to compare against.

**An error in how the comparison was set up, recorded because it changed the
answer.** The first run asked PrimedRPA for 32 nt primers only, while the panel
uses 38 nt forwards — which cannot match by construction. That read as 9 of 13
unmatched. Running both lengths gave 2 of 13. A disagreement between two tools
is worth nothing until the comparison is fair, and the first one was not.

**A note for whoever runs this again.** PrimedRPA needs pandas 1.x; on pandas 2
it fails with `'DataFrame' object has no attribute 'append'`. It was given its
own environment rather than patched, because patching a third-party tool to make
it agree with you is not a cross-check.

---

## D66 — Activity features: ADAPT is blind to homopolymers, and *cdtB* has a free swap

**Decision.** Module 30 measures the three feature families Fu et al. 2025
identify as carrying Cas13a activity prediction — sequence composition, mismatch
type and frequency, and the PFS region — across all 34 eligible candidates, and
puts them beside ADAPT's predicted activity. The panel is **not** changed; one
recommendation is left for the team.

**Their model was not run.** The code could not be brought into this session, so
no number here is its output, and the report says so rather than implying
otherwise. What is measured are the features their analysis points at, which are
measurable without the model.

**What it found.** ADAPT does not see homopolymers: median activity is 3.469 for
candidates with a run of 5 or more and 3.481 for the rest, a difference of 0.012.
That is not a defect in ADAPT, which optimises detection across a population
rather than oligo behaviour — but the panel's selection criterion takes ADAPT's
activity as an input, so it inherited the blind spot. Seven of 34 candidates
carry a run of 5 or more, two of them in the panel.

**The actionable case.** *cdtB* rank 3 matches rank 2 on every measured figure —
112/112 design coverage, 99.58 % across 3,132 genomes, 100 % hairpin, zero
spurious amplicons, the same low-GC primer caveat — and differs in exactly two
things: rank 2 has one more mismatch of margin, rank 3 has **three fewer bases
of poly-U**. The panel took rank 2 because margin outranks composition in its
criterion (D52). Since the minimum margin required is 3 (D51), rank 3's 7 is
nowhere near the line, while rank 2's six-base poly-U is the longest homopolymer
in the panel. Switching *cdtB* to rank 3 trades a margin nobody needs for the
removal of the panel's worst composition feature.

It is left as a recommendation and not applied, because it is a scientific
judgement about which risk matters more, and that belongs to the team. Both
guides are published, so either can be ordered.

*tcdC* looks similar and is not: its rank 2 carries five, but rank 3 carries six
and rank 1 covers less while being less active. There is no free swap there, and
the report says so instead of reporting two findings where there is one.

**What came out clean.** No candidate carries a disfavoured G at the first
flanking position — the pipeline already filters on this, and the check
confirms the filter rather than discovering anything. Seven candidates have
mismatches in the HEPN switch or the central seed against isolates of their own
gene; none is in the panel.

---

## D67 — The dual-branch model was run, and it reverses D66's recommendation

**Decision.** *cdtB* stays at rank 2. The recommendation in D66 to switch it to
rank 3 is withdrawn.

**What changed.** D66 reasoned that rank 3 matched rank 2 on every measured
figure while carrying three fewer bases of poly-U, and that ADAPT — whose
activity score feeds the panel's selection criterion — is blind to homopolymers.
That reasoning stands on its own terms. What it lacked was a model that weighs
composition against everything else in the sequence.

That model has now been run. Fu et al. 2025 publish architecture and data but not
weights, so it was trained here on their LwaCas13a regression set, and the 34
candidates were encoded by the authors' own scripts. It scores *cdtB* rank 2
**0.356 above** rank 3, in a set whose scores span −0.94 to +0.18. The model that
does see the poly-U still prefers rank 2: the rest of that guide's sequence
outweighs it.

So the homopolymer was real and the inference from it was premature. Treating one
feature as decisive, when the whole point of the cited work is that activity
depends on several at once, was the error — not the measurement.

**State of the model, stated because it qualifies the result.** Epoch 12 of 150,
validation Pearson 0.654, still improving when these numbers were taken;
training was left running. The gap between the two candidates is large enough to
act on and should still be re-read after convergence.

**A limit that training does not remove.** Fu's data comes from Metsky et al.
2022, the same work ADAPT's predictor comes from. The two scores agree at
Spearman 0.631 across the 34 candidates, and that agreement says the
architectures agree — not that two independent experiments do. Anywhere this
project treats ADAPT and Fu as mutual confirmation, it is confirming one data
set twice.

**What the model says about the rest of the panel.** Only *cdtA* holds its gene's
top-scoring guide; the other five have one to three candidates above them. That
is what the selection criterion implies rather than a defect — coverage across
3,132 genomes ranks first and predicted activity is not an input at all (D52).
Two channels sit low enough to watch at the pilot: *gluD* rank 2, which has no
cocktail partner (D50), and *tcdB* rank 7, fixed for its CROPS position (D48).

---

## D68 — What of the model's output is stable, and what is not

**Decision.** The *cdtB* conclusion in D67 stands. The fine ordering the same
report published does not, and the report now says so.

**How this was checked.** The candidates were scored twice, at epoch 12 and again
at epoch 19, and the two sets compared — rather than assuming that a model whose
validation correlation had plateaued was producing stable output.

- *cdtB* rank 2's advantage over rank 3 **grew**, from +0.356 to +0.393. Mean
  change across all 34 candidates: 0.046; maximum 0.119. That conclusion is not
  an artefact of where training happened to stop.
- Within-gene rank order changed in **four of six genes** between those epochs.
  The count of "candidates of its gene scoring higher", which D67's report
  published per channel, is therefore not yet reliable, and the table now carries
  that warning instead of implying precision it does not have.

**Why this mattered enough to check.** A plateau in validation Pearson (0.654 at
both epochs) looks like convergence and is not the same thing: the aggregate
metric can sit still while individual predictions move enough to reorder close
candidates. Publishing per-candidate ranks off a plateau would have handed the
bench a precision that the model does not yet support.

---

## D69 — The panel is not tuned to RT027, measured by clade

**Decision.** Module 32 breaks every crRNA's coverage down by *tcdB* clade
instead of reporting it aggregated. Nothing in the panel changes; a reassurance
that was assumed is now measured.

**Why it was worth measuring.** El-Sayed Ahmed et al. 2026 argue that the
organism clinicians face today differs from the one that drove the RT027
epidemics — ST11 and its RT078 sublineage circulating between livestock and
humans, cryptic clades at species-level divergence, a third of disease
community-associated. This panel carries an RT027-specific discriminant (D05,
D40), and an aggregate 99 % can hide a small clade entirely. Average performance
and even performance are different claims, and only the first had been checked.

**Result.** The divergent clade — 67 of 329 assemblies, the group nearest to what
the review calls cryptic — is covered as well as the two named clades. No channel
falls below 95 % in any clade. The channel that had to hold is *gluD*, and it
detects 100 % of all three: a panel that lost the divergent lineage at the
species channel would call it "not *C. difficile*", which is a worse failure than
missing a toxin gene. *tcdB* is the only channel under 100 % anywhere and it
fails the isolates already known (D59).

**A figure that looks bad and is not.** *cdtA* reads 75 % in the `ausente`
clade. That is 3 of 4 genomes — one isolate moves it 25 points — those
assemblies have no *tcdB* and so are not toxigenic by this panel's definition,
and *cdtA*'s cocktail partner covers 4 of 4. The second crRNA exists for this
case and here it works (D48).

**What it does not establish, said because the temptation is to overclaim.**
Coverage of RT078 or ST11 as such. This project types by *tcdB* clade (D07), not
by ribotype or MLST, so "divergent" is a proxy for those lineages and not a label
for them. Confirming RT078 specifically needs MLST typing of the set, which is
separate work.

---

## D70 — Repository audit: dead code, an undeclared dependency, a stale figure

**Decision.** Three findings fixed, two non-findings recorded so they are not
chased again.

**What was actually dead.** Run through vulture at every confidence level, not
only the linter's defaults:

- `SUBSETS` in module 01, a tuple naming the three download subsets that nothing
  referenced — the main function uses local variables of the same names. The
  constant is gone; the comment explaining the three subsets stays, because that
  part was useful.
- `base_en` in `test_common.py`, a nested helper left behind by an earlier
  version of the test, which now uses `base_por_derecha` instead.

**What was not dead, checked rather than assumed.** `slen` in module 19 unpacks
a real column of the BLAST output format and naming it documents that format;
`kind` in `common.py` is used in four other modules. Vulture flags both at 60 %
confidence, which is where its guesses live.

**The dependency that would have broken a fresh install.** `matplotlib` is
imported by module 25 and was declared in no environment file. Anyone cloning
this repository and building the environment from `env/sherlock.yml` could run
the whole pipeline and then fail at the figures, with an import error and no clue
that the environment was incomplete. Now declared at the version in use.

**The stale figure.** The README put the finished `data/` tree at 2.7 GB; it
measures 1.7 GB, most of it `14_holdout/` and `08_specificity/`. The ~4 GB disk
requirement stays, because module 17 streams about 3,100 genomes through a
temporary directory, and the README now says that is what the headroom is for
rather than implying the tree itself is that big.

---

## D71 — The last module that crashed instead of explaining

**Decision.** Module 11 now stops with a message when there are no 16S copies to
analyse, as every other module does.

**How it was found.** By cloning the published repository and running every
module with no data, which is what someone evaluating this project does first.
D63 fixed three modules that failed this way; module 11 failed later in its own
run, past the point where the earlier sweep's timeout cut it off, so it was
missed. It died on `por_genoma[sorted(por_genoma)[0]][0]` with an IndexError —
an empty dictionary, not a bug in the logic.

**A mistake made while fixing it, recorded because it was avoidable.** The edit
added `die` to an import that already had it, producing
`from common import die, (die, extract, ...` — a syntax error that would have
broken the module outright. Caught by parsing the file immediately after
editing. Appending to an import without reading it first is how that happens.

**Verified in both directions**: with no data the module now prints which module
to run first; with data it still produces what it produced before.

---

## D72 — Deep audit: a stale figure in thirteen places, and a false claim about the reports

**Decision.** Four findings fixed. Two checks that looked like findings and were
not are recorded so they are not chased again.

**The figure that was wrong in thirteen places.** The RefSeq-scale set was quoted
as "3,134 genomes" in the README, the decision log and the full report.

*Correction, 2026-12-28.* This entry said the figure "corresponds to nothing the
pipeline measures". That was wrong: module 17 prints exactly it, as **"a comprobar
aquí"** — the catalogue minus the genomes the pipeline has already used. What makes
it the wrong figure to quote is not that nothing measures it but that **it moves**:
with 329 genomes used it reads 3,207, and once module 14 has taken its 150-genome
holdout sample it reads 3,134. A number that changes with how much of the pipeline
has run is not a property of the set, which is why 3,132 — the genomes carrying
*gluD*, the largest stable denominator — is the one the documents should carry. The
correction stands; the reason given for it did not. The catalogue holds 3,547
assemblies, 51 were unreadable, and **3,132** carry *gluD*. Other documents
already said 3,132, so the repository stated two different sizes for the same set
depending on which file a reader opened. Now 3,132 everywhere, with the table in
the README saying what that number actually counts — the largest denominator any
channel has — instead of leaving it to be read as the set's total.

**A claim about the reports that was false.** The README said `docs/` holds
reports "regenerated from the data so they cannot drift from it". That is true of
three of the seven — `design_report.md`, `validation_report.md` and
`full_report.md`, written by modules 09, 22 and 27 — and false of the other four,
which are one-off analyses written by hand. Worse, each of those four opened with
"Generated from `workflow/NN_*.py`", which reads as if the prose came out of the
module when the module only produces the figures underneath it. All four now open
by saying they are hand-written, on what date, from which module's output, and
that they go stale if the panel changes. The README says which are which.

**Duplicated code, removed.** `leer()` was defined in **six** modules — 22, 25,
27, 28, 30 and 31. The first sweep caught only three: the structural detector
grouped functions by name plus node sequence, and the other three differ by an
optional `sep` argument, a docstring or a return annotation, so they hashed
differently despite doing the same thing. Found by re-cloning the published
repository and grepping for the definition instead of trusting the detector. It now lives in `common.py` as `leer_tsv`,
with the reason for returning `[]` instead of failing written down: several
modules read another module's optional output and must carry on without it.
Verified by regenerating all three modules' outputs and diffing: identical except
the generation date.

**Two non-findings.** The dependency checker reported that module 09 reads output
from modules 10, 11 and 13, which run after it — that is the bidirectional
dependency already documented, and all three reads are guarded with `exists()`.
And the Spanish-language check flagged eight lines in the README, all of them
quoted verbatim: the funded project's title, Chilean institution names and the
grant competition. Translating a funded project's title would be wrong.

**Also cleaned up**: `import csv` left orphaned in modules 25 and 27 by the
`leer()` move, and the variable `izq` left behind in a test by D70's removal of
`base_en`. Both were consequences of this audit's own edits, caught by running the
linter again after each change rather than only at the start.

---

## D73 — The stale figure came back, because D72 fixed the output and not the source

**Decision.** Module 27 now reads the RefSeq-set size from
`17_refseq_scale/cobertura.tsv` instead of carrying it as literal text.

**What happened.** D72 corrected "3,134" to "3,132" in thirteen places, including
`full_report.md`. But that file is generated, and the figure was hard-coded in
two strings inside `workflow/27_full_report.py`. The next run of that module —
which happened in the same audit, while verifying that moving `leer()` to
`common.py` changed nothing — wrote 3,134 straight back. The published report
carried the wrong figure again, and the fix looked complete because the file had
been correct when it was committed.

Caught by re-cloning the published repository and grepping for the figure, rather
than trusting that the edit had held.

**The lesson, which is the general form of the bug.** Correcting a generated file
is not correcting anything: the generator writes it again. Any figure that
appears in a generated report has to come from the data or it will drift, and
this project's own README claims exactly that about these three reports — a claim
that was false for this number specifically. Now it is true: the size is computed
as the largest denominator any channel has, the same way module 32 and the panel
document derive it.

---

## D74 — The direct repeat, closed: no 36-vs-38 discrepancy, and the hairpin holds

**Decision.** The direct repeat stays as it is in `config/config.yaml`. The panel
does not change. Three separate worries about this oligo are now resolved, two of
them were artefacts of how the question was asked, and one real discrepancy is
recorded rather than fixed, for reasons measured below.

This was the item the bibliographic review ranked as the single highest-consequence
open question in the whole design, because this oligo is common to all eleven
crRNA. It is now closed.

**1. There is no 36-vs-38 nucleotide discrepancy. It was a parsing error.**
`config/lwadei_direct_repeats.txt` stores each repeat as `sequence<TAB>count`.
Counting the characters of a whole line gives 38 for a 36 nt repeat followed by a
tab and a one-digit count. **Every natural *L. wadei* repeat in the catalogue is
36 nt**, exactly like the one in use — ten distinct variants, 39 occurrences
across 11 type VI-A arrays. The "36 vs 38" alarm, which this session raised and
carried into the research report, never existed. The literature's "30 nt" figure
is a separate matter and remains unreconciled by any source found.

**2. The repeat in use is a genuine natural sequence.**
`GAUUUAGACUACCCCAAAAAUGAAGGGGACUAAAAC` appears verbatim in the catalogue. It is
the least frequent of the ten variants (one isolate), and it differs by a single
base at position 21 from the variant D08 recommended, which is present in four.

**3. The real discrepancy: D08 said it had been applied, and it had not.**
Commit `e342139` made two changes where the decision called for one. Removing the
spurious leading G and the extra G in the poly-G stretch was the intended fix. The
same edit also changed position 21 from C to U, which D08 never proposed. The
irony is exact: D08's own diagnosis of the original error was *"the pattern of a
copying error that accumulated as the sequence was transcribed by hand"*, and the
correction introduced one more.

**Why it is not being changed back, measured rather than assumed.** Folded with
RNAfold:

- The isolated repeat folds **identically** with U21 or C21 — same structure,
  same ΔG of −6.70 kcal/mol. Position 21 sits in an unpaired region.
- Across the eleven full constructs, nine fold identically either way. Two
  (*tcdC* and *cdtB*'s second guide) differ by **0.40 kcal/mol**, with C21
  marginally more stable.

So the two variants are both natural, fold the same, and differ by less than half
a kilocalorie in two of eleven guides. Against that, switching would change all
eleven published crRNA and require regenerating and republishing the panel. The
measurement does not justify the churn. What did need fixing was the
documentation claiming a correspondence that was not there, and that is fixed.

**4. The hairpin holds in all eleven constructs — after a false alarm of my own.**
The acceptance criterion taken from the review was that the repeat's native
stem-loop must be recovered inside the full construct and the spacer must not
pair into the stem. Applied as literal string equality of the dot-bracket
notation, it failed 4 of 11. Looking at *how* they differed, all four retain the
hairpin completely — outer stem `(((((`, inner stem `((((`, loop, both closures —
and differ only in 1-2 extra pairs at the flanking ends, which are unpaired in
the isolated repeat. **All eleven conserve the structure that matters.** The
criterion was too strict, not the design faulty; a stricter-than-biology test
produced a finding that dissolved on inspection.

That criterion is itself unvalidated — no published work establishes that the
repeat's MFE fold in the absence of Cas13a predicts anything about activity, and
RNAfold models RNA without the protein that binds and remodels it. It is cheap
insurance, not evidence.

**What remains genuinely open.** Whether an engineered direct repeat would work
better: NAR 2026 reports repeat variants that retain catalytic activity after
sequence insertion and structural splitting, and a 2024 report claims a
5′ uridinylate-rich overhang raises collateral cleavage up to sevenfold. Neither
could be read in full from this session's network, and neither is confirmed for
*Lwa*Cas13a. The uridinylate overhang is the one worth pursuing, because it is
orthogonal to spacer choice and would apply to every channel at once — but it is
a bench comparison, not a design change, and it needs the PDF read first.

---

## D75 — Conserved in the toxinotypes, except at the divergent edge of *tcdB*

**Decision.** Module 33 checks the panel's *tcdA* and *tcdB* sites against
sequences deposited in NCBI independently of this project's genome set, stratified
by how far each diverges from the reference gene. The panel does not change; a
limit is now quantified instead of assumed.

**Why it was needed.** Every coverage figure up to here is computed over genomes
this pipeline downloaded itself. Mansfield et al. 2020
(doi:10.1371/journal.ppat.1009181) resolve *tcdB* into 12 subtypes and *tcdA* into
7 from 8,839 genomes and state that toxin variation "poses major challenges for
diagnostic assays". A site conserved across 329 RefSeq genomes is not thereby
conserved across the toxinotypes that typing studies deposit separately. DiffBase,
which catalogues them, is not reachable from this environment, so the check was
built from NCBI, which is.

**Result.**

| Gene | Identity stratum | n | Covered by at least one crRNA |
|---|---|---|---|
| *tcdB* | ≥99 % | 21 | **21/21 (100 %)** |
| *tcdB* | 95–99 % | 40 | **40/40 (100 %)** |
| *tcdB* | **85–95 %** | **50** | **46/50 (92 %)** |
| *tcdA* | ≥99 % | 62 | **62/62 (100 %)** |
| *tcdA* | 95–99 % | 6 | **6/6 (100 %)** |

Three things follow, and the third is the useful one.

*tcdA* is clean: 100 % in both strata, and no sequence in the set diverges below
95 %, so the question of divergent *tcdA* does not arise with this data.

*tcdB* is complete down to 95 % identity and loses 4 of 50 at the divergent edge.
Those four are complete genes aligning over 90 % or more of their length at 85–95 %
identity — real toxinotype variants, not fragments. No sequence fell below 85 %,
so nothing here represents the cryptic clades, whose TcdB shares under 83 % amino
acid identity (D69 records that they need a channel of their own, not a widened
one).

**The finding worth acting on: the second *tcdB* crRNA adds nothing at the
divergent edge.** Within the 85–95 % stratum the first guide covers 46 of 50 and
the second only 34, and the pair together still cover 46 — the second rescues none
of the four the first misses. Its value, the 20 genomes it recovers at RefSeq scale
(D48), is entirely inside the common diversity. So the cocktail is insurance
against *drift*, not against *divergence*, and the reports should say which of the
two it buys.

**Two false alarms this check produced, recorded because both were mine.** The
first version searched `nuccore` and compared the sites against whatever came
back, which is **contigs of assemblies, not trimmed genes** — many shorter than the
gene itself and truncated by construction. That read as 84.5 % coverage for *tcdB*
and 83.1 % for *tcdA*, and would have been reported as a serious gap. Restricting
to sequences that contain the whole gene gives 100 %. The second was the inverse
error: anchoring on the reference gene's exact ends excluded the divergent variants
themselves, which is precisely the group the check exists to interrogate. Only
BLAST with an alignment-coverage floor separates "truncated fragment" from
"complete divergent variant", and until that was used the analysis was measuring
assembly quality rather than biology.

---

## D76 — The panel-wide dimer matrix: clean in six tubes, three pairs to watch if ever merged

**Decision.** Module 34 computes what AOAC Appendix Q asks for and this pipeline
did not have: every oligo of the panel against every other, plus the folding
energy of every amplicon. Nothing in the panel changes. Three pairs are now named
as conditional risks, and the condition is one the current design does not meet.

**What was missing and why it mattered.** Until now the only dimer figure was
PrimedRPA's per-primer `dimerisation_pct` — a number for one oligo, which says
nothing about what happens when 24 oligos share a workflow. Appendix Q asks
specifically to "check all possible primer-dimer interactions", to compute
cross-hybridisation of every primer against every amplicon, and to verify the
positive control is compatible with the singleplex reactions.

**Two method decisions that changed the numbers.**

- **DNA parameters, not ViennaRNA's defaults.** One panel pair reads −10.00
  kcal/mol with RNA parameters and **−7.20 with DNA**: a 39 % overestimate. Every
  primer pair is now computed with `dna_mathews2004.par`; the crRNA keep RNA
  parameters, and the 143 crRNA-primer pairs are RNA-DNA hybrids that ViennaRNA
  does not model, so their energies are flagged unreliable and only their geometry
  is used.
- **Position over magnitude.** A strong dimer in the middle of an oligo consumes
  primer; a weak one occupying the 3′ end prevents extension — Appendix Q puts it
  as "a two-base mismatch at the 3′ end of the primer will result in PCR failure".
  Every pair is therefore reported with its energy *and* with whether it reaches
  the last three nucleotides of a primer.

**Result: 300 pairs, and the answer depends on a question nobody had asked.**
Seventy-seven pairs are stronger than −9 kcal/mol and seventeen touch a primer's
3′ end, but only three are both at once:

| Pair | ΔG | Same channel? |
|---|---|---|
| `cdtB_fw1` + `tcdA_rv1` | −10.20 | no |
| `cdtB_rv1` + `tcdB_fw1` | −9.40 | no |
| `cdtB_fw1` + `gluD_rv1` | −9.00 | no |

**All three are between different channels, and the panel runs as six separate
reactions (D44), so none of these oligos ever meets the other.** Of the 37 pairs
that do share a tube, **zero** are critical. The strongest same-tube interaction
is `crRNA_cdtA` with itself at −20.00 kcal/mol, which does not touch a 3′ end and
is a guide rather than a primer, so extension does not apply.

That makes this a conditional finding, and the condition is exactly the
multiplexing question from D44 and the research report: if channels are ever
merged into one tube to cut reagent cost, these three pairs are what to check
first, and *cdtB*'s primers appear in all three.

**Amplicon folding, now measured for all 46.** The most structured is *tcdA*
rank 3 at −10.60 kcal/mol over 93 nt (−11.40 per 100 nt) — and that is the rank
in the panel. RPA runs at 37–42 °C, where secondary structure persists in a way
it does not in PCR, so this is worth watching at the pilot. **No published
threshold exists** for what amplicon folding energy is too much in RPA, so this is
a ranked list to compare against bench behaviour, not a pass/fail criterion. The
honest statement is that *tcdA*'s amplicon is the most structured of the 46 and
nobody can say from computation whether that matters.

---

## D77 — The Cas13a-specific checks, and the one they found: *tcdA*'s cocktail

**Decision.** Module 35 adds the checks that belong to this chemistry rather than
to PCR. Two come out clean, one found something, and the something points at how
the cocktail partner is chosen rather than at a bad oligo.

**Why this was needed, and it was asked as a question about the system's nature.**
Module 34 implements AOAC Appendix Q, which is written for PCR: its hard criterion
is pairing at a primer's 3′ end, because that is where the polymerase extends.
Three things decide whether a SHERLOCK assay works that no PCR framework looks at,
and the first two had never been checked here.

**1. Cis-cleavage of the reporter — clean.** Cas13a's reporter is poly-U. A spacer
rich in A would hybridise with it and cleave it **in cis**, giving signal with no
target: a false positive that collateral activity does not explain and that no
primer analysis detects. The worst spacer in the panel has **4 consecutive A**
(*tcdA* and *tcdB*), below the 5 a 5-nt poly-U reporter would need to pair fully.
No risk.

**2. The shared direct repeat — clean, once the question was asked properly.** All
eleven crRNA carry the same 36 nt, so if those paired between molecules instead of
folding on themselves, pooling crRNA would make them sequester each other. The
naive comparison says they would: the dimer of two repeats is −16.00 kcal/mol
against −13.40 for two folded monomers, a −2.60 advantage, and by that measure
**all 55 crRNA pairs "prefer" to dimerise**. That is an artefact of the method, not
a finding — two molecules together always have more nucleotides available to pair
than two apart. What decides is the equilibrium fraction at assay concentration,
and at 45 nM the direct repeat's dimer fraction is **0.000 %**. It only reaches
7 % at 1 mM, four orders of magnitude above the assay.

**3. crRNA interference — this one is real.** Computed as equilibrium fractions at
45 nM, eleven of 55 pairs exceed 1 % dimer. Ten of the eleven involve the same
oligo, and the cocktails tell the story:

| Channel's cocktail | Dimer fraction |
|---|---|
| ***tcdA*** | **4.400 %** |
| *cdtA* | 0.074 % |
| *cdtB* | 0.004 % |
| *tcdB* | 0.003 % |
| *tcdC* | 0.001 % |

Four of five cocktails are clean below 0.1 %. *tcdA*'s is **sixty times** the next
one, and `tcdA_crRNA_b` appears in 10 of the 11 high pairs — it is the sticky oligo
of the panel.

**What this actually points at.** `tcdA_crRNA_b` is **not among the gene's eight
eligible candidates**: the cocktail module picks a second guide by non-overlap with
the first and by coverage, and does not consider folding, dimerisation, or whether
the candidate passed the eligibility filters at all. That is the same narrowness
D75 found from the other side, where *tcdB*'s second crRNA adds nothing against
divergent toxinotypes. **The cocktail criterion optimises one property and ignores
the rest.**

Among *tcdA*'s eligible alternatives, rank 2 dimerises with the primary guide at
**0.288 %** — fifteen times less than the current partner — while covering
**99.93 %** at RefSeq scale, the same as the primary. It is a better second guide
by both measures, if it clears the non-overlap requirement.

**Not applied.** Changing a cocktail partner changes a published oligo, and 4.4 %
of guide sequestered is a measurable loss but not a broken channel. The finding is
recorded with the number so the bench can weigh it, and the real fix — widening the
cocktail module's criterion — is a design change that belongs to the next
iteration, not to a panel already out.

---

## D78 — The project form, read at last: what it fixes and where we diverged

**Decision.** The funded application was finally read in full. Its constraints
are now in `config/config.yaml` under `proyecto:`, the reporter it specifies is
recorded with its chemistry, and the rules are declared in
[`docs/DESIGN_RULES.md`](DESIGN_RULES.md). Two departures from the form are
confirmed as deliberate; one detail of the direct repeat is now settled with the
primary source in hand.

**What the form fixes.** LwaCas13a from vector pC013-huLwCas13a; RT-RPA with
TwistAmp Basic RT; readout by fluorescence and by HybriDetect lateral flow;
RNeasy PowerFecal Pro extraction from stool; 60–90 minutes; attomolar LOD;
RT-qPCR as comparator; 25 stool samples a month; RT010 as the non-toxigenic
control. The T7 promoter it specifies is **character-for-character identical** to
the one in `config.yaml`.

**The reporter, which we had been guessing about.** The form gives it exactly:
`5'/56-FAM/mArArU rGrGrC mAmArA rUrGrG rCmA/3Bio/-3'`. It is **not a poly-U**, as
D77 assumed when checking for cis-cleavage — it is a 14 nt lateral-flow reporter
of which only **9 positions are cleavable RNA**, the rest carrying 2′-O-methyl
that Cas13a does not cut. Re-run against the real sequence, the conclusion holds
and is now better founded: the strongest crRNA-reporter duplex is −7.30 kcal/mol
and the longest spacer-complementary stretch is 5 nt, neither enough to pair
stably at assay conditions. No crRNA will cleave this reporter in cis.

**The direct repeat, settled against the primary source.** The form writes it as
`GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAAC`. Compared with `config.yaml`, two
differences and they point in opposite directions:

- In the poly-G stretch the form has **six G** where every natural *L. wadei*
  repeat has four. **The config is right and the form carries the copying error
  D08 diagnosed.**
- At position 21 the form has **C** and the config **U**. Here the form agrees
  with what D08 recommended, and the config is the one that drifted (D74).

So the oligo to order is neither as written: it is the form's sequence with the
poly-G corrected to four, which is also D08's recommendation. D74 measured that
U21 and C21 fold identically and declined to churn eleven published oligos over
0.40 kcal/mol in two of them. That stands — but the team should know that what
the form says and what the config says differ by one base, and that the bench
protocol should name which one was synthesised.

**Two departures, both deliberate.** The form commits to **16S rRNA** as species
control; the panel uses *gluD* (D33), because 16S cannot separate *C. difficile*
from its relatives and *gluD* is the GDH antigen clinical screening already uses.
And the form's results section names "4 crRNA for *tcdA*, *tcdB* and *tcdC*"
while the panel has six channels, keeping *cdtA* and *cdtB* independent (D47):
binary-toxin-only genotypes exist and a composite CDT call would hide them.

**A note on reading primary sources.** Every one of these facts was available in
an eleven-page document. The reporter chemistry was assumed for a whole module
before the form was read, and the direct repeat question stayed open across three
decisions when the form settles half of it in one line. The lesson is the same
one D74 recorded from the other direction: read what the project actually says
before inferring it from the literature.

---

## D79 — Print statements unified, and the rules declared

**Decision.** Three modules printed to stdout directly while the rest of the
pipeline used `log()`; 24 calls are now unified. And `docs/DESIGN_RULES.md`
declares the design rules, which Appendix Q asks for and this project did not
have.

**The print inconsistency.** Modules 12, 13 and 14 used bare `print` for their
summaries. The difference matters because `log()` writes to stderr and flushes,
so its output interleaves correctly with subprocess output and survives
redirection; `print` buffers to stdout and can appear out of order in a long run.
Verified by running all three afterwards rather than trusting the linter.

**What the rules document declares**, in the order Appendix Q asks: what the
funded project fixes and the design cannot change; the hard filters, each with
its config key and its reason; the ranking order, stating plainly that ADAPT's
predicted activity is **not** an input and what that costs (D66, D67); what
counts as an off-target hit, with the field's competing thresholds named because
there is no standard; the cocktail rule together with the two findings that show
it is too narrow (D75, D77); and what is measured but deliberately not scored,
because no published threshold exists for it.

That last section is the honest part. Target accessibility, PFS identity, panel
dimers and amplicon folding are all computed and reported, and none of them
rejects a candidate, because no published work establishes where the line is.
Saying so is better than inventing a threshold and presenting it as a criterion.

---

## D80 — The direct repeat now matches the project form at position 21

**Decision.** `config/config.yaml` carries
`GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAAC`: the project form's base at position 21
(C, not U), with the poly-G stretch at the four G every natural *L. wadei* repeat
has rather than the six the form carries. All eleven crRNA were regenerated.

**Why this reversed D74's conclusion.** D74 declined to switch position 21,
measured: the two variants fold identically, −6.70 kcal/mol either way, and only
two of eleven constructs differed, by 0.40 kcal/mol. Against that, switching meant
regenerating eleven published oligos. That reasoning was sound on the evidence it
had — which did not include the project form. The form settles it: the team's
protocol says C, D08 recommended C, and four isolates in the natural catalogue
carry C against one carrying U. Matching the document the laboratory will order
from outweighs avoiding churn, and the churn turned out to be free.

**What the change cost, measured rather than assumed.**

| | Before | After |
|---|---|---|
| Repeat hairpin | −6.70 kcal/mol | **−6.70, identical structure** |
| Constructs keeping the hairpin | 11/11 | **11/11** |
| *tcdA* cocktail dimerisation | 4.400 % | **4.412 %** |
| Unit tests | pass | **pass** |

Nothing improved and nothing degraded. The sequence is now a verbatim natural
*L. wadei* repeat, the one present in four isolates rather than the one present in
one.

**A step that would have left the panel inconsistent.** Regenerating modules 07,
09 and 13 updated only **six** of the eleven crRNA. The five cocktail guides come
from module 21, which had not been re-run, so the panel briefly held six guides
with C and five with U — a panel that would have been ordered as a mixture of two
repeat variants. Caught by comparing every oligo against the previous commit
instead of assuming the regeneration was complete. The full chain is modules 07,
21, 09, then everything downstream: provenance, both reports, figures, the
sequence package, the published panel, and the two dimer checks.

**What this does not settle.** Whether an engineered repeat would work better, and
whether the 5′ uridinylate overhang raises collateral cleavage sevenfold. Both
need papers this session could not reach, and both are bench comparisons rather
than design changes. What is settled is that the oligo about to be synthesised
matches the protocol it will be synthesised from.

---

## D81 — The coverage figures are conservative: every gap is one mismatch

**Decision.** Module 36 measures coverage with 0, ≤1 and ≤2 mismatches instead of
exact matching only, and records where each mismatch falls. The panel does not
change. What changes is how its numbers should be read and reported.

**Why exact matching understates the panel.** Every coverage figure this pipeline
reports counts a genome as covered only if the site appears letter for letter.
Cas13a does not require that. Molina Vargas et al. 2024
([DOI](https://doi.org/10.1093/nar/gkad1132)) profile its mismatch tolerance and
show that **where** a mismatch falls matters more than how many there are, and
Leski et al. 2023 locate the unforgiving regions: the HEPN switch at spacer
positions 5–8 and the central seed at 9–16.

**Result, over the 329 design genomes.** With one mismatch tolerated, **all eleven
channels reach 100 %**. Only three were below it on exact matching:

| Channel | Exact | ≤1 mismatch | Gain |
|---|---|---|---|
| `crRNA_tcdB` | 98.91 % | **100 %** | +1.09 pp |
| `crRNA_cdtA` | 99.10 % | **100 %** | +0.90 pp |
| `tcdB_crRNA_b` | 99.64 % | **100 %** | +0.36 pp |

Five genomes in total are not matched exactly, and **every one of them differs by
a single base**. There is no genome in the design set that the panel misses by
two or more.

**Where those five mismatches fall — the part that decides anything.** Four are at
spacer positions 3, 3, 3 and 24, all **outside** both critical regions, where the
literature says Cas13a tolerates a mismatch. **One** is at position 9 in
`crRNA_tcdB` against `GCF_018885045.1`, inside the central seed, and that is the
only genome in the set with a real chance of being missed by that guide.

**What this means for how the numbers are stated.** Saying "*tcdB* covers 98.64 %
at RefSeq scale" is accurate but reads as though 1.36 % were undetectable. The
honest statement is that the uncovered fraction is a single mismatch, mostly in
positions the enzyme forgives, and that the panel's effective coverage is
probably higher than the figure it reports. The reports should carry both numbers.

**What this does not establish.** The tolerance is from the literature, not from
this assay: no bench work here has measured whether these specific guides detect
these specific single-mismatch targets. And the measurement is over the 329 design
genomes, because the 3,547 RefSeq genomes are downloaded to a temporary directory
and not kept — re-running module 17 with mismatch tolerance is a local job worth
doing, and the expected direction is the same.

---

## D82 — Repository hygiene: ViennaRNA dot plots had been committed

**Decision.** Five `.ps` files were removed from the repository and the pattern
added to `.gitignore`.

**What they were.** `AAdot5.ps`, `ABdot5.ps`, `BBdot5.ps`, `Adot5.ps`,
`Bdot5.ps` — dot plots that RNAcofold writes into the working directory when it
runs with `-c`. They came from exploratory commands run by hand during D77's
analysis, not from any module, and a `git add -A` swept them in. They had been
tracked since then.

**Checked rather than assumed.** Modules 34 and 35 were run with the directory
clean afterwards: **zero** `.ps` files appear, because both call ViennaRNA with
`--noPS` and inside a temporary directory. The four modules that name RNAfold or
RNAplfold without `--noPS` — 05, 09, 20 and 27 — only mention them in comments or
in the provenance manifest; none executes them. The pipeline was never the source.

**The general lesson, which has now cost something twice.** `git add -A` adds
whatever is in the tree, including the residue of interactive exploration. The
`.gitignore` now covers `*.ps`, `*_dp.ps` and `*_ss.ps`, but the habit worth
keeping is looking at `git status` before committing rather than after.

---

## D83 — Reproduction from a clean clone, verified end to end

**Decision.** The repository reproduces. Verified by cloning what is published and
following the README as a newcomer would, rather than by asserting it.

**What was tested, and what each step proves.**

- **The environment resolves** from `env/sherlock.yml` as written, including the
  `matplotlib` that D70 added after finding it undeclared.
- **Module 01 downloads.** Started from the clean clone it fetched the 156 MB
  assembly summary and 410 MB of genomes in the first minute, so the NCBI path,
  the datasets CLI and the network settings all work as documented.
- **The analysis chain runs with the clone's own code**: modules 09, 13, 21, 34,
  35 and 36, then the five that write documents — 22, 27, 25, 28 and 23. Eleven
  modules, no failures.
- **The output is identical.** `docs/panel/oligos.tsv` and
  `docs/reports/validation_report.md` produced by the clone match the originals
  **by md5**. Same code and same data give the same bytes, which is the actual
  claim reproducibility makes.
- **ADAPT is found by autodetection**, without `--adapt-bin`, and runs.

**What was not tested, stated so nobody reads more into this than it says.** A
full cold run from zero takes about three hours and was not completed end to end:
module 01's download was interrupted after a minute once it was clear it worked,
and module 17, which streams 3,547 genomes through a temporary directory, was not
re-run from the clone. Nor was any of this tested on a different machine — a
different distribution or conda prefix could still surprise someone, which is why
the README documents the `--adapt-bin` escape hatch.

**The one thing to do differently on a local machine.** Module 17 measures
coverage by exact match only. D81 showed that every gap in the design set is a
single mismatch, and four of five fall outside the regions Cas13a does not
forgive, so re-running that module with mismatch tolerance — which needs the
genomes kept rather than streamed — is the measurement worth making where disk is
not rented by the hour.

---

## D84 — The environment did not install on another machine, and D83 missed it

**Decision.** Both environment files now pin exact patch versions and declare
`nodefaults`. The failure was reported from a real machine, not found here.

**What happened.** D83 claimed the repository reproduces, having verified the
environment with `--dry-run` **on this container**, and said explicitly that a
different distribution or conda prefix could still surprise someone. It did, the
same day. On the user's machine `conda env create -f env/sherlock.yml` failed
with `LibMambaUnsatisfiableError`, a dependency tree hundreds of lines long, and
at its root:

```
package busco-1.2-py27_0 requires python 2.7*, but none of the providers can be installed
```

**Why busco, which this project does not use.** It never appears in either YAML
and no module calls it. It arrives through **`barrnap`, which was declared
without a version**. Unpinned, the solver may reach barrnap builds old enough to
depend on busco, which depends on augustus, which depends on boost and r-base —
and from there every pin in the file becomes unsatisfiable. The error blamed
`python=3.11`, `numpy=2.4`, `matplotlib=3.11` and `viennarna=2.8.0` in turn,
none of which was the cause.

**The second half of the cause, visible in the user's own log.** Their conda
resolved with three channels:

```
Channels:
 - conda-forge
 - bioconda
 - defaults
```

The file declared only the first two. `defaults` was added by their global
configuration, and it is where the old builds live. The same file solves here
because this container's conda does not add it — which is exactly the class of
difference `--dry-run` on one machine cannot detect.

**The fix, verified under the failing conditions rather than the passing ones.**
`barrnap=1.10.6` was tested with `defaults` deliberately enabled, and resolves.
Every other package now carries its patch version, read from the environment
that actually works, and both files declare `nodefaults` so that a third channel
in someone's configuration cannot change what gets installed.

**What this says about D83's claim.** It was not wrong about what it tested — the
clone does reproduce, byte for byte, given a working environment. It was wrong
about how much that proved. "The environment resolves" was verified on the only
machine where it was already known to work, which is the weakest possible place
to test an installation. The lesson is specific: an environment file is tested by
installing it somewhere that has never had it, and `--dry-run` on the machine
that built it tests almost nothing.

**A note for whoever hits the next one.** The README now says to report the
package the error names rather than relax the pins. A pin loosened to make the
solve pass is a pin that no longer describes what was tested, and the next person
inherits an environment nobody has run.

---

## D85 — The real cause: a barrnap version that is not barrnap

**Decision.** `barrnap=0.9`, verified by installing the environment for real
rather than by solving it.

**Why D84's fix was not enough.** Pinning `barrnap=1.10.6` and adding
`nodefaults` removed the third channel — the second attempt resolved with only
conda-forge and bioconda — but still failed, now on
`nothing provides boost 1.57* needed by augustus-3.2.3`. busco was still in the
tree, which meant the pin had not reached the cause.

**What that version actually is.** The package installed here as
`barrnap-1.10.6` declares these dependencies: `aragorn`, `bedtools`, `diamond`,
`infernal`, `mmseqs2`, `pyrodigal`, `transtermhp`, `taxonkit`, `any2fasta`.
**None of those belongs to barrnap**, which is a Perl script wrapping HMMER —
they are bakta's. The installed binary reports **1.10.5**, conda's metadata says
1.10.6, and bioconda's index tops out at 1.10.5: three different answers for one
package.

`conda list --export` was read as ground truth when writing D84's pins, and it
gave a version string that does not resolve elsewhere. When the solver cannot
place `barrnap=1.10.6` it falls back through the version list into builds old
enough to depend on busco, and from there the cascade that filled two error logs.

**The fix.** `barrnap=0.9` — the canonical version of Seemann's tool, whose
dependencies are exactly `bedtools`, `hmmer` and `perl`. It is also all this
project needs: module 11 uses barrnap only as a fallback for genomes whose 16S is
not annotated, and returns an empty list if it is absent.

**Verified the way D84 said it should be.** Not with `--dry-run`, which passed
before and proved nothing, but by creating the environment for real in a fresh
prefix. It installs; the versions match the reference environment exactly
(Python 3.11.18, numpy 2.4.6, pandas 3.1.2, matplotlib 3.11.2, scipy 1.17.1,
biopython 1.88); mafft, ViennaRNA 2.8.0, blast, seqkit, primer3, bowtie2,
datasets and barrnap 0.9 all present and reporting; unit tests pass under it; six
pipeline modules run to completion.

**One false alarm from that test, recorded.** Three ViennaRNA-dependent modules
first failed with `FileNotFoundError: 'RNAfold'`. That was the test's fault, not
the environment's: they were invoked as `$PREFIX/bin/python3 module.py` without
the prefix on `PATH`, so the subprocess calls could not find the binaries. With
the environment activated, as anyone would use it, all three pass. A failure in a
test harness is not a failure in the thing being tested.

---

## D86 — The interpreter was pinned too tightly, and busco was never the problem

**Decision.** `python=3.11` instead of `python=3.11.18`. Libraries keep their
patch pins.

**How this was finally diagnosed.** By noticing that every verification so far
had used the wrong tool. The `conda` in this container is a shell script
wrapping **micromamba**; the failing machine runs conda with the **libmamba**
solver. Three rounds of fixes were tested against a solver that was never the
one failing. Miniconda was installed here (conda 26.10) and the user's command
reproduced properly, which is what should have happened before D84.

**What the error was actually saying.** busco, augustus and boost 1.57 are
noise — they appear because mamba prints every package in the conflict cycle,
not the ones requested. Nothing in this repository asks for them, and the user's
`create_default_packages` is empty, and clearing the index cache changed
nothing. The root is three lines further down:

```
python =3.11.18 is not installable because it requires
  libsqlite >=3.54.1,<4.0a0 but there are no viable options
    libsqlite would require icu ... which conflicts
```

Pinning the interpreter to an exact patch forces one `libsqlite` range, which
forces one `icu` range, which collides with what `matplotlib`'s `libharfbuzz`
needs. The solver then walks backwards through every package that could relax
the constraint — including, eventually, ancient blast builds that busco depends
on — and reports the wreckage.

**Verified.** With `python=3.11` and every other pin unchanged, conda 26.10 with
libmamba resolves the full fifteen-package spec, and **selects python 3.11.18
anyway**. The pin was not buying the version; it was only removing the solver's
room to reach it.

**The rule this leaves.** Pin libraries to the patch, because that is what
changes results — numpy, pandas, matplotlib, scipy, biopython, and the
bioinformatics tools. Do not pin the interpreter past its minor version: it
constrains the whole dependency graph through libsqlite, openssl and icu, and
buys nothing, since the solver converges on the same build when left alone.

**What is still unverified.** `conda env create -f` could not be run here
against the file itself: this conda demands acceptance of the Anaconda channels'
Terms of Service before it will read any environment file, and accepting terms
on someone else's behalf is not mine to do. The fifteen specifications were
verified with `conda create --override-channels -c conda-forge -c bioconda`,
which exercises the same solver on the same packages but not the file-reading
path.

**On the three previous attempts.** `nodefaults` was a real improvement and the
user's channel list shrank to two because of it. The barrnap pin was not the
cause, though 0.9 is the right version and the 1.10.x series genuinely does
declare bakta's dependencies. Both were reasonable inferences from the error
text, and both were wrong, because the error text was describing a cycle rather
than a cause. Reading the first line of a mamba conflict tree is how that
happens; the useful line was the one about python near the end.

---

## D87 — The pins bought nothing and cost everything

**Decision.** `env/sherlock.yml` fixes only Python's minor version. Every other
package is unpinned.

**The evidence that settles it.** Run with no pins at all, conda's solver selects
**exactly the versions the pins named**: python 3.11.18, biopython 1.88, numpy
2.4.6, pandas 3.1.2, matplotlib 3.11.2, scipy 1.17.1, mafft 7.526, viennarna
2.8.0, blast 2.17.0. The pins were not choosing those versions — the solver
converges on them from the channel priorities alone. What the pins did was remove
the solver's freedom to reach them by a different route, and on an index that
differs even slightly from the one they were written against, there is no route
left.

**Four failed attempts, and what each got wrong.**

1. D84 pinned every patch version and added `nodefaults`. The channel fix was
   real — the user's list dropped to two — but the pins were the problem, not the
   solution.
2. D85 blamed barrnap 1.10.6. Wrong: unpinned, the solver picks 1.10.6 happily.
   The observation that its dependencies are bakta's was accurate and irrelevant.
3. D86 blamed `python=3.11.18`. Closer — relaxing it changed the error — but
   still a symptom. The next error named matplotlib, then viennarna and gsl.
4. Each attempt read the first line of a mamba conflict tree and treated the
   package named there as the cause. A conflict tree names everything in the
   cycle. The cause was the shape of the constraint set, not any member of it.

**Why this was not obvious from here.** Every verification until D86 used
micromamba, not the conda+libmamba the failure was reported under. Even after
installing real conda, the solve succeeded here with the full pin set, because
this container's package index is not the user's. **A pinned environment can only
be verified on the machine it is for**, and no amount of testing elsewhere
substitutes.

**Where the exact versions live now.** In the provenance manifest that module 20
writes on every run, which records each tool's version as it actually ran. That
is the honest place for them: a record of what happened, not a constraint on what
may happen. To repeat a specific run, read its manifest and pin from there.

**What is lost, stated plainly.** Two people installing this environment a year
apart may get different library versions, and results could differ. The
mitigation is the manifest, not the YAML. The alternative — a pinned file that
installs nowhere — gives reproducibility on paper and nothing in practice.

**Verified on the machine that was failing.** Both environments now build there:
`sherlock` solves and installs, and `adapt` installs with its pip dependencies,
including the protobuf 3.19.6 downgrade TensorFlow 2.3.2 needs. Five attempts
were made at this; the one that worked removed constraints rather than adding
them.

---

## D88 — Threads raised to 16, and what the GPU does not buy

**Decision.** `threads: 16`, and module 06 stays on CPU.

**Why 16 and not 24.** The machine has 16 physical cores and 24 logical threads.
MAFFT and BLAST, the only consumers, do their work on the physical cores; the
remaining logical threads keep the machine usable through a three-hour cold run.

**Why the GPU does not help the design step.** ADAPT pins TensorFlow 2.3.2, which
requires CUDA 10.1. The installed toolkit is CUDA 13, so the GPU is invisible to
it, and reaching it would mean a container carrying the old toolkit — for a step
that is single-threaded regardless. Module 06 on CPU is correct, not
misconfigured.

**Where the GPU does change something.** The Fu et al. 2025 activity model is
PyTorch. Training it in the cloud container reached epoch 27 of 150 in two hours
and never converged, so every guide score from it rests on a half-trained net
(D67). On this GPU that training is minutes, which makes it the one step where
the hardware changes an answer rather than a wait.

---

## D89 — A separate environment for the one GPU step

**Decision.** `env/fu-gpu.yml`, apart from the main environment.

**Why separate.** PyTorch and the CUDA runtime are roughly 3 GB, and not one of
the 36 pipeline modules imports torch. Putting them in `sherlock.yml` would make
every install of this project carry a dependency that only `tools/fu_model/`
uses.

**The one thing that matters in the file.** PyTorch is requested by build,
`pytorch=*=cuda*`, not by version. Asked for by name alone, the solver picks a
CPU build: it installs without any warning and trains at exactly the speed of
having no GPU, which is a failure that looks like success.

**Verified, and how far.** conda 26.10 with libmamba, simulating the driver with
`CONDA_OVERRIDE_CUDA=13.0`, resolves to PyTorch 2.15 with CUDA 13.4 on Python
3.11. It was **not** verified against a real GPU: this container has none, and
without an NVIDIA driver conda does not declare the virtual package `__cuda`, so
the solve fails with `nothing provides __cuda`. That message means no GPU here,
not a broken file.

**The inference, and then the measurement.** Minor-version compatibility should
let a CUDA 13.4 build run on a driver reporting 13.0. That was an inference from
how CUDA versioning works, flagged as such because it is the kind that should be
tested rather than trusted. It has now been tested on the machine itself:
`torch.cuda.is_available()` returns `True` and the device reports as *NVIDIA
GeForce RTX 4060 Laptop GPU*. The environment resolves to a real CUDA build, and
the check stays in the README because a CPU build would have installed just as
quietly.

---

## D90 — One command for the GPU step, and two paths left undiscovered

**Decision.** `tools/fu_model/00_train_and_score.sh` runs the whole Fu-model
workflow.

**Why a script and not instructions.** One of the six steps is uncommenting a
`torch.save` line in somebody else's training script. Without it the training
runs to completion and saves nothing, which costs however long training took and
leaves no sign of what went wrong. That is the kind of step that should not be
left to a reader following a list.

**What it does not assume.** The name of the weights file and the location of the
encoding script inside Fu et al.'s repository are found with `find`, not written
in. This repository has never had their tree open to read — the earlier attempt
to attach it was declined, and the later one was for the model, not the layout —
so a hardcoded path would be a guess dressed as a fact. If either is missing the
script stops and names what to look for.

**Verified only as far as it can be here.** Syntax checks pass, and the control
flow was read through. It has not been executed: there is no GPU in this
container, and the first thing it does is refuse to continue without one.

---

## D91 — BADGERS, for one channel and not the panel

**Decision.** Module 37 runs Mantena et al. 2025 (doi:10.1038/s41587-024-02422-w)
against the tcdC RT027 channel only, as a comparison against module 10's design,
not as a replacement for anything.

**Why not the whole panel.** The five genes already reach 100 % coverage down to
95 % identity with natural guides (D75). An artificial guide cannot improve on
100 %, and every artificial oligo costs synthesis and validation that the pilot's
25 samples a month have to absorb.

**Why this channel.** Discriminating tcdC Δ117 is telling one base apart. Module
10 does it by placing a synthetic mismatch in the seed region, chosen by hand
from a short list. BADGERS searches for exactly that, and the paper reports its
designs converging on the same tactic — the discriminating SNP in Cas13a's
mismatch-sensitive region. Same idea, reached by search instead of by eye, which
makes it a fair comparison rather than a different approach.

**How it is wired in.** Not invoked. BADGERS needs Python 3.7 and carries ADAPT
as a dependency, so module 37 prepares its input and reads its output — the same
two-phase split module 29 uses for PrimedRPA, for the same reason.

**Verified.** On the existing tcdC alignment the module partitions 67 RT027
sequences from 202 others and writes both as FASTA, all 269 at 699 nt, which is
the mutual alignment `diff` requires. Compiles and the 31 tests still pass.

**A claim made before it was checked.** This entry first said the module passed
ruff. It did not: ruff reported an unused `List` import, and ruff was not even
installed in the environment the claim was written from. The import is gone and
ruff now passes across `workflow/`, `tools/` and `tests/`. The claim was cheap to
verify and was published unverified anyway, which is the same failure as D83 at a
smaller scale.

**Not verified, and worth saying.** Whether BADGERS' own `requirements.txt` still
installs on a 2026 package index. Python 3.7, pip and git-lfs resolve; their pip
dependencies were left to their setup script rather than pinned here, because
pinning them would mean guessing which versions they expect, and D87 is what
guessing versions costs. Also unverified: everything downstream of running their
tool, since it has not been run.

**The caveat that belongs in any paper using this.** BADGERS was built for viral
sequence diversity, and ADAPT's activity models were trained on viral targets.
Using it on a bacterial gene is an extrapolation.

---

## D92 — Three quiet failures, checked before they happen

**Decision.** `tools/badgers/00_setup_and_run.sh` sets BADGERS up and runs it.

**The three things it checks first**, each of which fails later and confusingly
if left alone:

1. **git-lfs present.** Their repository stores the WGAN weights as LFS objects.
   Clone without the filter and you get text pointers; nothing complains until
   the model is loaded, by which time the cause is several steps behind.
2. **The WGAN weights are models, not pointers.** Checked directly, by reading
   the first 40 bytes of every `.pt`, `.pth`, `.h5` and `.pkl` and looking for
   the LFS pointer header. If any are pointers it runs `git lfs pull` rather
   than reporting a problem it can fix.
3. **The input FASTA files are aligned to one another.** `diff` requires it, and
   each file being internally aligned is not enough. Verified against the real
   input: two files, every sequence 699 nt.

**One correction to their README.** It says `git lfs clone`, which has been
deprecated since git-lfs 2.x. The script runs `git lfs install` and then a plain
`git clone`, which fetches the objects through the filter.

**Verified.** Syntax checks pass and the alignment check was run against
`data/37_badgers/entrada` — it passes on the real input. The rest has not been
executed: their tool needs their environment, which is on the other machine.

---

## D93 — AllTheBacteria, 23,690 genomes instead of 3,547

**Decision.** Module 38 measures panel coverage against AllTheBacteria (Hunt et
al. 2026, doi:10.1101/2024.03.08.584059). Module 17 and RefSeq stay as they are.

**The numbers, measured rather than estimated.** The species-call table was
downloaded and counted: AllTheBacteria holds 2,763,297 samples, of which **32,262
are Clostridioides difficile** and **23,690 pass their quality filter**. RefSeq,
which module 17 uses, holds 3,547 of the species. ENA separately reports 35,323
assemblies and 32,572 raw WGS runs for the taxon, so the AllTheBacteria figure is
the raw data reassembled uniformly rather than a different collection.

**Why the design set does not change.** Modules 01-07 keep the 306 complete and
chromosome-level genomes. Short-read assemblies average 272 contigs here and
reach 1,175; feeding those into per-gene MAFFT would reintroduce exactly the
truncated-gene artefact that produced the false 84.5 % for tcdB (D72), and
aligning 8 kb of tcdB across tens of thousands of sequences is not a tractable
job anyway. More genomes help validation, not design.

**How the access works, and that it was tested.** Not through LexicMap: their
prebuilt index is 5.24 TiB, and their own documentation recommends queries over
100 bp, where this panel's probes are 28 nt. Not through the per-species
tarballs either: the files were deliberately renamed to drop species names, and
each holds ~4,000 mixed-species FASTA. What works is the per-sample S3 path,
`s3://allthebacteria-assemblies/<SAMPLE>.fa.gz`, unsigned. That was verified
end-to-end from here: the species table downloads, filters to 32,262 rows, and
three sample genomes fetched as HTTP 200 at ~1.3 MB each, unpacking to 104-144
contigs and 4.1-4.5 Mb, which is the right size for the organism.

**Run on real data.** Twelve AllTheBacteria genomes: gluD, tcdA, tcdB and tcdC at
100 %, cdtA at 83.33 %, cdtB at 91.67 %. The binary-toxin figures are expected to
sit lower — the CDT locus is present in a subset of strains, so this measures its
prevalence, not a defect in those guides. Twelve genomes is not a result; it is
evidence the module works.

**The limit it inherits, and what the module does about it.** Presence is exact
match, so a site falling on a contig boundary counts as absent even when the
strain carries it. That happens more with hundred-contig assemblies than with
closed genomes, so the module reports the mean contig count of the assemblies
where each probe was missing alongside the mean for the whole set, and flags a
probe when the missing ones are more than half again as fragmented. A coverage
drop that concentrates in the most broken assemblies is an artefact.

**Not in run_all.sh.** It downloads about 31 GB. Reproducing the design should
not cost that, so modules 37 and 38 are both run by hand.

**Shared code, not copied.** `sondas_del_panel()` and `busca()` moved from module
17 to `common.py`, and module 17 now imports them. Two modules measuring the same
panel against different catalogues must read the panel the same way; copying that
function is how the two would drift apart.

---

## D94 — Step 1 on the lab machine, and a question closed about Chilean strains

**What ran.** Module 01 on the project machine: 38,624 NCBI assemblies consulted,
312 passing the filter, plus 12 Chilean and 5 anchors, **329/329 complete**. The
quality audit reproduces D35 exactly: 15 of 329 below a common threshold, four
with the ANI taxonomy check at `Failed`. Those four stay, for the reason D35
measured — excluding them changes no candidate.

**A question that was worth closing.** This is a Chilean project and the config
pins 12 Chilean strains, so: has anything new been deposited since that list was
written? Checked two ways against ENA.

By country, `country="Chile"` returns **6 samples** for the taxon. Five are
SAMEA5418172-176; resolving three of them through NCBI gives **PUC47, PUC51 and
PUC99** — already in the config. The sixth is SAMN48030537, **PUC_256**, also
already there.

By strain name, `strain="PUC*"` or `"ICC*"` returns **two samples** in all of ENA:
PUC_256 again, and **ICC-45 from Fortaleza, Brazil**.

**So the 12 pinned strains are, as far as public archives go, the whole deposited
set.** That is worth stating in the paper rather than leaving implicit: the
regional representation is not a sample of what exists, it is what exists.

**One strain found and deliberately not added.** ICC-45 (SAMN04011654) is
Brazilian, and the only other Latin American isolate with a comparable strain
name. Adding it would widen the design set, which is a scope decision rather than
a fix, so it is recorded here and left to the project.

**A caveat on both searches.** ENA's `country` field is sparsely populated — 6
records out of tens of thousands for this taxon — so absence of a country
annotation is not absence of the isolate. The strain-name search is the firmer of
the two, and only because these strains carry a distinctive prefix.

---

## D95 — Whether the panel fires on a broken gene

**The question nobody had asked.** Module 03 rejects, per gene, sequences that the
annotation called by the target name but whose sequence does not resemble the
reference. In cdtA that is 99 of 329, and the report already separates them well:
84 are fragments that do share sequence with the reference — the degenerate gene,
which the CdtLoc is known to carry (Carter et al. 2007,
doi:10.1128/JB.00731-07) — and 15 are normal-length sequences with no homology,
other genes the annotation gave the same product.

The fragments matter clinically, and that had never been measured. If the cdtA
crRNA site falls inside what survives in a pseudogene, the assay reports binary
toxin in a strain that cannot produce it. For an assay whose purpose is telling
toxigenic *C. difficile* apart, that is not an implementation detail.

**What was wrong with the first answer.** Module 39 first reported **0 of 99**,
which reads as a clean result and is mostly an artefact: the rejected sequences
have a median length of 526 nt, the site ends at position 1027 of the 1,392 nt
gene, and **only 14 of the 99 are long enough to reach it at all**. The other 85
could not contain the site whatever their sequence. Counting them in the
denominator turns a length limit into a finding — the same shape of error as the
false 84.5 % for tcdB (D72) and the dimer comparison of D76.

**The honest numbers.** cdtA: **0 of 14** among the sequences that could carry it.
tcdB: **0 of 0** — all six rejected sequences stop short of position 7022, so
nothing was measured there and the module now says so instead of reporting a zero
that means nothing.

**So: the cdtA site sits in a region the pseudogenes have lost.** That is real and
worth having, and it is a statement about 14 sequences, not 99.

**What had to change to measure it.** The rejected sequences were being
discarded. `gene_profile()` now returns them and module 03 writes them to
`<gene>.rechazados.fasta`: cdtA 99, cdtR 65, tcdE 53, tcdR 53, tcdB 6. The module
03 counts are unchanged — 111 cdtA, 112 cdtB, and so on, identical to the run on
the project machine.

**On the tool that is not needed.** The obvious reading of "99 misidentified" is
that NCBI annotation is unreliable and the fix is uniform reannotation with Bakta
or Prokka. The arithmetic says otherwise: module 02 finds 114 genomes carrying
binary toxin, so 215 lack the CDT locus, and cdtB reports exactly 215 unannotated
while cdtA reports 115 unannotated plus 99 rejected, which is 214. The rejects
are genomes **without the locus** whose annotation attached the product name to
something else, and the containment filter caught them. Nothing is misannotated
that matters. Adding a 3 GB annotation dependency to fix a working filter would
be cost without benefit.

---

## D96 — The accessibility assumption, measured instead of reasoned

**What was already right.** `DESIGN_RULES.md` has said all along that module 05
uses a local RNAplfold window "because Cas13a meets the RT-RPA transcript, not the
full mRNA". The reasoning was there and it was correct. What was missing is that
nobody had folded the actual transcript.

**Module 40 does that.** For each panel amplicon it takes the sequence the T7 step
produces, folds it as RNA with no window at all — the transcript is short enough
to fold whole, and imposing a window would reimpose the very assumption being
tested — and reads the probability that the crRNA site is unpaired.

**The result.** Eight of eleven sites are **more** accessible in the real
transcript than in the gene, by up to **19.3x** for tcdC. Three are less so, all
three being cocktail guides: tcdA (1e-6 to 0), cdtA (0.7x) and cdtB (0.7x). So the
worry that motivated the module — a site open in the gene getting sequestered in a
hairpin once the only RNA present is a 92 nt amplicon — does not hold. A short RNA
has less partner available, and the amplicon releases the site rather than
hiding it.

**What the first version of this measurement got wrong.** It reported the
transcript probabilities alone: 0.0000 to 0.0101, which reads as alarming and
means nothing. The probability that 28 consecutive nucleotides are all unpaired is
tiny in any RNA. Only the comparison against what module 05 measured for the same
site carries information, and the module now computes that pairing itself rather
than leaving it to whoever reads the output.

**Why none of this changes a decision.** Accessibility is in section 6 of the
design rules — checked, reported, never scored — because no published work ties
any accessibility metric to Cas13a cleavage rate. Every value here, in either
context, sits between 1e-6 and 1e-2, so the metric does not discriminate between
candidates even if one wanted it to. The three cocktail guides that come out worse
do so at magnitudes where the difference is numerically meaningless.

**What it is worth, then.** A stated assumption is now a measured one, and it
turned out to be the conservative direction. For a paper, "we verified that site
accessibility does not degrade in the transcript that the assay actually forms" is
a sentence that can be written because the number exists.

---

## D97 — The output that invited the wrong reading

**What happened.** Reading module 07 output on the project machine, the second
row for tcdB was rango 2 — second by predicted activity, and covering **74 of
274** design genomes. That looks like the pipeline about to pick a guide covering
27 % of the set.

**It was not.** §3 of the design rules puts coverage first and states that ADAPT's
predicted activity is deliberately **not** an input to the ranking; modules 08, 09
and 17 decide the panel, and the panel in fact carries tcdB rango 7, at 271/274.
The pipeline was doing exactly what it says it does.

**But the table was sorted by activity**, with activity in the second column, so
the first row read as the best candidate. It is not a ranking, it is a listing,
and nothing said so. The failure mode is not hypothetical: the author of this
pipeline read its own output and briefly believed a guide covering 27 % was about
to be selected.

**The fix.** Sort by coverage, put coverage before activity, and print one line
saying the order is not the selection. Three changes, no logic touched, and the
output now agrees with the rules the project already wrote down.

**The general point.** Everything about the ranking was correctly decided,
correctly implemented and correctly documented. The defect was entirely in how the
numbers were presented, and it was enough to mislead someone who knew the rules.
An output that invites the wrong conclusion is a defect even when every number in
it is right.

---

## D98 — BADGERS: a good tool, and not yet the right time

**The question.** Whether to run BADGERS (Mantena et al. 2025,
doi:10.1038/s41587-024-02422-w) on this panel.

**The answer: not before the bench.** One number from module 07 on the project
machine settles it. **tcdC rango 1 and rango 2 both cover 269/269** design
genomes and pass every check. As a detector, that channel is already perfect, and
an artificial guide cannot improve on 100 %.

**What BADGERS would actually address** is a different problem: discriminating the
Δ117 deletion. Module 10 already produces a guide for that, with a synthetic
mismatch placed by hand in the seed region. Whether it discriminates well enough
is a bench question, and no in-silico work answers it.

**The order that costs least.** Synthesise the panel; test module 10's
discriminant against the RT027 and RT010 controls; run BADGERS for that channel
**only if that fails**. Deferring costs nothing — module 37 and `env/badgers.yml`
are written and will keep. Running it now costs something real: an artificial
guide carries several mismatches to every natural sequence, so it needs more
characterisation than a natural one, and a pilot with 25 samples a month pays for
that out of the same budget as a panel that is already finished.

**Recorded so the decision is not re-litigated.** The trigger for running it is
named: insufficient separation between RT027 and non-RT027 on the bench. BADGERS
is a good tool for exactly that, from the group whose activity models ADAPT
already uses here, published in Nature Biotechnology. The question was never
whether the tool is good.

**Why this entry exists at all.** D91 integrated BADGERS and listed its caveats
but never said whether to use it. A list of considerations is not a
recommendation, and leaving the decision implicit meant it got asked twice.

---

## D99 — The gut background, screened against 4,644 species instead of 66

**Where the UHGG belongs: module 08.** The exclusion base is 66 hand-picked
species and the assay runs on stool. The UHGG (Almeida et al. 2021,
doi:10.1038/s41587-020-0603-3) holds 204,938 non-redundant genomes from 4,644 gut
prokaryotes, and the decisive figure is that **over 70 % of those species have no
cultured representative** — they are in no curated list and still in the sample.
Module 08b repeats the screen against that catalogue.

**It applies module 08's criterion, and that was verified rather than claimed.**
Run against module 08's own exclusion base, module 08b reproduces its verdict on
**30 of 30 designs**, including all six risks, down to the species named.

**Four things had to match, and all four were wrong in the first version.**

1. **Group by contig, not by species.** Two primers on different contigs of one
   genome cannot give an amplicon.
2. **Pair forward with reverse.** The first version paired any two distinct
   primers, forward with forward included, which amplifies nothing.
3. **`-dust no -soft_masking false`**, as module 08 uses. At 28.9 % GC nearly
   every probe is low-complexity, and leaving the filter on makes BLAST mask part
   of the query and return a different mismatch count from the same data.
4. **Key designs by guide number as well as range.** One range can hold several
   guides with their own primers; keying by gene and range alone mixes primers
   from guides that never share a tube.

**And a column-name error that would have been invisible.** The first version
read `partidor_fw` and `partidor_rv`, which do not exist — module 07 writes
`primer_fw_T7` and `primer_rv`. With those names it would have found no primers at
all, so no spurious amplicon would ever be possible and every design would have
come back `ok`. A screen that cannot fail is worse than no screen.

**Where the time actually went, stated plainly.** Four of those fixes were made
while chasing a discrepancy that did not exist: module 08b kept reporting six
risks where the project machine's run of module 08 reported two, and the
comparison was invalid, because this container's `data/` is from an earlier run
with a different candidate set. Against the module 08 output that matches these
data, the six agree exactly. The fixes are all correct and all defensible — none
of them changed the verdict on this base. The right move was to diff the two
BLAST outputs directly, and it came four attempts late.

---

## D100 — Renamed to 08b, and a silent failure closed

**Renamed.** `41_uhgg_screen.py` is now `08b_uhgg_screen.py`. It is an extension
of the specificity screen, not a late addition, and the name should say so.

**Modules 08 and 09 do not need re-running.** Nothing between the project
machine's run and now touched either of them. The module 07 change was to how it
prints its table, not to the file it writes, so `oligos.tsv` is byte-identical and
everything downstream of it stands.

**UHGG v2 needs no code change.** The module reads whatever directory of FASTA it
is given, so the release only decides what gets downloaded.

**One silent failure closed before it could bite.** The metadata reader used to
fall back to an empty map when the column names were not the ones it expected.
An empty map raises nothing: every hit is then named by its genome identifier,
and since risk is grouped by species, grouping would silently become per-genome.
The criterion would change, nobody would see it, and the output would look
entirely reasonable. Column names have changed between UHGG releases, so this is
not a hypothetical. It now stops and prints the columns it did find.

**Verified after the rename**: 30 of 30 verdicts still match module 08 on its own
exclusion base, and the bad-metadata path was tested with a deliberately wrong
file.

---

## D101 — The UHGG module, written and deleted

**Deleted, and the user was right to propose it.** `08b_uhgg_screen.py` and
`docs/UHGG.md` are gone.

**The reason that settles it.** The README already carried this warning, written
in advance under D37 so it would not be found the hard way:

> UHGG contains *Clostridioides difficile*, split by GTDB into two clusters
> (MGYG000002369 and MGYG000002370). Used as-is, every guide in the panel would
> look non-specific because it would be hitting its own target. Both clusters have
> to be removed, not just the first.

**The module did not remove them.** It would have reported the entire panel as
non-specific against its own target — the exact clean, wrong answer D37 was
written to prevent. The module was verified against module 08's exclusion base,
which contains no *C. difficile*, so the check that mattered was never exercised.
The warning existed, in this repository, and the module was written without
reading it.

**The second reason, independent of the first.** Of the 23 species in
*C. difficile*'s own family with a complete or chromosome-level RefSeq genome,
**18 are already in the 66-species base**, and the three missing named ones are
`sp.` isolates not identified to species. There are no more close relatives to
add. And every risk module 08 has ever found — *Faecalimicrobium dakarense*,
*Romboutsia hominis*, *Peptacetobacter hiranonis* — is a close relative, not an
abundant commensal. The hand-picked base covers the direction the risk actually
comes from.

**What remains true about UHGG.** The roadmap entry stands: going from 66 species
to 4,644 would turn "does not cross-react with its relatives" into "does not
cross-react with the gut", and more than 70 % of those species cannot be cultured
and so appear in no curated list. It is still worth doing one day. It needs the
two *C. difficile* clusters excluded first, and this repository said so before the
attempt.

**What was found while looking, and is not yet acted on.** RefSeq holds **eight
`Clostridioides sp.` genomes** — isolates in the target genus not identified to
species, which is what the cryptic clades look like in an assembly database.
Module 33 stratified by identity but searched by species name, so these may never
have entered it. Whether the panel detects them is a question about the assay's
scope, not its specificity: D69 already records that the cryptic clades would need
a channel of their own. Left for the project to decide.

---

## D102 — The cryptic clades: the panel would call them non-toxigenic

**Measured, on the eight `Clostridioides` sp. assemblies in RefSeq.** These are
isolates in the target genus not identified to species, which is what the cryptic
clades look like in an assembly database. Module 33 stratified by identity but
searched by species name, so they had never entered the pipeline.

**What they carry**, by homology rather than exact match:

| | identity | coverage of the gene |
|---|---|---|
| *gluD* | 97.7-98.4 % | 100 % |
| *tcdB* | 88.3-90.7 % | 100 % in five of eight |
| *cdtB* | 83.2-83.5 % | 99-100 % |
| *tcdA* | 89 % | 88 % in one |

A *tcdB* at 88.6 % identity over 100 % of its length is a complete gene, not a
remnant.

**What the panel sees.** *gluD* matches exactly in six of the eight. **No toxin
site matches at all.** The *tcdB* site carries 3 to 6 mismatches, and they fall in
the HEPN switch and the central seed — the two regions Cas13a does not forgive
(Molina Vargas et al. 2024, doi:10.1093/nar/gkad1132; Leski et al. 2023, PMID
37081092). Mismatch tolerance does not rescue this.

**So the laboratory report would read: *gluD* positive, toxins negative = "C.
difficile, non-toxigenic".** The organism carries a complete *tcdB*. That is a
false negative with a clinical consequence, not a coverage gap.

**This does not contradict the design; it quantifies what D69 already said** — the
cryptic clades need a channel of their own, not a widened one. What is new is the
number: a widened *tcdB* guide cannot reach them, because the distance is 3-6
mismatches in exactly the positions that matter.

**A bug found in this module before it was published.** `best_match()` returns a
**1-based position**, and the first version used it as an index. Every mismatch
position was shifted by one nucleotide, which showed up as *gluD* reporting zero
mismatches and twelve mismatch positions in the same row. The contradiction was
visible in the output; the claim that mismatches fall in HEPN and the seed was
first made on those wrong positions. Corrected, re-measured, and the conclusion
holds — but it held by luck, not by rigour.

**Scope statement this earns the paper.** Not "the panel covers C. difficile", but
"the panel covers the *C. difficile* sensu stricto clades, and would classify an
isolate from the cryptic clades as non-toxigenic despite a complete tcdB at ~89 %
identity". That is a sentence worth having before the bench rather than after.

---

## D103 — Twelve species for the specimen, and the panel did not move

**The exclusion base goes from 66 to 78 species.** Not more relatives — D101
established there are none left with a genome — but organisms that share the
*specimen* and the *clinical presentation*.

**The *Klebsiella oxytoca* complex, five species.** It causes antibiotic-associated
haemorrhagic colitis: diarrhoea after antibiotics, the same presentation that
brings a patient to this test. It is the direct differential diagnosis of CDI, and
the base held *K. pneumoniae*, a different organism. It is also nine species
rather than one, and phenotypic tests cannot separate them (Yang et al. 2022,
doi:10.1128/CMR.00006-21). The five named ones with a complete RefSeq genome are
in; *K. spallanzanii* has none.

**Seven enteric pathogens** the reference syndromic panels look for in the same
stool and this base did not cover: *Shigella flexneri*, *S. sonnei*, *Yersinia
enterocolitica*, *Plesiomonas shigelloides*, *Vibrio parahaemolyticus*, *Aeromonas
caviae*, *A. hydrophila* (Suleiman et al. 2024,
doi:10.3390/microorganisms12112282). *Shigella* enters on its own account: the base
carried *E. coli* K-12, a laboratory commensal, not a pathotype.

**Result: the panel does not move.** 1,550,081 alignments against 1,471,359 — 78,722
more — and the six channels, their margins (8, 8, 4, 8, 5, 6) and the two risks are
identical. Neither risk is in the panel.

**One number changed in 46 designs.** *cdtB* rango 9: the nearest non-target goes
from 9 mismatches to **7**, so one of the twelve sits closer to that spacer than
anything in the old base. It stays `ok` and it is not in the panel, but it is the
only evidence the addition touched anything at all.

**This is the outcome that was predicted, and it is the useful one.** These
organisms are phylogenetically remote and the panel's only recorded risks are
close relatives. What the run buys is not a finding but a sentence: the screen now
covers the differential diagnosis and the syndromic panel's bacterial targets, and
the panel survives it unchanged.

**A cache that made the first attempt meaningless.** The first run reported 78
species in the config and screened against 66, because module 08 reuses a built
database unless `--rebuild` is passed. It printed `base de exclusión ya
construida: 66 especies`, which is honest, and the result was identical to the
previous run — which is exactly what a reader would expect to see if the addition
had genuinely changed nothing. Two ways of getting the same table, one of them
vacuous.

---

## D104 — The cocktail was never measured at RefSeq scale

**The defect.** `run_all.sh` ran module 17 before module 21. Module 17 knows how
to measure a cocktail — it has `con_coctel`, and `sondas_del_panel()` returns the
second guide under `sitios_coctel` — but on that pass the cocktail does not exist
yet, because module 21 is what creates it. So in a complete run, **the
RefSeq-scale coverage the report publishes has always been the first crRNA
alone**.

**What that hides, and where it matters.** On the project machine module 17
reported `sondas a medir: 6` and gave *tcdA* **89.69 %** — 2,488 of 2,774 genomes
that carry the gene. That is the lowest figure in the panel by a wide margin, and
it is exactly the channel whose cocktail guide was chosen with margin 8 and an
intact hairpin. Whether the pair recovers those 286 genomes is the question the
second guide exists to answer, and it had never been asked at this scale.

**The fix.** Module 17 runs twice, like module 09 and for the same reason: once
before the cocktail exists, once after. The order is now 17 → 09 → 21 → 09 → 17 →
09.

**A change in the panel on this run, and the filter that caused it.** The tcdC
channel moved from rango 2 to **rango 1**. Module 13 found that rango 2
**destroys the direct repeat hairpin — 0 % conserved — with 9 spacer bases paired
into the repeat**. Without that hairpin Cas13a does not recognise the crRNA at
all, so the guide would be inert whatever its coverage. The hairpin is a hard
filter (§3 of the design rules) and it did its job. Rango 1 keeps the hairpin at
100 % with zero crossings, at the cost of margin 5 instead of 6 and only 43 % of
the spacer left unpaired.

**Why this had not shown up before.** Module 13 runs after module 09's first
pass, so a step-by-step run that stops at 09 sees a panel chosen without the
hairpin check applied. The complete run has always applied it; the partial run
looked finished and was not.

---

## D105 — What the cocktail actually recovers, and a failure count without a diagnosis

**The cocktail measured at RefSeq scale for the first time** (D104 fixed the order
that prevented it). Against 3,207 genomes:

| Gene | gene present | first crRNA | with cocktail | gained |
|---|---|---|---|---|
| cdtA | 725 | 723 (99.72 %) | 723 | **+0** |
| cdtB | 730 | 727 (99.59 %) | 730 (100 %) | +3 |
| gluD | 3,205 | 3,204 (99.97 %) | — | no cocktail |
| **tcdA** | 2,774 | **2,488 (89.69 %)** | **2,488** | **+0** |
| tcdB | 2,779 | 2,741 (98.63 %) | 2,761 (99.35 %) | +20 |
| tcdC | 2,778 | 2,777 (99.96 %) | 2,778 (100 %) | +1 |

**The finding: the tcdA cocktail recovers nothing.** Not one genome of the 286
that carry the gene and are not detected — and tcdA is the panel's weakest channel
by a wide margin. The cdtA cocktail recovers nothing either.

**Why, structurally.** A cocktail shares the panel's primers, so the second crRNA
sits inside the same amplicon: at offsets of 2 to 91 nt from the first. For tcdA
that is 63 nt inside a 92 nt amplicon. Whatever breaks the first guide in those 286
genomes affects that window, so the second falls with it. A cocktail buys
redundancy against a guide failing *in the tube*; it does not buy coverage against
sequence the amplicon does not reach.

**That makes the per-channel cost explicit.** Two of the five cocktail oligos —
tcdA and cdtA — add no coverage at RefSeq scale. They may still be worth
synthesising for experimental redundancy, but that is now a stated trade-off
rather than an assumed benefit.

**And a failure count with no diagnosis.** `fallos.tsv` recorded `acc` and `gen`:
**which** design failed on **which** genome, and nothing else. An 89.69 % that
cannot be explained cannot be acted on. Module 17 now records, for every failure,
how many mismatches separate the site from what the genome carries, their
positions, and which regions they fall in — the HEPN switch at 5-8 and the central
seed at 9-16, where Cas13a does not forgive them (Leski et al. 2023, PMID
37081092; Molina Vargas et al. 2024, doi:10.1093/nar/gkad1132). This is what D81
established for the 329 design genomes and what was missing for the 3,207.

**Verified** on 60 genomes: the single failure reports `cdtB · 1 mismatch ·
position 16 · central seed`, which is the kind of line that turns a percentage
into a decision.

---

## D106 — The summary belongs in the module

**Change.** Module 17 now prints, per gene, the range and median of the mismatch
count across its failures, how many are two mismatches or fewer, and how many
touch the HEPN switch or the central seed.

**Why not a separate script.** Because an analysis you have to rewrite every time
you look is an analysis nobody looks at. The failure file gained its diagnostic
columns in D105 and the first instinct was to hand over a one-off script to read
them; that would have put the interpretation one step further away than the number
it interprets.

**What it makes visible.** A failure with one mismatch outside the critical
regions is probably still detected — Cas13a tolerates mismatches by position, not
by count — while a failure in the seed is a real loss. The same 89.69 % means two
very different things depending on which it is, and now the module says which.

**Verified** on 60 genomes: `cdtB: 1 fallos · desajustes 1-1, mediana 1 · 1 con 2
o menos · 1 tocan HEPN o la semilla`. One mismatch, in the seed: a real loss, and
now legible as one.

---

## D107 — The ranking's first criterion was never applied

**What §3 of the design rules declares.** Candidates are ranked by, in order:
coverage at RefSeq scale (module 17), specificity margin, direct repeat hairpin,
primer composition. Coverage at scale is **first**.

**What actually happened.** Module 17 measures the six panel probes by default.
It has a `--candidatos` flag — "medir todos los diseños del módulo 07, no solo el
panel, para ver si alguno cubre mejor a esta escala" — and **`run_all.sh` never
passed it**. So module 09 found a scale figure for the six already-chosen designs
and none for the other forty. Its `orden_de()` handles that correctly: when the
measure is missing for any candidate it sets `con_escala` false and falls back to
design-set coverage, deliberately scoring a missing measurement as -1 so that
absence of data is not rewarded over a measured value.

The code was right at every step. The pipeline simply never gave it the data its
first criterion needs. **The panel has been chosen by its second criterion all
along.**

**Why it matters here and not only in principle.** *tcdA* sits at 89.69 % at
RefSeq scale, the weakest channel by far, and D105 established that its 286
failures are real losses — 5 to 8 mismatches, every one of them in the HEPN switch
or the central seed, beyond what Cas13a forgives and beyond what the cocktail
rescues. There are nine other *tcdA* candidates and not one has been measured at
this scale. If any covers those 286, the channel goes from 89.69 % to something
near the rest of the panel, and the change costs one oligo swap rather than any
new design.

**Fixed.** `run_all.sh` passes `--candidatos` on module 17's first pass only. The
second pass measures the chosen panel with its cocktail, which is what it is for.

**Verified** on 40 genomes: the module reports `sondas a medir: 46` and gives
coverage per rank. Even in that small sample the elected `cdtA:r2` reads 92.31 %
where r1, r3 and r4 read 100 % — noise at that size, but the mechanism works.

**What I got wrong while finding this.** I first concluded the pipeline did not
use scale coverage for ranking at all, and said so. It does: `orden_de()` puts
`escala_tramo` first. The defect was one layer down, in which data the run
supplies. Reading the ranking function before announcing its absence would have
cost less than the correction did.

---

## D108 — Progress you can read, and a cache that does not exist

**Two things about module 17 under `--candidatos`.**

**The progress line.** It enumerated every probe, which is fine for six and
unreadable for forty-six — half a thousand characters per line. It now summarises:
how many designs are at 100 % and which is worst, which is what anyone watching
it run actually wants. Verified on 40 genomes: `28/46 diseños al 100 % · el peor:
tcdB:r2 27.5 %`.

**And a claim of mine that was simply false.** I told the user the genomes were
cached and the run would be quick. They are not: module 17 calls
`shutil.rmtree(tmp)` after every batch, deliberately, so that 3,207 genomes never
accumulate on disk. Every run re-downloads all of them. With `--candidatos` the
search work also multiplies by about eight, since each genome is scanned for 46
probes instead of 6. Fifteen minutes with no output is the first batch of 200
still running, not a hang — but it was presented as a quick re-run and it is not
one.

**Not changed: the deletion stays.** Keeping 3,207 assemblies would cost tens of
gigabytes for a measurement that runs rarely. The honest fix was to stop calling
it cached, and to make the waiting legible.

---

## D109 — The ranking applied, and the weakest channel gained ten points

**The panel changed.** With module 17 finally measuring all 46 candidates at
RefSeq scale, module 09 ranked them by its declared first criterion for the first
time (D107):

| Gene | before | after | gain |
|---|---|---|---|
| cdtA | r2, 99.72 % | **r1, 100.00 %** | +0.28 |
| cdtB | r2, 99.59 % | r2 | — |
| gluD | r2, 99.97 % | r2 | — |
| **tcdA** | **r4, 89.69 %** | **r3, 99.93 %** | **+10.24** |
| tcdB | r7, 98.63 % | r7 | — |
| tcdC | r1, 99.96 % | r1 | — |

**The *tcdA* channel goes from 89.69 % to 99.93 %.** That is 284 of the 3,207
RefSeq genomes recovered, and it costs a different oligo — not a redesign, not an
extra channel, not a cocktail. D105 had established those 286 failures were real
losses beyond Cas13a's tolerance and beyond what the cocktail rescues; they were
never unavoidable, only unmeasured.

**Two choices in that table are worth reading, because both show filters working
in order.**

*Why tcdA:r3 and not r1, which measures 99.96 %.* Coverage enters the ranking as a
half-point band: `round(pct * 2)`. Both land on 200, so they tie on the first
criterion and the second decides — specificity margin. The difference between
them is one genome in 2,774, which is not a distinguishable quantity, and the
banding exists so it is not treated as one.

*Why tcdB stays at r7, 98.63 %, when r9 measures 99.89 % and bands higher.*
Because module 13 found r9 deforms the direct repeat hairpin to 44 % with seven
spacer bases paired into the repeat. The hairpin is what the enzyme reads to load
the guide, so a guide that destroys it is inert whatever it covers. Criterion
three overrode criterion one, exactly as §3 says it should.

**What this says about the cocktail, in hindsight.** The *tcdA* cocktail was
chosen to rescue the 286 genomes its primary guide missed, and recovered none
(D105). The reason is now plain: the gap was not sequence variation the second
guide could reach from inside the same amplicon — it was the wrong amplicon.

**What is now stale.** The published panel in `docs/panel/` and the synthetic
templates in module 12 were built from the previous selection. Two channels moved,
so both need regenerating before anything is ordered.

---

## D110 — The panel regenerated, and what the new selection changed downstream

**The panel after the ranking was finally applied with its first criterion:**

| Gene | rank | design set | margin | RefSeq scale | cocktail |
|---|---|---|---|---|---|
| cdtA | **r1** | 110/111 | 8 | **100.00 %** | rescues the 1 |
| cdtB | r2 | 112/112 | 8 | 99.59 % | +3 |
| gluD | r2 | 329/329 | 4 | 99.97 % | none possible |
| **tcdA** | **r3** | 242/242 | 8 | **99.93 %** | — |
| tcdB | r7 | 271/274 | 5 | 98.63 % | reaches all 3 |
| tcdC | r1 | 269/269 | 5 | 99.96 % | — |

**The cdtA cocktail stopped being free.** Its primary guide now covers 110 of 111
design genomes rather than 111 — the ranking traded one genome in the design set
for 0.28 points at RefSeq scale, correctly, since scale is the first criterion —
and the second crRNA recovers exactly that genome, taking the pair to 111/111.
D105 had recorded the cdtA cocktail as adding nothing; with this selection it adds
the one thing its channel is missing.

**The tcdA amplicon moved to a different part of the gene entirely**, from
5888-5980 to 1327-1420, and its cocktail was re-chosen there with margin 9 and an
intact hairpin.

**All nine synthetic templates and the published panel were regenerated**, and the
orthogonality check still passes: no primer pair amplifies another template.

**What is measured and what is not.** The RefSeq-scale figures above come from the
`--candidatos` run, which measured the 46 designs **before** the panel changed.
They are correct for each guide on its own. What has not been measured is the new
panel *with its new cocktails* — that is module 17's second pass, and until it
runs, the pair coverage for cdtA and tcdA at RefSeq scale is unknown rather than
assumed.

---

## D111 — The panel measured with its cocktails: 331 failures became 45

**The closing figures**, module 17 second pass, 3,207 RefSeq genomes the design
never saw:

| Gene | first crRNA | with cocktail |
|---|---|---|
| cdtA | 100.00 % | 100.00 % |
| cdtB | 99.59 % | **100.00 %** |
| gluD | 99.97 % | no cocktail possible |
| tcdA | 99.93 % | **99.96 %** |
| tcdB | 98.63 % | **99.35 %** |
| tcdC | 99.96 % | 99.96 % |

**Failures went from 331 to 45.** That single number is what applying the
ranking's declared first criterion was worth (D107, D109).

**What the 45 are.** Thirty-eight belong to tcdB, at a median of one mismatch, and
up to 34 of those fall outside the HEPN switch and the central seed — Cas13a
tolerates mismatches by position, not by count, so those are likely detected
anyway. The other seven (cdtB 3, tcdA 2, gluD 1, tcdC 1) carry mismatches in the
regions that do not forgive them. **Roughly eleven genomes out of 3,207 are
genuinely beyond this panel**, and that figure is measured rather than estimated.

**The cocktail now earns its oligos in three channels**: cdtB to 100 %, tcdB from
98.63 to 99.35, cdtA rescuing the one genome its primary guide concedes. In tcdA
and tcdC it adds 0.03 and nothing respectively — redundancy in the tube, not
coverage, and now stated as such.

**Still carrying the old panel.** Every analysis module downstream of module 09 —
panel dimers (34), crRNA interference (35), mismatch tolerance (36), pseudogene
hits (39), transcript accessibility (40), spurious amplicons (18), clade coverage
(32), toxinotypes (33) — last ran against the previous selection. Two channels
moved and one amplicon moved to a different part of its gene, so none of their
numbers describe what would now be synthesised.

---

## D112 — Whether the oligos share a tube, and the homodimer that does not care

**The gap.** Module 34 evaluated every pair of the 24 panel oligos as if they all
shared one tube, following AOAC Appendix Q. But the config declares the readout,
the genes, the target time — and not whether the panel is **multiplexed**. Of the
276 pairs among 24 oligos, only **16 coexist** if each channel runs in its own
tube, plus the reporter, which goes in all of them. **Ninety-four percent of the
analysis depended on a protocol decision the project had never written down.**

**Added.** `proyecto.formato`, either `multiplex` or `singleplex`. Module 34 reads
it, records a `coexisten` column per pair, and excludes from its findings any hard
dimer between oligos that never meet. The default is `multiplex`, which is the
conservative reading: it over-analyses rather than under-analyses, and nothing in
the current output changes until someone states otherwise.

**The difference it makes, measured both ways on the current panel:** four
critical pairs under multiplex, **one** under singleplex, with three set aside as
between channels that never share a tube.

**And the one that survives either way.** `tcdC_rv1` against itself: a
**homodimer** at **-17.90 kcal/mol**, positions 16-31 of a 32 nt primer, reaching
the 3' end. That is the strongest interaction in the matrix by seven kcal/mol, it
is within a single channel, and no protocol choice makes it go away. Appendix Q is
blunt about why the 3' end matters: a two-base mismatch there will fail the PCR.
This is the finding of the new panel, and it belongs to the tcdC channel that the
re-ranking selected (D109).

**Not resolved here.** Whether that homodimer actually suppresses the tcdC channel
is a bench question — -17.90 kcal/mol is a strong prediction, not a measured
failure — but it is the one result from this module that should reach whoever
orders the oligos.

---

## D113 — A test that verified nothing, and only one full run found it

**What `run_all.sh 14` printed after the tests passed:**

```
el molde correcto no pasa: ['la huella del partidor rv no está completa']
```

**The bug.** `tests/prueba_negativa_12.py` split the primer field on `;`. The
separator is a **space**. For tcdB rango 7, whose reverse primer has two variants
because the site is polymorphic, `split(";")[0]` returned both concatenated — a 65
nt string present in no template — and it passed that string where the module
expects a list.

**Module 12 was right all along.** `verifica()` takes a list of variants and
requires that **some** variant be present, because a design may carry several
while the template is built from one strain that carries one of them. D38 wrote
that down and the code implements it. The template for POS_tcdB carries the
footprint of **rv2**; the test demanded rv1.

**The consequence was worse than a false alarm.** The test exists to confirm that
the verifier catches broken templates. Failing on its *first* step, it never
reached the negative cases — so for as long as designs have carried multiple
primer variants, **the check on the checker has been checking nothing**. Fixed,
it reports `4 de 4 moldes defectuosos detectados`.

**Why it took until now to surface.** The file is a script with a `main()`, not a
unittest case, so `unittest discover` never collected it; only `run_all.sh` runs
it, and this session had been running modules one at a time. The user's first
full-script invocation of the whole sequence is what printed it.

**So it now runs with the others.** `tests/test_negativa_12.py` carries the same
five checks as unittest cases, skipping cleanly without data like the panel
coherence tests. The suite goes from 39 to 44. The original script stays, since
`run_all.sh` calls it and it prints a readable report.

---

## D114 — The warning that never reached whoever orders the oligos

**What the panel's own module 13 says about the channels it selected:**

| Channel | verdict | why |
|---|---|---|
| cdtA r1 | **revisar** | 1 spacer base pairs into the repeat |
| cdtB r2 | ok | |
| gluD r2 | ok | |
| tcdA r3 | ok | |
| tcdB r7 | ok | |
| tcdC r1 | **revisar** | only 43 % of the spacer stays unpaired |

**Two of six channels carry a folding warning, and `docs/panel/oligos.tsv` — the
table used to order synthesis — had six columns and none of them said so.** The
alternatives catalogue carries an `a_tener_en_cuenta` column; the table of what
actually gets paid for did not. Added as `plegamiento`.

**The join was not where it looked.** `sintesis.tsv` carries gen, tipo, nombre,
secuencia, largo and quimica — **no rango**. Keying `(gen, rango)` against the
folding table returned empty for every row, and an empty column is worse than no
column because it reads as an answer. The link goes through the spacer instead:
crRNA → strip the direct repeat → module 07's design → module 13's verdict.

**Neither warning blocks anything**, and both are mild — one base and 43 % rather
than a deformed hairpin, which is the hard filter. They are worth knowing before
ordering, not after.

**And a mess of mine.** The unittest version of the template test (D113) opened
three files without closing them, so every `run_all.sh` run printed three
`ResourceWarning` blocks between the dots. The script version never did, because
it exits before the garbage collector notices. Fixed with `with`; the suite passes
under `-W error::ResourceWarning`.

---

## D115 — The 16S control re-measured, and a name that changed

**Module 15 was re-run on the current 16S control** and returned different
numbers from those recorded in D33. The earlier figures came from a catalogue
built on 2026-12-23, against a different control site; this run used the one
module 11 currently selects — position 609, present in 3,513 of 3,521 copies.

| Element | hits (partial) | exact species | old exact |
|---|---|---|---|
| crRNA site | 2,899 | **22** | 5 |
| Forward primer | 2,345 | **6** | 8,567 |
| Reverse primer | 16,507 | **544** | 7 |

**The third species changed**, from *Romboutsia hominis* to *Intestinibacter
bartlettii*. Both carry the site and both primers alongside *C. difficile*.

**The conclusion does not change, and it never depended on the name.** D23
withdrew the 16S control's species-confirmation claim because *some* human gut
inhabitant from *C. difficile*'s own family matches all three elements. *I.
bartlettii* was described from human faeces — the genus name says where it lives —
so the argument holds identically. What moved is a species name in two decision
entries, now corrected, along with the figures.

**One number is worth noting.** Species one mismatch from the crRNA site went from
17 to **303**. For a control that no longer claims species identity that changes
nothing, but it is a large enough shift to record rather than leave implicit.

**Why the stale numbers survived this long.** They were measured once, written
down correctly, and never re-measured, because module 15 only runs inside
`run_all.sh` — the same reason D113's broken test went unnoticed. Running the
pipeline a module at a time is what surfaced both.

---

## D116 — Dead code, and the 57 findings that are not

**Removed, because it is genuinely dead.** `verifica()` in module 12 took a
`nombre` parameter that nothing in its body ever read; three call sites passed
`gen`, `"RT027"` and `"control_16S"` into it, and both test files passed strings
too. Gone, with all five call sites updated.

**Fixed, because it is where the defect shows.** Three more unclosed files in
`tests/prueba_negativa_12.py`, the same class of problem as D114. In `tests/`
that matters: unittest collects objects mid-run and Python warns on every file
left open, which is what filled `run_all.sh` output with `ResourceWarning`.

**Not fixed, and the reason is the point.** Ruff reports **57** `SIM115` findings
— `open()` without a context manager — across the workflow modules. They are not
dead code and they are not a defect: in a script that reads a file and exits,
the interpreter closes it, and nothing in this pipeline holds one open long
enough to matter. Rewriting 57 call sites would be a large diff with no measured
benefit, in a project that has spent this session removing claims that were not
measured. The three in `tests/` were different because the warning was visible in
the output.

**Also left alone:** four implicit returns in modules 04, 05 and 06, which are
`main()` functions whose fall-through is the success path, and a handful of SIM
suggestions about collapsible ifs and needless bools. None changes behaviour and
none is wrong as written.

**Verified after the removal:** ruff clean on F, E9 and ARG001; 44 tests pass
under `-W error::ResourceWarning`; the negative template script reports 4 of 4
defects caught; module 12 runs and writes its templates.

---

## D117 — The environment declared the tool and not the one the code imports

**The gap.** `env/sherlock.yml` listed `primer3`, which is the **executable**.
Module 18 imports `primer3`, the **Python binding**, which conda packages as
`primer3-py`. Different packages. So module 18 printed `primer3-py no está
instalado: se omite el análisis de dímeros` and skipped that section — honestly,
but every run, on any machine built from this file.

**It went unnoticed here because this container happens to carry primer3-py
2.4.0**, pulled in by something else. The module never skipped anything in my
copy, so the message only appeared on the machine that built its environment from
the file as written. Added `primer3-py`, verified to resolve with conda 26.10 and
libmamba.

**What the restored analysis found, and why it matters.** It converges with
module 34 on the same oligo, by a completely different method:

| | method | worst pair | ΔG |
|---|---|---|---|
| module 34 | ViennaRNA, DNA parameters | tcdC_rv1 + tcdC_rv1 | **-17.90** |
| module 18 | primer3-py | tcdC_rv1 / tcdC_rv1 | **-13.32** |

Two independent thermodynamic implementations rank the same homodimer first. D112
flagged it from ViennaRNA alone; it is not an artefact of that tool's parameters.

**And one the other module did not surface:** `gluD_fw1` against itself at **-10.24
kcal/mol**, Tm 33.4 °C. Module 34 ranked it below its threshold; primer3 puts it
second. That is what a second method is for.

**Neither is a hard failure.** As the module says, there is no validated ΔG
threshold for RPA, so nothing is discarded on this basis. But two oligos of the
thirteen now carry a self-dimer that two methods agree on, and that belongs in the
synthesis conversation.

---

## D118 — Two classes of file in one folder, and the paralogue that was not

**What module 19 reported:**

```
genes con secuencia de referencia: cdtA, cdtA.rechazados, cdtB, cdtR,
  cdtR.rechazados, gluD, tcdA, tcdB, tcdB.rechazados, tcdC, tcdE, ...

Pares de genes blanco emparentados entre sí (identidad >= 70 % sobre >= 100 nt):
  cdtA / cdtA.rechazados      93.7%       541       38.9%
```

**That is not a paralogue.** It is *cdtA* against its own rejected sequences,
which D95 added to `03_cds/` as `<gene>.rechazados.fasta`. Any module globbing
`03_cds/*.fasta` picked them up as genes. Module 19 reported a 93.7 % relative of
*cdtA* inside the genome; module 21 measured the cocktail's orthogonality against
`cdtA.rechazados` and `cdtR.rechazados` as if they were channels.

**The defect was mine and it was not in those modules.** They read every FASTA in
the gene directory, which is correct behaviour for a directory that holds genes. I
put a second class of file in it. Fixed at the cause: module 03 now writes to
`03_cds/rechazados/`, module 39 reads from there, and the globbing modules need no
change.

**The first fix was incomplete, and the verification is why.** Module 03 wrote the
new files to `rechazados/` but left the old `*.rechazados.fasta` where they were,
so on a machine that had already run the pipeline module 19 kept reporting the
same false paralogue. I had deleted them by hand before verifying, which tested
the case that does not occur: a fresh install. Module 03 now removes them.

**Verified after the move.** Module 19 lists ten genes instead of fifteen and
reports *"ningún par de genes blanco alcanza el 70 % de identidad"* — the false
paralogue is gone. Module 21's orthogonality now names only real channels: cdtB,
tcdB, tcdA, gluD. Module 39 still finds the rejected sequences and still reports
0 of 14 for cdtA.

**What it cost while it lasted.** Two modules printed a finding that was an
artefact of file placement, and one of them — the paralogue check — exists
precisely to catch a crRNA recognising something other than its gene. A check
that reports a fake hit is worse than one that reports nothing, because it gets
believed.

---

## D119 — A manifest for archiving that omitted the tool that does the designing

**What module 20 printed on the project machine:**

```
adapt           no instalado  (entorno aparte)
```

**ADAPT is what chooses the guides.** A provenance manifest whose closing line is
*"para archivar el diseño: este fichero, la lista de accesiones y el commit que
nombra"* and which does not record ADAPT's version does not do what it says.

**The cause was a hardcoded path from this container.** It looked for the
interpreter at `/opt/mm/envs/adapt/bin/python` only — my environment. On the
project machine ADAPT lives under `~/miniconda3`, which is where module 06 already
knows to look for `design.py`. The detection logic existed one module away and
this one did not use it.

**Fixed two ways.** It now checks the four usual prefixes and falls back to the
`design.py` on `PATH`; and when the environment genuinely is not present, it reads
the pinned version from `env/adapt.yml` and says so: `1.6.0 (segun env/adapt.yml,
no comprobado)`. Asking the package is better evidence than reading the file that
pins it, but reading that file is much better than recording nothing.

**Verified both branches**: with the environment present it reports `v1.6.0`; the
fallback path yields `1.6.0 (segun env/adapt.yml, no comprobado)`.

**Noted but not changed.** The manifest also reports `código: f6b693837c7f (con
cambios sin confirmar)`. That is correct and it is the right thing to print, but a
manifest naming a commit plus uncommitted changes does not identify a
reproducible state. Whatever is archived should be archived from a clean tree.

---

## D120 — A test run overwrote the real measurement, and changed the panel

While checking module 17 I ran it with `--limite 40` and `--limite 60`. Each run
wrote its coverage into `cobertura.tsv`, replacing the full 3,207-genome
measurement with figures from 13 to 20 genomes. Nothing warned: the file keeps
previous keys and overwrites the ones each run measured (D48), which is right for
a partial *panel* and wrong for a partial *sample*, since a run over 20 genomes
measures every key.

**The consequence was worse than a wrong report.** With every tranche reading
100 % off a 20-genome sample, criterion #1 ties and the selection falls elsewhere:
*cdtB* moved from r2 to r8. A corrupted `cobertura.tsv` **changes which oligos get
ordered**. I first described the damage as confined to reports; it was not.

**Fixed.** With `--limite` the module measures, prints, and does not write the
file, saying so. Verified by md5: byte-identical before and after a `--limite 20`
run. The project machine was unaffected — its runs were complete.

---

## D121 — Two more figures written into the report generator

Same shape as D73, found by grepping module 27 for literal numbers after the panel
changed:

1. *"20 genomes of 2,720"* for the *tcdB* cocktail. The +20 is right; **2,720 is
   not a figure this pipeline produces** — *tcdB* has 2,779 genomes carrying the
   gene at RefSeq scale.
2. *"in 1 of 111 and 3 of 274 isolates"*. Correct for the current panel, but
   **false for the panel in place when I read them**, where cdtA r2 covered 111 of
   111. A sentence that was false and became true by coincidence is not a
   measurement.

Both now read from the data: the cocktail gain from `cobertura.tsv`, the haplotype
counts from `oligos.tsv` joined through the spacer, as D114 needed. The report now
reads *"4 of the 6 chosen sites have a single haplotype … The others vary, in 3 of
274 and 1 of 111 isolates"*, computed rather than typed.

**A mistake of mine in the fix:** the first version emitted Spanish inside an
English report, because I wrote it in the language of the code comments rather
than the language of the output. Corrected.

---

## D122 — The homopolymer warning never looked at the spacer

Module 30 reported `cdtB r2: 6 bases (en el panel)` while the published
alternatives table said of that same design only *"1 primer(s) with low GC"*. The
reason: `homopolimero_max` was computed over `todos_primers` alone. **The spacer
— the oligo that carries the modified chemistry and costs most to resynthesise —
was never measured.**

Seven designs carry one: four of five bases, three of six.

**The panel does not change on this account.** ADAPT does not penalise it (3.5027
for r2 against 3.5214 for r1), and a PubMed search found no evidence that a
homopolymer in the spacer reduces Cas13a activity. The known risk is polymerase
slippage during oligo synthesis, which belongs to whoever places the order — so
it belongs in the table, which is what was missing. The warning now distinguishes
`homopolymer of N in a primer` from `homopolymer of N in the spacer`, and
`homopolimero_spacer` stays out of the ranking key.

**Also corrected here:** I claimed cdtB r1 was "better on everything measured".
It is not. Its RefSeq coverage is 96.20 % against r2's 99.58 %, and that is the
criterion that decides. Module 30 does not measure coverage, so I had compared on
half the information.

---

## D123 — Generated reports under version control broke `git pull` every round

Running `git pull` on the project machine failed:

```
error: Los cambios locales de los siguientes archivos serán sobrescritos al fusionar:
	docs/reports/design_report.md
	docs/reports/full_report.md
	docs/reports/validation_report.md
```

Those three files are generated — by modules 09, 22 and 27 — **and versioned**, so
each machine's run marks them modified and the next pull refuses. With work moving
between two machines this happens on every round, for a change that is often not a
change at all.

**Fixed where it can be.** `escribir_si_cambia` in `common.py` compares the new
text with what is on disk and writes only on difference. Verified: a second
consecutive run of module 27 leaves the file's mtime untouched. The reports stay
versioned on purpose — they are meant to be read on GitHub without running the
pipeline (D40) — but regenerating them no longer dirties the tree for nothing.

**Not fixed, and worth a decision.** `docs/figures/` holds eighteen versioned PNG
and PDF files. Matplotlib embeds a creation timestamp, so every run of module 25
rewrites all eighteen with different bytes even when the plots are identical.
Content comparison cannot help there. Either those binaries leave version control,
or every figure run keeps producing a dirty tree. That is a call about what the
repository is for, not a defect to patch quietly.

---

## D124 — Asking for module 09 ran it three times

On the project machine `bash run_all.sh 07 09` printed the module 09 block three
times over, writing the same six-channel panel each time.

**The repetition is deliberate in a full run.** Module 09 appears three times in
`MODULOS` and module 17 twice, because each pass sees data the previous one did
not: 09 picks the panel, 17 measures it at RefSeq scale, 21 builds the cocktails,
09 integrates them. That is a fixed-point iteration written out by hand.

**It is noise when specific modules are asked for.** Those intermediate results are
already on disk, so the second and third passes recompute an identical answer. Now
a request for specific modules keeps each one once, at its last position — the one
that sees the most complete inputs. Verified: `run_all.sh 09` runs one pass,
`run_all.sh 07 09` keeps the order, and a full run still has 38 passes with 09
three times and 17 twice.

**Still not fixed**, and noted here so it is not forgotten: `bash run_all.sh 17`
passes `--candidatos` because `hecho_17` starts empty on each invocation (D113).
Deduplication does not touch that.

**What the panel run confirmed.** The six channels came out unchanged — cdtA r1,
cdtB r2, gluD r2, tcdA r3, tcdB r7, tcdC r1 — which means the project machine's
`cobertura.tsv` is intact and the *cdtB* r2→r8 move I saw here was entirely an
artefact of the file I had corrupted (D120). The new warning reaches the published
table: seven designs carry a spacer homopolymer, four of five bases and three of
six.

---

## D125 — Module 32 contradicted itself in consecutive lines

What it printed on the project machine:

```
  peor cobertura de un clado: cdtA en ausente, 75.00 %
  ningún clado por debajo del 95 %: el panel no está afinado sobre un linaje
```

Both lines cannot be true. The cause: the warning list excluded `clado != "ausente"`
and the minimum did not, so the same stratum was simultaneously the worst clade and
not a clade at all.

**And the 75 % was three genomes out of four.** A percentage over four samples
cannot tell a design failure from one unusual isolate, and printing it as
`75.00 %` gave two decimal places of authority to a single genome.

**Fixed.** `ausente` is excluded from both counts, the line now carries the raw
counts — `tcdB en divergente, 96.72 % (59/61)` — and any stratum with fewer than
ten genomes is flagged where it is read rather than in a footnote.

**What module 33 found, which is real.** *tcdB* in the divergent stratum (85-95 %
gene identity) reaches 92.0 %: four of fifty NCBI sequences carry no site the panel
can see. That is the same population as the cryptic clades of D102, measured from a
different angle — independent sequences from NCBI rather than assemblies — and it
agrees with them. Those four are not a defect to patch; they are the known limit of
a panel built on conserved sites, and they belong in whatever the assay claims.

---

## D126 — Thirty-six critical dimers, eleven of them the T7 promoter

Module 34 reported 36 critical pairs on the project machine, led by
`gluD_fw1 + gluD_fw1` at -27.60 kcal/mol. The six forward primers share their
first 28 nucleotides — `AATTCTAATACGACTCACTATAGGGTCCA`, the T7 promoter the
protocol requires — so **any pair of them hybridises by construction, not by
design**. Eleven of the 36 are fw+fw pairs; 3 are rv+rv, which carry no promoter
and are real; 22 are mixed.

**Why this mattered.** A list of 36 criticals with no way to tell which are
inevitable is a list nobody can act on. The eleven cannot be fixed by choosing
different primers: every forward primer in an RT-RPA assay carries T7. They are a
property of the format, and the only decisions available are to accept them or to
change the format — for instance by moving T7 to the reverse primer, or by
splitting the reaction.

**Fixed.** A new column, `apareamiento_en_el_T7`, marks pairs whose duplex falls
entirely inside the promoter on both sides; those stop counting as findings. The
test is strict: if the pairing extends past the promoter it is not marked, so a
primer that dimerises through its own sequence as well is still reported.

**What I cannot tell you from here.** This container's `sintesis.tsv` still holds
the wrong panel, from when module 09 ran against the `cobertura.tsv` I had
corrupted (D120). Its oligos are not the project's, and neither are its energies —
`tcdC_rv1` reads -17.90 here against -24.60 there. The filter drops 36 criticals to
2 in this copy, but that number belongs to the wrong panel and should not be
quoted. The real count has to come from a run on the project machine.

---

## D127 — The dimer module was using RNA parameters for DNA oligos

The project machine reported `gluD_fw1 + gluD_fw1` at **-27.60 kcal/mol** and 36
critical pairs. This container reported -17.90 and 2. Same panel, same module,
same ViennaRNA version.

**The cause was one hardcoded path:**

```python
PAR_DNA = Path("/opt/mm/envs/sherlock/share/ViennaRNA/dna_mathews2004.par")
```

That is this container. Anywhere else the file is absent, `is_file()` returns
false, and RNAduplex runs **with RNA parameters on DNA oligos, silently**. DNA-RNA
hybrids were already flagged as unreliable; DNA-DNA pairs were computed with the
wrong thermodynamic table and presented as fact. Energies come out close to twice
as negative, which is why a module that decides whether 25 oligos can share a tube
produced a list nobody could act on.

**Fixed two ways.** The table is now looked for beside the `RNAduplex` actually on
`PATH` — which is what matters — then under `CONDA_PREFIX` and the usual prefixes.
And when it is not found the module says so at the top of its output, in the place
where the numbers are read, rather than carrying on in silence. The run now prints
`tabla de ADN: <path>` so it is on the record which table produced the figures.

**This is the third hardcoded `/opt/mm` path** after D119, and the first where the
consequence was wrong numbers rather than a missing label. Both earlier ones were
cosmetic; this one changed every energy in the file.

**And the fix in D126 did nothing.** `apareamiento_en_el_T7` marked no pair at all,
because the duplex of two forward primers spans positions 4-61 — the whole oligo,
not just the promoter — so the strict test correctly declined to mark it. The
column stays as information, but it did not reduce the 36 by one, and I reported it
as a fix before the project machine had run it.

---

## D128 — One crRNA dimerises with everything, and the module listed pairs instead

With the DNA table in place (D127) module 34 dropped from 36 critical pairs to
four, and `tcdC_rv1 + tcdC_rv1` at -17.90 kcal/mol matches what module 18 found
independently with primer3 at -13.32. Two programs, two parameter sets, the same
oligo in front.

Module 35 then showed 19 crRNA pairs at 1 % dimer or more, and the eight worst all
contained `tcdC_crRNA_b`, between 24.8 % and 27.4 %, paired with every other crRNA
in the panel. **That is one oligo, not nineteen pairings**, and a list of pairs is
the wrong shape for it: replacing one oligo removes most of the list at once.

**Checked first whether it was the shared repeat.** All eleven crRNA carry the same
36-nt direct repeat, so the obvious suspicion is that the repeat does the pairing
and the spacer is innocent. Measured on the panel's own sequences:

| | dG |
|---|---|
| full crRNA | -22.90 |
| spacers alone | -9.00 |
| repeat against repeat | -16.00 |

The repeat contributes most of the energy, but **on its own it does not dimerise**
at 45 nM — the module measures 0.000 % for it. The spacer's -9.00 is what pushes
the equilibrium over the threshold. So the finding is real and depends on which
spacer was chosen: a different one would avoid it. My first guess, that this was a
repeat artefact like the T7 in the primers, was wrong, and the measurement is what
settled it.

**Fixed.** Module 35 now counts how often each oligo appears among the high pairs
and names the repeat offenders, with a direct recommendation when one accounts for
half the list or more.

---

## D129 — Naming one offender when there were two

The D128 message read `tcdA_crRNA_b dimeriza con casi todo lo demás`, picking
whichever name the counter returned first. But **two oligos tie at 10 of 19**:
`tcdA_crRNA_b` and `tcdC_crRNA_b`. Recommending one of them would have meant
reordering a single oligo and finding the problem still there.

**Fixed, and made quantitative.** The module now names every oligo at the top
count and says how many pairs go away if they are replaced:

```
-> tcdA_crRNA_b y tcdC_crRNA_b dimerizan con casi todo lo demás
   quitando los dos se van 19 de los 19 pares
```

**All nineteen involve one of those two.** Replacing both leaves the crRNA set
clean at assay concentration. That is the whole finding, and it is about two
cocktail crRNA — not the six primary channels, which are unaffected.

**What this means for ordering.** The six primary channels can be synthesised as
they stand. The cocktails can wait for a second batch, once the bench says whether
they are needed at all, and two of them should be redesigned before that batch
regardless.

---

## D130 — The AllTheBacteria figures were not comparable with module 17's

A 500-sample probe of module 38 returned:

```
cdtA   164/500   32.80 %
cdtB   454/500   90.80 %
gluD   500/500  100.00 %
tcdA   419/500   83.80 %
tcdB   417/500   83.40 %
tcdC   419/500   83.80 %
```

Read beside module 17's 99.93 % for *tcdA*, those look like a collapse. They are
not. **Module 38 divided by every genome measured; module 17 divides by the genomes
that carry the gene.** The three PaLoc channels landing within 0.4 points of each
other, and *gluD* at 100 %, say what is going on: around a sixth of the samples are
non-toxigenic strains with no PaLoc at all, and *cdtA*'s 32.80 % is the known
prevalence of the CDT locus, not a design failure.

AllTheBacteria includes clinical isolates that were never deposited as assemblies,
so it is the more representative set — and the one whose number would end up being
quoted. Reporting it on a different denominator than module 17 invited exactly the
wrong reading.

**Fixed.** The module now counts, per channel, how many genomes carry any of the
three footprints at all, and reports coverage both ways:

```
canal          del total   entre los que lo llevan   portadores
cdtA            91.67 %      100.00 %            22/24
gluD           100.00 %      100.00 %            24/24
```

**Two mistakes of mine inside the fix**, both caught by running it: counting only
`any(hay)` ignored the cocktail branch, which sets `ok` without touching `hay`, and
produced `cdtB 104.55 %` — more detections than carriers. And I left the old
per-channel log line in place, so every channel printed twice. The figures above
are from 24 samples and prove the method, not the panel.

---

## D131 — cdtB comes out 2.8 times more frequent than cdtA, and it should not

The full AllTheBacteria run, 23,544 genomes:

```
canal          del total   entre los que lo llevan   portadores
cdtA            30.09 %      100.00 %          7084/23544
cdtB            83.93 %      100.00 %         19760/23544
gluD            99.92 %       99.92 %         23544/23544
tcdA            92.16 %      100.00 %         21699/23544
tcdB            91.68 %       99.41 %         21715/23544
tcdC            92.28 %       99.77 %         21778/23544
```

**The headline result is strong**: among genomes that carry the gene, the panel
finds it in 99.41 % to 100 % of cases, measured over 23,544 assemblies including
clinical isolates never deposited as assemblies. The three PaLoc channels agree
within 79 genomes of each other, as genes of one locus should.

**But cdtA and cdtB share a locus too, and they do not agree.** The gap is 12,676
genomes. And the pipeline contradicts itself: in the 329-genome design set, module
03 finds cdtA in 111 assemblies and cdtB in 112 — effectively identical. At
AllTheBacteria scale cdtB comes out 2.8 times more frequent. Both numbers cannot
describe the same biology.

**Two explanations, and I cannot separate them from here.** Either the cdtB
amplicon falls in a region present in most strains rather than one specific to the
CDT locus — in which case **that channel does not report binary toxin**, which is
what it exists to do — or module 38 is miscounting for cdtB alone. `busca()` is an
exact match over 32-nt footprints, so chance hits are not the explanation.

**What this means for the order.** The cdtB oligos should not be synthesised until
this is settled. Everything else in the panel is corroborated by two independent
measurements; this channel is contradicted by two.

**The check to run.** Pull a handful of AllTheBacteria assemblies that carry the
cdtB footprints but not cdtA's, and locate where the amplicon lands — inside a CDT
locus or somewhere else. That needs the assemblies on disk, which neither module
keeps, so it is a deliberate piece of work rather than a rerun.

---

## D132 — The cdtB cocktail crRNA targets something in 81 % of strains

Resolved, and it is not module 38's arithmetic. Over 700 randomly sampled
AllTheBacteria assemblies (seed 20261229, HQ only):

```
cdtA sitio primario       207/699   29.6 %
cdtA partidor fw          207/699   29.6 %
cdtA sitio coctel 1       207/699   29.6 %
cdtB sitio primario       207/699   29.6 %
cdtB partidor fw          206/699   29.5 %
cdtB sitio coctel 1       570/699   81.5 %
```

Everything belonging to the CDT locus sits at 29.6 %, which matches module 38's
30.09 % for *cdtA* and the published prevalence of binary toxin. **The cocktail
crRNA site for cdtB sits at 81.5 %**: 363 of those genomes carry that site with no
CDT locus at all. It has a homologue elsewhere in the genome.

Module 38 accepts a hit when *any* cocktail site matches, so that one oligo pulled
cdtB from 30 % to 83.93 %. The module was right to report what it found; the oligo
is what is wrong.

**That oligo is on the synthesis list.** If ordered, it would give signal in four of
five *C. difficile* strains whether or not they carry binary toxin — in a channel
whose whole purpose is to report binary toxin.

**The structural gap this exposes.** No module checks the chosen sites against the
rest of *C. difficile*'s own genome. Module 08 compares against other species;
module 19 compares the crRNA against the other target genes, and found a minimum of
7 mismatches there. Neither looks for a paralogue of a site somewhere else in the
same chromosome. The panel's primary channels happen to be clean — all six sit at
the prevalence of their own locus — but nothing in the pipeline was checking.

**What to do.** The cdtB cocktail crRNA comes out of the order. The primary cdtB
channel stays: its site and both primers track the CDT locus exactly. And the
pipeline needs a check that blasts every chosen site against complete *C. difficile*
assemblies, not only against the target genes.

**How this was found.** Not by the specificity modules but by an inconsistency
between two of the pipeline's own measurements — module 03 putting cdtA and cdtB at
111 and 112 of 329, module 38 putting them at 30 % and 84 % of 23,544. Numbers that
disagree are worth more than numbers that look right.

---

## D133 — Module 41: does any probe appear in more genomes than its own gene?

The gap D132 exposed now has a check. The criterion is the one that exposed it: a
probe belonging to a gene cannot be in more genomes than the gene. Gene presence is
measured with its two 32-nt primers, which flank the amplicon and so do not depend
on the site being judged.

On 128 assemblies, which takes minutes:

```
  sonda                 clase               en genomas   su gen   exceso
  cdtA sitio            sitio del crRNA      28.91 %   28.91 %   +0.00 pp
  cdtB sitio            sitio del crRNA      28.91 %   28.91 %   +0.00 pp
  cdtB cóctel 1         sitio del cóctel     79.69 %   28.91 %  +50.78 pp  <-
  gluD sitio            sitio del crRNA     100.00 %  100.00 %   +0.00 pp
  tcdB sitio            sitio del crRNA      85.94 %   88.28 %   -2.34 pp
```

Every other probe tracks its gene to the hundredth of a point. The one bad oligo
shows at +50.78 pp on a sample small enough to run while waiting.

**Why a shortfall is not an alarm.** `tcdB sitio` reads -2.34 pp, because exact
matching against fragmented assemblies loses sites at contig boundaries. That
lowers a count, never raises it, so it cannot produce a false positive here: the
check looks for an excess.

**Where it belongs.** It downloads, so like modules 29, 30, 31, 37 and 38 it runs
directly rather than from `run_all.sh`, and the script's error message now lists it
with the others. It should run before any synthesis order, on whatever sample size
the time allows — 128 is enough to catch an oligo like this one, 700 to put a
number on it.

---

## D134 — The cdtB cocktail site sits in the truncated CdtLoc remnant

Confirmed on the project machine with its own panel — *cdtB* r2 there, r8 here,
different amplicons, **same result**: `cdtB cóctel 1` at 82.67 % against 27.67 %
for the gene, +55.00 pp. Not an accident of which rank was chosen.

**The site does belong to cdtB.** It is present in all 112 cdtB CDS of the design
set, and in none of the other nine target genes. Module 21 did not pick a wrong
sequence.

**Located in C. difficile 630, which is CDT-negative:**

```
3,012,145-3,012,891  cdtR          747 nt   the CDT locus regulator
3,013,280-3,013,805  unnamed       526 nt
3,013,798-3,015,364  unnamed     1,567 nt   <- the cocktail site is here
3,016,016-3,017,017  trpS        1,002 nt   outside the locus
```

The cdtB primary site is absent from that genome, correctly, because 630 has no CDT
locus. The cocktail site is there once, inside an unnamed 1,567-nt CDS on the same
strand immediately downstream of `cdtR`. Intact cdtB is 2,634 nt. **That CDS is the
truncated CdtLoc remnant** — what survives of the locus in strains that lost binary
toxin. The site is in a region conserved between the functional gene and its
remnant, which is why it reads 82.67 % where the locus reads 27.67 %.

**The clinical consequence.** That crRNA would fire on strains carrying only the
remnant, reporting binary toxin in isolates that cannot produce it. For a channel
whose purpose is to call binary toxin, that is a false positive by construction, in
the majority of *C. difficile*.

**Why nothing caught it earlier.** Module 08 compares against other species. Module
19 compares against the other nine target genes — and `cdtR` is one of them, but the
site is not in cdtR, it is in the unnamed CDS next door. Only a check against whole
assemblies could see it, which is module 41 (D133).

**Settled, then.** The cdtB cocktail crRNA does not get synthesised. The primary
cdtB channel does: its site is absent from 630 and tracks the locus exactly, which
is the behaviour the channel needs.

---

## D135 — Reading the GenBank files, which says it outright

Fausto Cabezas-Mera asked why not use the `.gbff`/`.gbk` files. It is the better
method and it changed the pipeline.

I had located the cdtB cocktail site by pulling a FASTA, finding the coordinate,
then crossing it against a GFF and inferring from lengths and position that the CDS
next to `cdtR` was a remnant. The GenBank record states it:

```
gene  3013798-3015364
  /locus_tag = CD630_RS19900
  /pseudo
CDS   3013798-3015364
  /product = iota toxin protein Ib
  /note = frameshifted; internal stop; incomplete; missing N-terminus
  /pseudo
```

Sequence and annotation in one file, with `/pseudo`, `/product` and `/note`. No
coordinate crossing and no inference.

**What this exposed about module 39.** That module exists for exactly this question
— *"si un sitio del panel sobrevive en un gen roto, el ensayo miente"* — and cites
Carter et al. 2007 on CdtLoc pseudogenes. But it searches what module 03 discarded,
which is sequences the annotation called by the target gene's name. This pseudogene
is annotated `/product = iota toxin protein Ib`, not cdtB, so module 03 never
extracts it and module 39 cannot see it. The right intent with the wrong input.

**Module 42.** Downloads GBFF for a sample of the set and checks every panel probe
against the CDS marked `/pseudo`. On 12 assemblies it found 497 annotated
pseudogenes and 17 hits, including *tcdA* in a `TcdA/TcdB pore-forming
domain-containing protein` marked `frameshifted; internal stop`, and *tcdC* in a
`toxin regulator` marked `internal stop`.

**It separates two things that need separating.** A probe inside a pseudogene when
the gene is also present intact in that genome means the probe is matching
something that is not its gene — serious. A probe inside a pseudogene that is the
gene, broken in that strain, is not fixable by changing the probe: no DNA assay
tells an intact gene from one with an internal stop codon using 28 nt. That belongs
in what the laboratory report claims — the gene, not the protein.

**Two mistakes of mine, both caught by running it.** Classifying by comparing the
gene name against `/product` failed, because NCBI calls cdtB "iota toxin protein
Ib"; it now tests whether the probe itself is also in an intact CDS of the same
genome. And some `datasets` GBFF records carry annotation without sequence, which
raised `UndefinedSequenceError`; those are counted and skipped.

**The two modules are complementary, and module 42 says so.** It reads one genome
at a time, so it cannot see that a probe is in more strains than its gene — the cdtB
cocktail shows here as "the gene, broken in this strain", which is correct for that
assembly, and only module 41 shows it at +55 pp across a sample.

---

## D136 — tcdC is annotated as a pseudogene in 58 % of strains

Module 42 on 24 assemblies of the design set, 1,276 annotated pseudogenes:

```
  con qué frecuencia aparece roto el gen de cada canal:
    cdtB     5/24 ensamblados   20.8 %
    tcdA     3/24 ensamblados   12.5 %
    tcdC    14/24 ensamblados   58.3 %
```

The list of individual hits was the wrong output; this rate is the one that matters,
because it is what a positive on that channel **cannot** claim.

**tcdC is the striking one, and it is not a surprise.** Deletions and premature stop
codons in `tcdC` are the classic marker of the hypervirulent lineages, RT027 among
them. NCBI annotates those as `/pseudo` with `/note = internal stop`. So a tcdC
positive from this assay reports the gene or its remnant, not a functional
anti-sigma factor — in most strains there is no functional protein to report.

**This does not break the tcdC channel**, because the project does not use tcdC to
report a working regulator: it uses a synthetic-mismatch crRNA to tell RT027 apart
(D09, D10), and RT027's tcdC being altered is the point. But it does set what the
laboratory report may say, and it raises a question worth answering before the
bench: the RT027 discriminant rests on a tcdC variant, and if tcdC is disrupted in
58 % of strains by various independent events, the discriminant's specificity needs
checking against those events, not only against wild-type tcdC.

**cdtA does not appear in this table** while cdtB does at 20.8 %, which is the same
asymmetry as D132 seen from the annotation side: the CdtLoc remnant keeps a
recognisable piece of cdtB.

**What the panel channels report, stated plainly.** Presence of a sequence, not
production of a protein. For *tcdB* and *gluD* that distinction is nearly academic;
for *tcdC* it applies to the majority of isolates.

---

## D137 — The RT027 discriminant holds against disrupted tcdC

D136 raised the question: the discriminant rests on one tcdC allele, and tcdC is
annotated `/pseudo` in 58 % of strains by various independent events. Checked
against 37 tcdC CDS pulled from 40 GBFF records — 21 intact, 16 marked `/pseudo`:

```
grupo       blanco RT027   alelo del resto   ninguno
íntegros           0/21            21/21         0
rotos             11/16             5/16         0
```

**The discriminant keys on the allele, not on the state of the gene.** All 21 intact
tcdC carry the other allele and stay negative. Eleven of the sixteen disrupted ones
carry the RT027 target — and those are the right ones: R20291 and CD196, the RT027
reference strains, both 680 nt and both annotated `/pseudo` because of RT027's
premature stop. The remaining five disrupted tcdC carry the other allele and would
correctly read negative; they are clade *divergente*, 645-660 nt, broken by deletions
unrelated to RT027.

Nothing falls outside those two classes. The question D136 raised is answered: the
discriminant does not confuse a disrupted tcdC with RT027, because what it reads is
position 524, not whether the reading frame survives.

**A mistake of mine inside the check.** The first run reported `0/21` for both
alleles among intact tcdC, which should have been impossible given module 10's
`alelo_resto_en_resto = 202/202`. I had built the alternative window with
`revcomp(base_resto)` instead of `base_resto` — the complement of T where T belonged.
Corrected, the intact genomes come out 21/21 as module 10 said all along. The
disagreement with an existing measurement is what showed the error, which is the
same thing that found D132.

---

## D138 — BADGERS stays unused, and now for a measured reason

Asked whether BADGERS is needed. Module 37 exists to automate what module 10 does
by hand: Mantena et al. 2025 (doi:10.1038/s41587-024-02422-w) search for guides
whose mismatches maximise the activity gap between on- and off-target sets, which
is the reasoning of module 10 done by search rather than by eye.

D98 put it in reserve **until the natural discriminant failed at the bench** — an
argument from postponement. D137 replaces that with evidence: the natural
discriminant separates the RT027 allele from the rest across 37 tcdC sequences,
intact and disrupted, with nothing falling outside the two expected classes. There
is no failure for BADGERS to fix. It stays in the repository, documented and
runnable, for the case where bench work contradicts D137.

## The gap that mattered was not the oligo

The cdtB cocktail crRNA was a bad oligo. The real defect was that **nothing checked
the cocktails before they reached the synthesis list**. Module 21 proposes a second
crRNA inside the amplicon; modules 08 and 19 look outward and at the other target
genes; module 28 publishes the catalogue. No step between 21 and 28 asked whether
the proposed site exists somewhere else in the chromosome.

Module 28 now refuses to publish quietly: if `41_site_paralogs` or
`42_annotated_pseudogenes` has not been run, the catalogue carries the warning, with
the command to run, and says that this is how the cdtB cocktail got onto the list.
Whoever orders the oligos reads that catalogue, so the warning belongs there and not
in a document they may not open.

**Verified both ways**: with both files present the module publishes 24 oligos
silently; with one removed it names the missing check.

## Verification round

- 44 tests pass.
- ruff clean on F, E9 and ARG001 across `workflow/`, `tools/` and `tests/`.
- No hardcoded `/opt/mm` path remains outside the candidate lists that exist to
  search several prefixes (D119, D127).
- Modules 39, 40, 41 and 42 all appear in the README; module 42's rows were missing
  and have been added.
- DECISIONS holds 135 entries from D01 to D138 with no duplicates. The gaps at D20
  and D21 are the documented ones, noted at the head of the file.

---

## D139 — Module 39 stays, but no longer reassures

I said I would retire module 39. On reflection the argument against it is not that
it is dead weight — it produces no false positives, it simply finds nothing. The
argument is that **it reassures**. Its output reads *"Ningún amplicón completo donde
se pudo medir: cdtA 0/14"*, and a reader who sees a zero in a module named
`pseudogene_hits` concludes there is no pseudogene problem. Module 42 showed there
is one.

Retiring it would also lose the measurement it does make: whether a panel site
survives in the sequences module 03 rejected for low identity. That is a real
question, just a narrower one than its name suggests.

So it stays, and it now says what it does not cover:

```
Esto no cubre la pregunta entera. Solo mira lo que el módulo 03
descartó, que son secuencias anotadas con el nombre del gen. Un
pseudogén anotado con otro producto no llega hasta aquí: así se coló
el cóctel de cdtB ... Para eso está el módulo 42
```

**A module that answers a narrower question than its name promises is more
dangerous than one that answers nothing**, because the reader supplies the broader
meaning. The fix is not deletion but saying where the boundary is, in the output,
where the number is read.

---

## D140 — Accessibility measured over 28 nt cannot discriminate

Module 40 reported figures like `gen 0.000001 -> transcrito 0.000006  5.7x`, and
`gluD 0.000000 -> 0.000000`. Those are not measurements of a closed site. The
probability that 28 nucleotides are simultaneously unpaired is tiny in any RNA —
median 0.000392 across these amplicons:

| window | median accessibility |
|---|---|
| 28 nt | 0.000392 |
| 20 nt | 0.004721 |
| 14 nt | 0.016729 |
| 8 nt | 0.082822 |

So the ratios were computed on numbers where rounding to six decimals dominates,
and a `0.000000` meant "below the rounding", not "inaccessible".

**What limits Cas13a binding is the seed, not the full 28 nt.** Positions 9-16,
from Leski et al. 2023 (PMID 37081092) and Molina Vargas et al. 2024
(doi:10.1093/nar/gkad1132) — the same references the pipeline already uses to place
mismatches by region. Module 40 now reports seed accessibility first:

```
tcdC          semilla 0.4358
cdtA          semilla 0.1185
tcdA          semilla 0.0522
tcdB          semilla 0.0135
cdtB          semilla 0.0038
gluD          semilla 0.0004
```

Those span three orders of magnitude and can actually be compared.

**And they show something the 1e-6 figures hid: gluD has the least accessible seed
in the panel.** That is the species control — the channel that must never fail,
because every other result is read against it. At 0.0004 it is a hundred times
more closed than *tcdC*'s seed and three times more than *cdtB*'s.

**This reaches further than module 40.** Module 05 measures accessibility the same
way, over the full probe length, and module 09 ranks on it. So the panel was
selected partly on a quantity that barely discriminates. Changing module 05 to the
seed window would change the selection, which is not a change to make quietly — it
is a decision about the design, and it belongs to whoever owns it.

**What is already true regardless.** Four sites are less accessible in the
transcript than in the gene, three of them cocktails, which is the fourth
independent finding today pointing at the cocktails rather than the primary
channels.

---

## D141 — Not changing module 05, because accessibility has never decided anything

The question from D140 was whether module 05 should measure the seed window instead
of the full probe, which would change what module 09 ranks on. Checked before
deciding: **accessibility is the last element of the ordering key**, after scale
coverage, margin, design coverage, folding, hairpin, GC, homopolymer, raw margin and
ADAPT activity. It only breaks ties among candidates equal on all nine.

```
grupos de candidatos que empatan hasta la actividad: 0
```

**Not one channel of this panel was decided by accessibility.** Changing how it is
measured would not move the panel at all. The work would alter a number nobody acts
on.

**The better use of the finding is as a falsifiable prediction.** Seed accessibility
spans a thousandfold across the panel — *tcdC* at 0.4358, *gluD* at 0.0004. If
in-silico accessibility predicts Cas13a performance at all, that spread should show
at the bench: *gluD* should be the slowest or weakest channel, *tcdC* the fastest.
If the two behave alike, the metric does not predict activity, and this pipeline
should stop carrying it as a selection criterion — even in last place.

That is a cheaper and more honest experiment than rewriting the ranking on a
quantity nobody has validated for this enzyme. **The design does not need changing;
the metric needs testing.** The panel already provides the contrast for free.

**What to record at the bench.** Time to threshold and endpoint signal per channel,
against the same template concentration. Six channels, one plate. If the ranking by
seed accessibility and the ranking by performance disagree, D140's table belongs in
the paper as a negative result about in-silico accessibility, which is worth more
than a selection criterion nobody can defend.

---

## D142 — The catalogue checked that the modules ran, not what they found

D138 made module 28 warn when `41_site_paralogs` or `42_annotated_pseudogenes` had
not been run. That is not enough: the files can exist and say that an oligo must not
be synthesised, and the catalogue would still publish it among the rest with nothing
to distinguish it.

`docs/panel/oligos.tsv` now carries a `veredicto` column, filled from what those two
modules actually found:

```
gen  | nombre        | veredicto
cdtB | cdtB_crRNA_b  | NO SINTETIZAR: en el 81.5 % de las cepas frente al 29.6 %
                       del gen, tiene un homólogo fuera del locus (D132)
```

and the run prints the same thing. Whoever places the order reads that TSV; a
verdict in a decisions document they may never open is not a safeguard.

**Verified with a synthetic case**, because this container's panel has no cocktail
crRNA to trigger it: a row marked `parece_paralogo = si` and a matching
`cdtB_crRNA_b` in the synthesis list produce the warning, and removing them clears
it. The 44 tests pass and the catalogue returns to 24 oligos.

---

## D143 — I published a catalogue built from the wrong panel

`docs/panel/oligos.tsv` in the repository carried
`CAUAUGAAUCUGGUAUAUUAUCAUUAUC` as the cdtB crRNA. That is **cdtB r8, this
container's panel**, not r2, which is the project's. Anyone ordering oligos from
that file would have ordered the wrong guide for one of six channels.

Traced to the commit: the catalogue held the correct `UUUGUCCAGAACUAUUUUUUGUACCAAA`
— r2, the one with the six consecutive uracils found in D122 — up to `34ff373`, and
my last two commits replaced it. Restored from `34ff373`.

**The cause is a habit, not a slip.** This container's `cobertura.tsv` was corrupted
in D120, so module 09 picked a different panel here. I knew that; I quoted it as a
caveat in D126 and D142. And I kept running modules 09 and 28 to verify code
changes, which regenerates `docs/panel/` and `docs/reports/` from the wrong panel,
and kept committing the result with `git add -A`.

**Three things follow.**

Generated artefacts should not be committed from a machine whose input data is known
to differ. Verifying code by running it is right; shipping what that run produced is
not.

`git add -A` makes this invisible. The commits were about module 28's warning
column, and they quietly carried four panel files and two reports along with them.

And it explains the `git pull` conflicts on the project machine: those files were
being regenerated on both sides from different panels, so D123's
`escribir_si_cambia` could not help — the content genuinely differed every time.

**The repository is the artefact of record.** Whatever is in `docs/panel/` is what
someone orders from. It must come from the machine with the real measurements, which
is the project's, not this one.

---

## D144 — The verdict column matched nothing, and said nothing

The project machine ran module 28 after D142 and printed `publicados 24 oligos`
with no `NO SINTETIZAR` line, although module 41 had flagged `cdtB cóctel 1` at
+55.00 pp on that same machine. The column was there; the match was not.

The verdict is keyed on `(gen, is_cocktail)`, with `is_cocktail` read from module
41's probe name (`"cóctel" in sonda`) on one side and from the oligo name (`"_b" in
nombre`) on the other. If those two disagree for any reason, **nothing matches and
nothing is reported** — the bad oligo stays in the catalogue unmarked, which is
precisely what the column exists to prevent.

**Fixed by making the failure loud.** Module 28 now reports any verdict from modules
41 or 42 that found no oligo to attach to, and prints the crRNA names that are in
`sintesis.tsv` for the genes concerned, so the mismatch can be read rather than
guessed:

```
ATENCIÓN: 1 veredicto(s) de los módulos 41/42 no encontraron su oligo
  cdtB (cóctel): NO SINTETIZAR: en el 79.69 % de las cepas frente al 28.91 %
  Los nombres de oligo que hay en sintesis.tsv:
    crRNA_cdtB
  Comprobar a mano antes de encargar nada.
```

**This is the fourth silent-join failure today**, after D114 (plegamiento joined on
`(gen, rango)` and always came back empty), D126 (the T7 test marked no pair at all)
and this one. In each, code that looked correct produced an empty result that read
as "nothing to report". A join that cannot match should say so; a count of zero is
not evidence of zero.

**Still unresolved on the project machine.** I cannot see which names its
`sintesis.tsv` carries for the cocktail crRNA, so I cannot say yet why the key
disagrees there. The new message will show it on the next run.

---

## D145 — Matching by sequence instead of by name

The project machine showed why the verdict column matched nothing. Its
`sintesis.tsv` has exactly one crRNA with `gen = cdtB`:

```
Los nombres de oligo que hay en sintesis.tsv:
  crRNA_cdtB
```

The cocktail crRNA exist — module 09 reports eleven — but not under that gene, so a
key built from `(gen, is_cocktail)` could never match, on that machine or any other.
Three attempts at this join have now failed: `(gen, rango)` in D114, `(gen,
is_cocktail)` here, and the T7 position test in D126.

**Modules 41 and 42 now write the probe sequence**, and module 28 keys on it: the
site of a crRNA is the reverse complement of its spacer, which is the same string on
both sides by construction, whatever anything is named. Names are written by people
and change; sequences are the thing itself.

The diagnostic message now prints the site it is looking for and every crRNA spacer
in the synthesis list, so a mismatch can be read rather than guessed:

```
NO SINTETIZAR: en el 84.38 % de las cepas frente al 32.81 % del gen ...
  sitio: AATTAGAAACAACACAAGTAAGTGGAAA
Los crRNA que hay en sintesis.tsv, con su spacer:
  cdtA   crRNA_cdtA   CAGTTAAATTAGTTGGAATAGGTTCACG
  ...
```

**The lesson, after four of these in one session.** Joining records on a label is
joining on an accident of naming. Where the records share the actual sequence, that
is the key. Where they cannot, the join must announce that it matched nothing — a
quiet empty result is indistinguishable from a clean one, and in this pipeline it
twice meant an unflagged oligo in the order.

**Note for the project machine.** Its `paralogos_de_sitio.tsv` predates the new
column, so module 41 has to run again before module 28 can match.

---

## D146 — Five rows discarded by capitalisation

The verdict column now attaches:

```
gen    nombre           tipo           veredicto
cdtB   cdtB_crRNA_b     crrna_coctel   NO SINTETIZAR: en el 84.38 % de las cepas
                                       frente al 32.81 % del gen ...
```

The cause of three failed attempts was not the key. It was `if "crRNA" not in
r.get("tipo", "")`. The cocktail crRNA carry `tipo = crrna_coctel`, **lower case**,
so that test discarded exactly the five rows that needed judging — which is also why
the diagnostic listed six crRNA when module 09 reports eleven. The sequence key had
been right since D145; the filter in front of it was not.

**Sequence matching needs no filter at all.** If a row's spacer reverse-complements
to a flagged site, it is that probe, however the row is classified. The filter was
there out of habit and it was the whole fault.

**What the four joins of this session have in common.** D114 keyed on `(gen,
rango)`; D126 tested a position range that never held; D145 keyed on `(gen,
is_cocktail)`; this one filtered on a case-sensitive substring. Every one produced
an empty result that read as a clean one, and two of them left an oligo unflagged in
a synthesis list. **The code was never wrong in a way that raised an error.** It was
wrong in a way that returned nothing, and nothing looks like good news.

**And I nearly repeated D143 while fixing this.** The commit for it included
`docs/panel/`, regenerated here from the wrong panel. Caught before publishing;
those files are left to the project machine, as D143 says they must be.

---

## D147 — The 16S control is designed but not in the order

Asked whether the panel meets what the funded project commits to. Checked against
D06, which quotes it:

> *"multiplexación con 4 crRNAs"* for *tcdA*, *tcdB*, *cdtAB* and *tcdC*, plus
> *"un crRNA como control interno de especie (rRNA 16s C. difficile)"*

| Committed | In `docs/panel/oligos.tsv` |
|---|---|
| 1. *tcdA* | `crRNA_tcdA` |
| 2. pan-*tcdB* | `crRNA_tcdB` |
| 3. *cdtA*/*cdtB* | `crRNA_cdtA` **and** `crRNA_cdtB` — two channels where one was asked |
| 4. *tcdC* pos. 117 | the RT027 discriminant, in `rt027_discriminant.tsv` |
| IC. 16S | **absent** |

**The 16S crRNA exists and is not in the synthesis list.** Module 11 designs it —
position 609, spacer `TCCACTCTCCTCTCCTGCACTCAAGTCT`, present in 3,513 of 3,521
copies — and module 15 validated it against NCBI's 27,657 type-strain 16S sequences,
finding only two other Peptostreptococcaceae that carry all three elements (D33).
The work is done. But `oligos.tsv` holds 24 oligos across six genes, and 16S is not
one of them; it appears only in `templates.tsv`, as a positive control template.

**How this happened.** D23 gave 16S two roles, inhibition control and species
control. D33 withdrew one. D47 then moved the species marker from *tpiA* to *gluD*.
What nobody checked is that **the remaining role — the inhibition control the
project actually commits to — still needed its oligos in the order**. The panel
carries a species marker the project did not ask for and lacks the internal control
it did.

**Also worth stating plainly:** *cdtAB* was committed as one crRNA and the panel has
two, so the multiplex is six channels where four plus a control were promised. That
is a defensible improvement, but it is a change to what was funded and should be
declared as such, not presented as compliance.

**What to do before ordering.** Module 28 should publish the 16S crRNA and its
primers in `oligos.tsv` alongside the rest. Until then the order is missing the one
oligo that tells a true negative from a reaction that failed — which in a faecal
matrix is the difference between a result and no result.

---

**Done.** Module 28 now reads `11_control/control_16S.tsv` and publishes the three
16S oligos with the rest. The catalogue goes from 24 to 27:

```
4 cdtA   4 cdtB   3 control_16S   3 gluD   4 tcdA   5 tcdB   4 tcdC
```

The crRNA is the direct repeat plus the 28-nt spacer, and the forward primer gets the
T7 promoter prepended as the other channels do. Confirmed against the catalogue the
project machine published at 3cec0ac: **zero 16S rows before, three after**.

---

## D148 — Dead code: one test with no assertions, and a near-miss

**Removed.** `tests/prueba_negativa_12.py` had **zero assertions**. It printed
`4 de 4 moldes defectuosos detectados` on every run and could not fail — it was the
file that split primers on `;` where the separator is a space (D-earlier), so it
never reached the negative cases at all. Its five cases are covered with assertions
in `tests/test_negativa_12.py`, and `run_all.sh` was executing both. A test that
cannot fail while reporting success is D139's problem in its purest form.

**Nearly removed by mistake.** My first sweep reported `find_genes` as dead. It is
not: it is called inside `common.py` itself, by `gene_profile`, which modules 02 and
03 use. The sweep excluded `common.py` — the one file where the answer was. Redone
without that blind spot, **no function in `common.py` is unused**.

That is the fifth search-shaped mistake of the session, and the same shape as the
others: a query that excludes where the answer lives returns nothing, and nothing
reads as a finding. The difference here is the direction of the error — the others
missed a defect, this one would have deleted working code.

**Also:** `docs/LOCAL_RUN.md` existed without anything linking to it. Now referenced
from the README's Running section.

**Checked and kept:** every module in `workflow/` appears in `run_all.sh`, the
README or DECISIONS; `tools/badgers` and `tools/fu_model` are both documented and
runnable; ruff reports no unused imports anywhere.

---

## D149 — A claim of verification that was never verified

Two findings from the debugging round.

**Module 21 wrote `"horquilla": "intacta"` as a literal.** Not measured — asserted.
It went into `coctel.tsv` and into the log line for every cocktail crRNA. The
direct repeat's hairpin is what the enzyme reads to load the guide (D26), so
declaring it intact without checking is worse than a hardcoded number: a hardcoded
number is wrong about a quantity, this was wrong about whether anything had been
checked.

Measured now, with `horquilla_del_repeat`, which folds the repeat alone and the
whole crRNA and compares surviving pairs:

```
Elegido +2:  cóctel 111/111, margen 7, horquilla intacta (9/9), PFS A
Elegido +0:  cóctel 112/112, margen 9, horquilla intacta (9/9), PFS T
Elegido +63: cóctel 242/242, margen 9, horquilla intacta (9/9), PFS T
Elegido +91: cóctel 274/274, margen 4, horquilla intacta (9/9), PFS A
Elegido +61: cóctel 269/269, margen 7, horquilla intacta (9/9), PFS C
```

All five keep 9 of 9. **The claim was true.** It was still worth fixing: it had been
true by luck, and `pares_del_repeat` now records the evidence beside the verdict.

**And nobody was measuring the cocktails' folding at all.** Module 13 reads
`07_oligos/oligos.tsv`, which holds the 46 candidates; the cocktail crRNA come from
module 21 and are not among them, so `docs/panel/oligos.tsv` carried an empty
`plegamiento` for all five. I first blamed the case-sensitive `"crRNA" not in tipo`
filter in module 28 — the same bug as D146, in the function next door — and checked
before fixing: the filter is a latent defect, but the cause here was that the data
did not exist. Measuring it is module 21's job, where it now happens.

**Also fixed:** `bash run_all.sh 17` no longer passes `--candidatos`. It now depends
on module 17 appearing twice in the list, which only happens in a full run — before,
being the first occurrence was enough, so asking for module 17 alone measured all 46
candidates instead of the panel: half an hour instead of minutes, unrequested
(D113).

**Checked and clean:** no literal figures left in the report generators' text; the
module 09 to module 13 join matches 46 of 46; no unused imports; the full test suite
passes.

---

## D150 — The workflow figure, with the run's own numbers

`docs/figures/fig0_workflow.pdf` and `.png`, from module 43. Seven stages, the
modules in each, and the figures each produced — **read from the run's files, not
written into the script**. A figure with hardcoded numbers ages exactly as a report
with hardcoded numbers does (D73, D121, D149), and a figure is harder to check
because nobody re-reads a PNG.

The layout argues one thing: every design passes **outward** specificity (exclusion
species, the 16S catalogue), **inward** specificity (paralogues, site prevalence,
annotated pseudogenes), **three independent scales** (holdout, RefSeq,
AllTheBacteria) and **physical checks** before anything is published. The two
inward modules are the ones that did not exist this morning, and they are the ones
that caught the cdtB cocktail.

Conventions follow module 25: `pdf.fonttype 42` so the PDF carries text rather than
outlines, 300 dpi for the PNG, and colour used only to separate validation stages
from design stages, because that distinction is the argument.

**Not committed as an image.** The figure built here would carry this container's
numbers — `24 AllTheBacteria` is a `--limite 24` test run, not 23,544 — and D143 is
about exactly that. Module 43 is in the repository; the figure belongs to whoever
runs it on the real data.

---

## D151 — Correcting D136: the pseudogene rates came from a biased sample

The project machine's full run printed module 02's typing table, and it disagreed
with D136:

```
módulo 02, over all 329:   103 of 269 tcdC are pseudo → 38.3 %
módulo 42, over 24:        14 of 24                   → 58.3 %
```

**Module 42 was taking the first 24 rows of `calidad.tsv`, not a random sample.**
Module 41 draws with `random.sample` and a seed; I did not carry that across to 42.
`calidad.tsv` is not in random order, so the first rows are a slice of whatever NCBI
returned first, and 58.3 % was a property of that slice.

Fixed — same seeded sampling as module 41. Over 40 random assemblies:

```
cdtB    20/40    50.0 %
tcdA     4/40    10.0 %
tcdB     2/40     5.0 %
tcdC    14/40    35.0 %
```

**35.0 % against module 02's 38.3 %**, from two independent methods — module 02
reads the CDS and checks the ORF, module 42 reads NCBI's `/pseudo` flag — on
different samples. That is the agreement D136 should have had before I published a
number from it.

**The cdtB figure is new and consistent with D132.** Half the assemblies carry an
annotated cdtB pseudogene while only about 30 % carry the functional gene: that is
the CdtLoc remnant, which D134 found at 81.5 % of strains, seen from the annotation
side at a smaller sample.

**What D136 claimed and what holds.** The point stands — a tcdC positive reports the
gene, not a functional anti-sigma factor, and the discriminant is unaffected (D137).
The rate was wrong: it is about 38 %, not 58 %. **The error was found by the user's
own run**, because module 02 prints a figure that module 42 contradicted. Three times
today an internal disagreement has been worth more than a check designed to look for
something.

---

## D152 — My fix for D149 broke the full run

```
17_refseq_scale
run_all.sh: línea 127: veces_17: variable sin asignar
```

The full run stopped at module 17, after thirteen minutes of ADAPT. The counter I
added to decide whether module 17 gets `--candidatos` was inserted **inside the
`if [ $# -gt 0 ]` block**, so it is only defined when arguments are given. A full
run has none, `set -euo pipefail` is in force, and the script dies at exactly the
module the fix was about. The insertion had also split the deduplication loop in
two.

Moved outside every conditional, before the execution loop. **Verified both ways
this time**: `bash run_all.sh` with no arguments reaches module 01 and keeps going,
`bash run_all.sh 26` runs that module alone.

**What I did wrong, specifically.** The edit found its anchor with `s.index(...)`,
which returns the *first* occurrence of `for m in "${MODULOS[@]}"` — and there are
two, the first inside the argument-handling block. I tested the fix with
`bash run_all.sh 17`, which has arguments, so it passed. The case I had changed the
code to protect — the full run — was the one case I did not try.

That is the same shape as D118 and D127: verifying in the configuration where the
bug cannot appear. The difference is cost. This one burned thirteen minutes of
someone else's run, and the previous version of the file had been pushed, so the
breakage reached the project machine before any check did.

---

## D153 — I added duplication while removing duplication

The project machine's full run printed, on one line:

```
Elegido +2: cóctel 111/111, margen 7, horquilla intacta (9/9), PFS A
```

and three lines above, in the same table, `repeat 36/36`. Two measurements of the
same thing that did not resemble each other.

Module 21 already had `plegado_repeat`, which counts the repeat positions that keep
their structure and fills the table's `repeat` column. In D149 I added
`horquilla_del_repeat`, counting base pairs instead, without noticing the existing
function — **thirty lines of duplicate code, written during the session's
dead-code sweep**. Removed; the verdict now derives from the measurement the table
already shows:

```
Elegido +2: cóctel 111/111, margen 7, horquilla intacta (36/36), PFS A
```

**The fix broke the module first.** `viables` did not carry `cons`, so the first
version raised `KeyError: 'repeat'`. Caught by running it, which is the only reason
this one did not reach the project machine like D152 did.

**The substance of D149 stands**: module 21 was asserting "intacta" without
measuring, and now it measures. What was wrong was my fix — a second implementation
where one existed, and the sweep in D148 had looked for unused functions, not for
two functions doing one job.

---

## D154 — The figure said 24 where the catalogue says 27

The workflow figure committed from the project machine read *"24 oligos published
with per-oligo verdicts"*, while `docs/panel/oligos.tsv` in the same commit holds
27. Module 43 counted `09_report/sintesis.tsv`; module 28 adds the three 16S
control oligos **when it publishes** (D147), so the count the figure quoted was the
one before the control was included.

Fixed: module 43 reads the published catalogue, with `sintesis.tsv` as fallback.
The figure now reads 27.

**Why this is worth a note rather than a quiet fix.** The figure is the artefact
most likely to be reused outside the repository — in a talk, in a grant report, in
a paper — and it is the one nobody re-derives. Counting the right file matters more
here than in a module whose output someone will run again tomorrow. And the error
came from reading an upstream file instead of the deliverable: the same shape as
measuring a design's coverage in the gene when the assay sees the transcript (D140).

---

## D155 — Figures rebuilt to journal conventions

**Typography and geometry.** Nature's column widths — 89 mm, 120 mm, 183 mm — are
now constants, and every figure is sized to one of them. Body sizes dropped to
6–7 pt, line weights to 0.25–0.5 pt. They look small on screen because they are
meant to look right *after* the figure is scaled to a column. 600 dpi on the PNG as
asked, `fonttype 42` so the PDF carries live text.

**The palette is now validated, not chosen.** The previous one failed the
visualization guide's checks: two hues below the chroma floor (they read as grey)
and the yellow under 3:1 against white. Replaced with **Okabe-Ito**, the reference
colourblind-safe set for scientific publication, which passes all four checks; the
one contrast warning is relieved by the base letter inside each cell.

**Overlaps fixed where they were real.** In `fig4`, candidates sharing a coordinate
were offset in one direction with a small step, leaving eight points stacked at
100 % coverage; it is a symmetric fan now, and the caption says a dot slightly past
100 % is that spread and not a value. The legend moved above the axes, where it
stops covering the low-margin candidates the figure exists to show. In `fig0`, the
number and its unit collided because I placed the unit at the edge and the number
against an *estimate* of its width — estimating text width by character count does
not work, so they are stacked and the collision becomes impossible.

**The stage figure now carries its own headline number** per stage, read from the
run like everything else. I had written `"25"` as a literal for the dimer matrix
while doing exactly this review; it reads from `dimeros.tsv` now.

---

## D156 — The validation map, and what it found

Lilly asked for *"un mapa de los genes y sus secuencias para validar"* before
synthesis. Module 25's figures say where each candidate falls inside its gene;
validating a design needs something else, and module 44 draws it: the amplicon to
scale with its CDS coordinates, the three ordered oligos inside it, the full crRNA
(direct repeat plus spacer, as it will be synthesised), the site on the gene below
it, and the PFS read from the reference CDS.

**Two things it caught before anything was ordered.**

*tcdB* showed `primer rv 65 nt`, which is impossible when primers are 32. Its
`primer_rv` field carries **two variants** separated by a space and I was measuring
the whole string. It now draws one and says how many there are.

And in **tcdC rank 1 — the panel's own design — the crRNA site shares one
nucleotide with the forward primer's footprint.** The site starts at position 31 of
the amplicon and the primer runs to 32. With a 93-nt amplicon and 32 + 28 + 32 = 92,
the margin is a single base, so any one-nucleotide shift produces an overlap. **No
module was checking this.** Module 07 verifies the site is inside the amplicon;
nothing verified it does not sit on a primer.

**How much it matters.** In SHERLOCK the whole amplicon is transcribed, so the crRNA
has its target either way; one shared base is unlikely to change anything at the
bench. But it was unexamined, and it is the kind of thing a validation figure exists
to surface. It is now marked on the figure itself.

**Why the figure is the right place.** The person validating reads the map, not the
decisions file. A check whose result lives somewhere the reader will not open is a
check that does not protect anyone — the same reasoning as D142.

---

## D157 — "PrimedRPA proposes none of them" was two different statements

Asked what checks could still be run to be more confident the panel works. Module
29 had already run, and its table says **0 of 13** panel primers would also be
proposed by PrimedRPA. Read plainly that is alarming. Read carefully it is two
different facts stapled together:

```
6 of 13  forward primers, 38 nt — PrimedRPA was run with --PrimerLength 32,
         so it could not propose them whatever their quality
7 of 13  reverse primers, 32 nt — same length, different position: of the
         121-244 sets PrimedRPA proposed per gene, none uses this site
```

The first six are **a comparison that never happened**. The panel uses two primer
lengths and PrimedRPA searches one at a time; a 38-nt primer is outside its search
by construction. The other seven are a real disagreement, but a weak one: with
over a hundred valid sets per gene, two algorithms picking the same coordinates
would be the surprising outcome, not the expected one.

**Fixed.** The table now carries `motivo_si_no_coincide`, which separates "outside
the search" from "same length, other position". A bare `no` in a crosscheck column
invites the reader to supply the worst reading, which is the same failure as D139
and D148 — an output that does not say what it did not check.

**What this does not do.** It does not make the panel more likely to work. Nothing
in silico does. The remaining checks reduce specific risks; none of them is
evidence of function. That comes from the bench.

---

## D158 — Two figures module 43 does not give

`fig11_pipeline_detail` answers *"how was this done"* step by step: the design
path in the order it is walked, what each module produces, and what it checks.
Module 43 groups the same work into seven stages, which situates the method but
does not let anyone repeat it. The detail figure is the one an auditor reads.

It makes one thing visible that the stage figure hides: **the path is not linear**.
Module 13 runs before module 09 because selection ranks on folding; module 09 runs
again after module 21 because the cocktails change what is published. The figure
lists them in execution order rather than numeric order, which is the order that
matters.

`fig12_graphical_abstract` is the one-look summary: the assay chain from faecal
sample to cleaved reporter, the seven channels with their role, the scope of the
validation. For a cover, a talk or the first slide.

**Both read their numbers from the run.** And both were built after D155, so they
follow its conventions from the start: Okabe-Ito, 600 dpi, column widths, labels
outside a mark when they do not fit inside it.

---

## D159 — Module 25 deleted the other modules' figures

The project machine ran modules 44, 45 and then 25, and the commit that followed
reported:

```
delete mode 100644 docs/figures/fig0_workflow.pdf
delete mode 100644 docs/figures/fig0_workflow.png
```

Module 25 clears the figures directory before drawing, with `out.glob("*.p*")`.
When that was written (D55) its nine figures were the only ones there. Modules 43,
44 and 45 now write to the same directory, and the glob took them all: `fig0`
vanished from the repository, and `fig10` to `fig12` never entered it — they were
deleted before the `git add` ever saw them.

**Fixed by naming.** Module 25 now deletes exactly the nine files it produces.
Verified: thirteen PNGs before the run, thirteen after, with all four of the other
modules' figures intact.

**What this is an instance of.** D55 added the cleanup so a stale figure could not
survive a change in the data — a good reason. The rule it implemented was "clear
the directory", which was equivalent to "clear my own output" only while this
module was the sole writer. The equivalence broke silently when a second writer
appeared, and the failure mode was deletion, which is the worst kind: nothing
errors, and what is missing is only visible in a diff nobody reads closely.

A module cleans what it produces, never the directory it produces into.

---

## D160 — Two coherence failures: a stale key and a borrowed orthologue

**The figures and module 17 disagreed about the same file.** Module 17 reports a
maximum of 3,132 genomes carrying a gene; modules 43 and 45 printed 3,205 from
`cobertura.tsv`. The file holds one row per gene *and* one per candidate, and it
keeps keys from earlier runs by design (D48), so taking the maximum over all rows
could return a figure from a measurement that no longer stands. Both figures now
read only the gene rows.

**The position rules come from a different Cas13a.** The HEPN switch at spacer
positions 5-8 and the central seed at 9-16 appear in seven modules and order the
entire panel. They are cited to Leski et al. 2023 (PMID 37081092,
[DOI](https://doi.org/10.1038/s41598-023-33494-4)) and Molina Vargas et al. 2024
([DOI](https://doi.org/10.1093/nar/gkad1132)). Checking those citations against
PubMed: Leski's abstract establishes that specificity depends on *where* mismatches
sit and their proximity to the spacer's 5' end, but names no numbered regions; the
numbered regions come from Molina Vargas, **whose subject is LbuCas13a**, stated in
its own abstract. This assay runs LwaCas13a.

Nobody has published that the sensitive-position map transfers between Cas13a
orthologues. It may; they are homologues with the same architecture. But the
pipeline treats it as established, and it is an assumption. The caveat now sits in
the modules that use the constants, not only in a document, and in the README's
limitations.

**What this says about citing.** Both DOIs are real and both papers say useful
things. The error was in the join between claim and source. Checking a citation
means reading what it studied, not confirming that it exists.

---

## D161 — Dead code sweep: nothing dead, one silent failure mode blinded

The sweep for dead code, debugging leftovers and broken pieces found almost
nothing to remove: no `TODO`, no `FIXME`, no stray `print` but the `log()`
function itself, no unused imports or arguments. Of 81 lint findings, 79 are
stylistic (`open()` without a context manager, mostly) and were left alone — the
instruction was to remove what is dead, not to rewrite what works.

Two were not stylistic, and one of those mattered.

**Four modules count mismatches with `zip(sitio, frag)`**, where `frag` comes from
slicing the genome at the position `best_match` returns. A Python slice that runs
past the end does not raise: it returns fewer characters. `zip` then pairs only
those, and the missing positions **are not counted as differences** — the site
would look more conserved than it is, in the direction that favours the candidate.
Exactly the shape of the four empty-join failures of D114, D126, D145 and D146.

**It does not currently happen.** 4,000 constructed edge cases produced zero
truncated fragments: `best_match` only returns positions where the site fits
whole. Module 17 then ran over 25 real genomes with `strict=True` and did not
fire. So nothing was broken and nothing was fixed.

What changed is the failure mode. Those four `zip` calls now carry `strict=True`,
so if `best_match` ever changes, the result is a loud error instead of a quietly
optimistic number. `tests/test_invariante_best_match.py` fixes the invariant they
depend on, and was itself checked by breaking it.

**The general point.** A check that cannot fail today is still worth writing when
the failure it guards would be silent and would flatter the design. The cost is
one keyword; the thing it buys is that the next person to touch `best_match` finds
out immediately.

---

## D162 — The prune found little excess and one misleading passage

The documentation was measured before cutting. There is almost no padding: four
filler phrases in 70,000 words, one sentence repeated between README and this
file, none repeated inside the README, and the per-entry length here **falls** over
time (median 385 words in D01-D40, 283 from D121 on). The long entries are long
because they carry tables and measurements, not prose.

What the measurement did find was worse than padding.

**D08 opens with a decision that was never taken.** It proposes `GGG` plus the
36 nt core, 39 nt in all; the Resolution below it measured the prefixes and chose
the bare 36 nt. Anyone reading top to bottom meets the discarded option first,
written in the present tense. That passage is now three lines saying what was
proposed and that it was not adopted.

**D03 and D06 describe the original plan as if it were current** — a single
pan-*tcdB* crRNA, and four channels with *cdtA*/*cdtB* sharing one. The panel has
six channels and *tcdB* carries a cocktail. Both now open with a `Superseded`
line naming what replaced them. Deleting them would have been worse: the reasoning
that led to the first plan is why the later one is defensible.

**The README had grown two sections for one topic.** "Running" and "Running it
step by step" sat 830 lines apart; the second is now a subsection of the first.
"What is published" was renamed, since it sat beside "Published reports" and
named a different directory.

**And four more figures contradicted the run.** The step-by-step section still
said the panel is 24 oligos; module 17's validation was quoted as 3,132 assemblies
with 48 failures falling to 25, while today's complete run reports 3,134, 44 and
20. These were not found by rereading the prose. They were found by checking each
figure against the file it came from — the same method that found everything else
worth finding today.

**The conclusion, stated plainly.** This documentation did not need pruning. It
needed auditing, and the audit found that the text was accurate about reasoning
and wrong about numbers, in the direction of whatever the numbers were when the
sentence was written.

---

## D163 — Two figures redrawn, and a constant that had escaped the config

**Figure 6 painted the crRNA site on top of the bars.** The site carried
`zorder=3`, so it covered the polymorphism density exactly where it matters most —
at the chosen target — and the translucent green amplicon over the blue bars
produced a turquoise that means nothing: a reader counts three colours where there
are two things. Both now sit in a track **below the axis**, as a genome browser
draws them, in solid colour, overlapping nothing. The axis tick labels pass under
that track, the gene name moved up to clear the tall bars, and the axis carries
five ticks instead of three, since with three it was not possible to read where
the target falls.

**Figure 10's amplicon box was 1.2 units tall for a 0.4 unit bar** — `pad=0.4` on
each side — so its lower edge landed on the crRNA sequence line. Padding reduced,
text moved down.

**And a constant had escaped the config.** `design.guide_length: 28` is declared
in `config.yaml` and read by modules 06, 10 and 37; module 25 wrote `28` by hand in
six places. Changing the spacer length would have left figures 6 and 8 drawing
28 nt windows while the rest of the pipeline used the new value. Both figures now
read the config: verified by setting it to 30 and watching the axis label follow.

**On the method that found it.** A script compared every numeric config value
against literals in comparisons throughout `workflow/`. It produced about fifty
findings, nearly all spurious — `len(x) > 4` has nothing to do with a priority
that happens to equal 4. Three survived inspection and one was real. A detector
with that signal-to-noise ratio is still worth running, as long as its output is
read as a list of places to look rather than a list of defects.

---

## D164 — A cocktail that cannot be bought still counted in the coverage

Asked whether the funded commitments are met, the check ran against the files
rather than the README. Six channels plus the 16S control, two crRNA each where
one qualified, the RT027 discriminant present, the primers carrying T7. The answer
is yes. But the check surfaced something the summary tables hide.

**The *cdtB* cocktail is `crRNA_cdtB` + `cdtB_crRNA_b`, and the second is vetoed.**
Module 41 flagged it, module 28 marks it `NO SINTETIZAR`, and D132 explains why: it
sits in the truncated CdtLoc remnant and would fire in strains that carry no binary
toxin. Yet module 17 kept reporting *cdtB* at **100.00 % with the cocktail**, a
figure that rests entirely on an oligo nobody is going to order. The coverage
actually available for *cdtB* is **99.58 %**.

Module 17 now reads module 41's output when it exists and prints `(no alcanzable)`
beside such a column, with a note under the table. Module 41 runs *after* module 17,
so the file is read only if an earlier run left it — on a first run the column
prints as before, which is the right failure: silence rather than a wrong claim.

**Why this was not caught by the earlier sweeps.** Every number involved is
correct. Module 17 measures what it says it measures; module 41 flags what it says
it flags; module 28 marks what it says it marks. The defect lives in the space
between two modules that never speak: one computes a coverage, another withdraws
one of its inputs, and nothing joins the two. That is the same shape as D132, where
the contradiction was between module 03 and module 38, and as D160, where it was
between module 17 and the figures.

Three of the four most consequential findings in this project came from two
modules disagreeing. None came from reading a module on its own.

---

## D165 — The order sheet the v1 had, with the defect the v1 also had

Module 28 publishes each crRNA as 64 nt of RNA. Chemical RNA synthesis at that
length costs an order of magnitude more than DNA of the same size, and the v1
pipeline offered the alternative: a DNA template to transcribe the crRNA in vitro.
Module 46 restores it. But not by copying it.

**The v1 built that template with the RPA primers' T7 promoter**,
`AATTCTAATACGACTCACTATAGGGTCCA`, which ends in GGGTCCA. Transcribing it leaves
those seven nucleotides on the crRNA's 5' end. D08 measured what a 5' prefix does
to this panel: with none, 91 % of designs keep the repeat hairpin; with two G,
52 %. Seven nucleotides were never measured because nobody proposed them.

Module 46's promoter ends at the T before +1, and **+1 is the G the direct repeat
already starts with**. The transcript is the exact crRNA. The cost is a single
starting G instead of GG or GGG, which lowers transcription yield — and D08 says
plainly that one G suffices, the rest being added out of habit at the expense of
structure.

The module does not assert this; it checks it. Each template is transcribed in
silico and must return its catalogue crRNA character for character, or nothing is
published. `tests/test_molde_ivt.py` fixes both directions: that this promoter adds
nothing, and that the v1's adds exactly seven.

**What the comparison with the v1 was worth.** The question was whether the v2
could produce a report like the v1's. Reading the v1 to answer it turned up a
capability worth restoring *and* a defect worth not restoring, in the same forty
lines of code. Neither would have surfaced from looking at the v2 alone.

---

## D166 — Is the panel actually a SHERLOCK panel? Checked, link by link

Asked whether the methodology is right and whether the oligos are in the order
and direction a SHERLOCK assay needs, the honest answer was that nothing in the
pipeline checked it. Every module verifies its own piece. None verified that the
pieces, chained, do what the assay requires.

Module 47 now walks the chain on the reference gene and requires it to close:

1. the forward primer begins with the T7 promoter
2. its body appears in the CDS as-is, on the sense strand
3. the reverse complement of the reverse primer appears downstream
4. the amplicon they bound matches what module 07 recorded
5. T7 transcribes that amplicon: the RNA carries the sense-strand sequence
6. the site the spacer recognises is present in that RNA
7. the crRNA is delivered 5'-repeat-spacer-3', the order Cas13a loads

**All six channels close.** The spacer is complementary to the T7 transcript and
not identical to it — the check distinguishes the two, because a spacer copied
instead of complemented would target the opposite strand and the assay would
simply never fire.

**On RNA versus DNA.** The panel works from either. From RNA, the reverse primer
primes the RT, which requires it to be complementary to the messenger — the same
condition as step 3, so it is already checked. From genomic DNA the RT is
unnecessary and nothing else changes. That choice belongs to the bench, and the
design does not force it.

**And the check failed on its first run, on tcdB.** Not because tcdB is broken,
but because the module took the first candidate of each gene instead of the
chosen one, comparing one design's spacer against another's primers. The fifth
mis-join of this project — after D114, D126, D145 and D146 — and this one inside
the module written to check joins. The pattern is now well enough established to
state as a rule: in this codebase, any lookup that pairs two records by anything
other than an explicit shared key is wrong until shown otherwise.

---

## D167 — Compliance is computed now, and the document it checks against is missing

Asked whether the project's specifications are met, the honest first finding was
that **the project document is not in this repository**. Not here, not in the v1.
What exists is a paraphrase in the README — *"multiplexación con 4 crRNAs"*, *"un
crRNA como control interno de especie"* — and a priority list in `config.yaml`.

That matters more than it sounds. Every compliance statement this project has
made was checked against a summary written by someone who read the original. If
that summary omitted a requirement, or softened one, nothing here would notice.
**Putting the proposal's objectives section under `docs/` would close the gap**,
and is the single cheapest thing anyone could do for this repository right now.

Within that limit, module 48 now computes what the README used to assert:

| | |
|---|---|
| crRNA for *tcdA*, *tcdB*, *cdtA*, *cdtB*, *tcdC* | **met** — each with at least one usable crRNA |
| internal species control | **met** — the 16S crRNA is in the catalogue (D147) |
| RT-RPA primers with T7 | **met** — 46 of 46 designs carry the promoter |
| executable as a SHERLOCK assay | **met** — module 47, all six channels close |
| synthetic templates for the pilot | **not verified** in this run — module 12 |

It reports *"not verified"* separately from *"not met"*, because the difference
matters: one is a gap in the design, the other a module that has not run.

**One nuance the computed table surfaces and the handwritten one hid.** *cdtB*
shows **1 usable crRNA of 2**, because `cdtB_crRNA_b` is vetoed (D132). The
commitment is still met — one crRNA was promised — but the panel's second
*cdtB* channel does not exist, and the coverage that assumed it is not
attainable (D164). A table maintained by hand would have gone on saying "done,
both channels" indefinitely.

---

## D168 — The proposal arrived, and the direct repeat does not match

The project document is now in `docs/proyecto/especificaciones.md`, quoted in its
own words. D167 said that versioning it was the cheapest thing anyone could do for
this repository. It took one upload, and it immediately paid for itself.

**The proposal specifies the direct repeat literally:**

> esta secuencia del crRNA contendrá una secuencia de repetición directa añadida
> en el extremo 5' (DR, 5'-GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAAC-3'),
> necesaria para el reconocimiento por Cas13a.

That is 41 nt. **The panel carries 36.** The twelve crRNA about to be ordered do
not have the repeat the funded proposal names.

The change is not an oversight — D08 measured it: the proposal's 4-G prefix is the
worst of the reasonable options (80 % of designs keep the hairpin, against 91 %
with none), and its 37-nt core matches no repeat found in any *L. wadei* isolate,
while the 36-nt core chosen appears four times. D08 even stated that changing it
"is the team's decision, not the pipeline's". **What never happened is the team
making that decision**, because nothing put the two sequences side by side.

Module 48 now reports `DIVERGE` for it, distinct from both CUMPLE and NO
VERIFICADO: the design departs from the document, with reasons, and someone has to
approve the departure before the oligos are bought.

**Everything else the document fixes does match.** The T7 promoter is identical
character for character. The 28-nt protospacer, the crRNA as reverse complement of
the target transcript, the T7 on every forward primer, crRNA for *tcdA*, *tcdB*,
*cdtA/B* and *tcdC*, and the 16S species control — which the proposal asks for as
*"rRNA 16s C. difficile"*, specific to the species, and which module 11 built as a
site absent from every exclusion species with universal primers in the flanks.

**Two things the document says that the paraphrase had lost.** It names RT012
alongside RT027 as a target of the in-silico analysis — covered, since RT012 keeps
*tcdC* intact and the pan-*tcdC* crRNA reads it while the RT027 discriminant does
not (D137). And it specifies BLAST comparative genomics *"a través del servidor
RAST"*; this pipeline used BLAST against its own 78-species exclusion set instead,
which is a defensible substitution but another unrecorded departure.

**The proposal also contradicts itself**, and the panel chose the wider reading:
methodology 1.2 lists crRNA for *tcdA*, *tcdB*, *cdtA/B*, *tcdC* and the 16S
control, while expected results says *"multiplexación con 4 crRNAs"* for *tcdA*,
*tcdB* and *tcdC*. Six channels covers both.

---

## D169 — D08 was wrong, and the proposal's own reference says so

D168 reported that the panel's direct repeat diverges from the one the proposal
specifies, and left the choice to the team. Following the proposal's own citation
settles it, and not in this pipeline's favour.

The proposal says the design will be done *"como previamente lo describimos"* and
cites Calderón, Barros, Fernández-Navarro and Acuña 2024
([DOI](https://doi.org/10.3390/microorganisms12020283)) — the project's director
and co-investigator. Its methods section reads:

> this crRNA sequence contained a direct repeat sequence added at the 5′ end
> (DR, 5′-GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAAC-3′), required for crRNA
> recognition by Cas13

**That is the 41-nt repeat, character for character.** The assay built on it
detected *Y. ruckeri* from gDNA, lysates, biofilms and sRNAs, by fluorescence and
by lateral flow, with sensitivity comparable to qPCR — **using the same plasmid
this project will use**, pC013-huLwCas13a, Addgene #90097.

D08 replaced that sequence with a 36-nt variant. Its two observations stand: the
4-G prefix is not biological, and the six-G run appears in none of the ten repeat
variants of *L. wadei*. What D08 lacked was the knowledge that this exact sequence
had already worked at the bench, in this group's hands. **An RNAfold prediction
over free RNA does not outrank a published working assay** — least of all when the
crRNA in the reaction is bound to the protein, which imposes its own conformation.
D08 said that itself, in its own honest qualification, and then ranked on the
prediction anyway.

The config now carries the proposal's repeat. Every crRNA goes from 64 to 69 nt
and the panel must be regenerated; the two coherence tests fail until it is, which
is what they are for.

**Two further things the 2024 paper confirms**, both reached independently here:
the crRNA is bought from IDT **as a ssDNA oligonucleotide and transcribed in vitro
with HiScribe T7**, and that template carries **its own minimal T7 promoter at the
5' of the DR, not the one used for the RPA primers** — exactly what module 46
builds (D165). The order sheet was right; the repeat was not.

**What this says about the whole exercise.** Everything that made D08 persuasive —
a measurement, a table, a natural-sequence argument — was real. It was also
answering a question nobody needed answered, because the sequence had been
validated empirically before the pipeline ever folded it. The failure was not in
the computation. It was in not reading the one paper the proposal pointed at.

---

## D170 — The sixth silent empty join, surfaced by changing the repeat

Changing the direct repeat in D169 broke module 21, and the way it broke is worth
recording because it is the same failure for the sixth time.

Module 21 strips the repeat off each panel crRNA to recover the spacer:

```python
panel[r["gen"]] = revcomp(s[len(dr):] if s.startswith(dr) else s)
```

The panel on disk had been built with the 36-nt repeat; the config now carries 41.
`s.startswith(dr)` is false, so the `else` branch took **the whole crRNA, repeat
included**, reverse-complemented it, and searched the genes for those 64 nt. They
are in no gene. The module reported `0/111 con el sitio del panel` for all six
channels, said "se omite", and exited successfully.

**Nothing was wrong with the data.** The panel was fine, the genes were fine, the
new repeat was fine. A mismatch between two files was converted into an empty
result by a fallback written to be tolerant.

After D114, D126, D145, D146 and D166, the rule stated in D166 clearly was not
enough, because it was about *joins*. This is the matching failure mode in a
different shape: **a conditional whose false branch quietly substitutes something
plausible**. `if X else Y` where Y is "carry on with the unmodified input" is the
same trap as a lookup that returns an empty list.

Module 21 now calls `die()` with the reason and the fix. Verified by running it
against the stale panel: it names the oligo, both lengths, and says to re-run from
module 07.

**Which modules need re-running after a repeat change.** Module 07 builds the
crRNA, so everything downstream of it: 07, 08, 09, 13 (crRNA folding), 18, 21, 35
(crRNA interference) and 40. Folding and interference are measured on the full
crRNA, and the panel ranks partly on folding — **so the selected designs can
change.** A repeat change is not cosmetic and a full run is the honest way to
apply it.

---

## D171 — The 4-G prefix D08 called an artefact is the thing that makes it work

One more piece falls into place after D169, and it is the piece that should have
stopped D08 at the time.

D08 described the proposal's `GGGG` prefix as *"no biológico, sino añadido para la
transcripción con T7"* and removed it, because it degrades the predicted hairpin.
Both halves of that sentence are true. The conclusion does not follow.

**The 2024 paper says the crRNA is made by in vitro transcription**: bought from
IDT as a ssDNA oligo, transcribed with HiScribe T7. In that route the crRNA's 5'
end *is* the transcript's +1, and T7 initiation efficiency depends on it — a GG or
GGG start yields substantially more RNA than a single G. The prefix is not an
artefact carried over by habit. **It is the part that makes the crRNA
manufacturable by the route this group actually uses.**

D08 even wrote the escape hatch: *"si el crRNA se produce por transcripción in
vitro en lugar de comprarse como RNA, basta anteponer UNA G"*. One G suffices to
transcribe; it does not suffice to transcribe *well*. And D08 chose the variant
that is best for a purchase route the group does not use, over the one that is
best for the route they published.

So the full accounting of D08 is: it optimised a predicted structure of free RNA,
for a synthesis route that was not the one in use, against a sequence that had
already been validated experimentally, and it had in hand every fact needed to see
that — the citation was in the proposal it was checking against.

**The repeat is now the project's, for three independent reasons**: it is what was
funded, it is what the group published working with this exact protein, and its
`GGGG` is what the in-vitro transcription route needs. Module 46 builds the IVT
template on it and the transcript starts `GGGG`, which is the good case.

---

## D172 — The panel was complete and the assay was not: the reporter was missing

Asked whether the design is aligned with the project, the check against the
proposal's own text found one thing absent from every list this repository
publishes: **the reporter**.

> el reportero de flujo lateral estará flanqueado por fluoresceína y biotina en
> extremos separados sintetizado en IDT
> (5′/56-FAM/mArArU rGrGrC mAmArA rUrGrG rCmA/3Bio/-3′)

Fourteen nucleotides, a chimera of RNA and 2'-O-methyl, FAM at one end and biotin
at the other. **It is the molecule Cas13a cuts.** Without it the reaction runs,
the target is recognised, the collateral activity fires — and nothing can be read,
because there is nothing to cleave into a signal.

It was in none of the 27 oligos of `oligos.tsv`, nor in the order sheet. Module 46
now carries it as a 28th entry, with its chemistry, its scale, and the note that
one serves the whole panel rather than one per channel.

**Why it was missing, which is the part worth keeping.** This pipeline designs
crRNA and primers, and every check it runs asks whether the crRNA and primers are
right. None asks whether what is being bought is enough to run the assay. The
panel was complete on its own terms and the order was not, and no amount of
checking the design against itself would ever have shown that — only reading the
protocol end to end and asking what else has to be in the tube.

The same question, asked once more, gives the rest of the list: the TwistAmp Basic
RT kit, the HybriDetect strips, the purified lwCas13a from pC013-huLwCas13a, and
T7 for the transcription. Those are reagents rather than oligos and are not this
repository's to publish, but they belong in whatever document goes to the bench
alongside the order sheet.

---

## D173 — Five oligos from a previous design stayed in the synthesis list

The full run after the repeat change produced a panel that mixed two designs.
Module 21 reported *"No se propone ningún cóctel"*, and module 09 nevertheless
added five:

```
crRNA          crRNA_cdtA      GTACTAATAAAGTTTGGATAAGACAGTG
crrna_coctel   cdtA_crRNA_b    GATTTAGACTACCCCAAAAACGAAGGGGACTAAAAC…
```

The first carries the new 41-nt repeat; the second the old 36-nt one. Both were
published together in `docs/panel/`, ready to order.

**Two independent faults, each sufficient on its own.**

Module 21 wrote `coctel_oligos.tsv` only when it had cocktails to write. A run
that proposes none left the previous run's file untouched, and module 09 reads
that file if it exists. An output file that survives the run meant to regenerate
it is not harmless clutter — here it was five extra oligos in a synthesis list.

Module 09 checked that the cocktail's *gene* was still in the panel. Its own
comment says why that is not enough: *"un cóctel calculado para un diseño que ya
no se usa no vale, porque el segundo sitio se eligió dentro del amplicón de
aquel"*. And the designs had changed in this very run — *cdtA* from rank 1 to 4,
*tcdA* from 3 to 2 — because the new repeat changed the folding the ranking uses.
So those cocktails pointed into amplicons the panel no longer uses, on top of
carrying the wrong repeat.

Module 21 now deletes the file when it has nothing to write. Module 09 now
rejects any cocktail whose crRNA does not begin with the current repeat, and says
so. Verified against the stale file: all five are refused by name.

**The pattern, for the seventh time.** A check that looks at one attribute of a
record (the gene) and infers the rest (the design it came from). The sixth was a
conditional's false branch; this is a join on a partial key. The underlying
mistake is the same every time: **treating "related" as "current"**.

---

## D174 — The cocktail filter still let a folding prediction decide

The run after D169 left the panel with one cocktail where it had five, and *tcdB*
— the channel with the worst coverage, 98.59 % — without a backup. The reason was
not biology:

```
tcdB  +0   274/274   margen 10   35/41   PFS T   274/274   descartado
```

Full coverage, ample mismatch margin, favourable PFS, and discarded. The filter
read `cons == len(dr)`: the repeat hairpin had to survive **intact**. With the
36-nt repeat that was reachable; with the project's 41-nt repeat it almost never
is, so five good candidates for *tcdB* were rejected in a row.

**This is the same mistake D169 named, surviving in a different module.** RNAfold
predicts the structure of free RNA; in the reaction the crRNA is bound to the
protein, which imposes its own conformation. D169 established that a predicted
structure does not outrank measured evidence — and then the cocktail filter went
on letting exactly that prediction veto candidates with measured full coverage.

Folding now **orders rather than excludes**: it is still computed, still printed
in its column, and breaks ties among candidates that pass coverage, margin and
PFS. A candidate is no longer rejected for being less than perfect on a metric
whose relation to Cas13a activity nobody has established.

**A note on how it was fixed.** The first attempt added a `viables.sort()` next to
a `sorted(viables, ...)` that already existed fifteen lines below — introducing
duplication while removing a filter, which is D153 happening again. The two were
merged into one ordering with the repeat as the third key.

---

## D175 — Relaxing the folding filter put four cocktails inside primer footprints

D174 removed the hairpin filter from module 21, and the five cocktails came back.
Four of them were worthless, in a way the previous run had hidden.

```
crrna_coctel   cdtB_crRNA_b   TCTGACCAACTATTTCCTTCTGTTACTA
partidor_rv    cdtB_rv1     ATAGTCTGACCAACTATTTCCTTCTGTTACTA
```

The cocktail's spacer is **contained inside the reverse primer**. The same for
*tcdA* and *tcdC*; *cdtA*'s overlaps the forward. Only *tcdB*'s was clean.

**Why that is not a backup.** The amplicon is 32 nt of forward + 28 of site + 32
of reverse. A second crRNA aimed at either end reads a region the *primer*
imposes, not one the gene contributes: if the primer hybridises the site is
necessarily there, and if it does not there is no amplicon to read at all. The
second crRNA detects exactly what the first already required. Worse, it would
fire on any amplicon those primers generate, on target or not.

The chosen offsets say it plainly: +0, +60, +61, +4 — the first and last thirty
nucleotides of the amplicon, which is where the primers sit.

**The hairpin filter had been hiding this.** Sites at the amplicon's ends happen
to deform the repeat hairpin, so `cons == len(dr)` rejected them for an unrelated
reason. Removing it was right — a folding prediction should not veto a measured
coverage — but it removed a check that was doing a second job nobody had noticed.
Module 21 now excludes the primer footprints explicitly, which is the condition
that was actually wanted, and `tests/test_coctel_fuera_de_huellas.py` fixes it.

**The lesson is about the first fix, not the second.** D174 was correct and I
verified it the way I had verified everything else: the cocktails came back, the
tests passed, the panel grew. What I did not do was look at *where* the recovered
cocktails had landed. A fix that restores the output you wanted is not thereby
verified; the output has to be read.

---

## D176 — The fix for D175 did nothing, for the eighth time the same reason

The run after D175 produced the identical five cocktails at the identical
offsets. `cdtB_crRNA_b` was still inside `cdtB_rv1`. The filter had been added,
the linter was clean, the tests passed, and **nothing had changed.**

The module looked up the module-07 row like this:

```python
o["spacer_dna"].upper() == sitio.upper()
```

`sitio` is the site **in the gene** — `revcomp` of the spacer, as module 21
computes it twenty lines earlier. `spacer_dna` is the spacer. They never match.
`fila07` was always `None`, and the fallback branch set both footprints to the
empty string, so the filter excluded nothing and said nothing.

**Eighth join failure of this project, and this one inside the fix for the
seventh.** D114, D126, D145, D146, D166, D170, D173, now D176.

Two things are fixed, and the second matters more:

1. The comparison now takes `revcomp` of the column. Verified against the real
   data: the old form matches 0 rows per gene, the new one exactly 1.
2. **The silent fallback is gone.** A missing row now calls `die()` with the
   reason. The bug was not that the lookup failed — lookups fail. The bug was
   that failing produced empty footprints that disabled a safety check without a
   word.

**And the test that should have caught it did not, which is the real lesson.**
`test_coctel_fuera_de_huellas.py` tested the exclusion formula in isolation, and
the formula was right. What was wrong was the join feeding it. A unit test of the
logic passes happily while the logic runs on empty inputs. The file now also
tests the join, and asserts that the mute branch is absent from the source.

I wrote in D175 that "a fix that restores the output you wanted is not thereby
verified; the output has to be read." Then I shipped a fix without reading the
output, and it took the user's run to show it. The rule is easy to write down and
apparently hard to follow, so here it is operationally: **after changing a
filter, print what it excluded.** If the answer is "nothing", say so before
claiming the fix works.

---

## D177 — Two results from the same run: no cocktail fits, and a commitment was being under-reported

**The cocktail is geometrically impossible in a 92-nt amplicon.** With the
footprint filter finally working, every channel reported zero candidates, and the
arithmetic says it must:

```
0        32              60        92
|--fw 32-|---sitio 28----|--rv 32--|
```

A second 28-nt crRNA has to fit between the footprints — positions 32 to 60 —
which is exactly one position, 32, and that is where the panel's own site sits.
Only *tcdB*, with 123 nt, has interior room at all (+61 to +63), and those
windows do not reach the three orphan isolates.

So the panel is six crRNA plus the 16S control, with **no second crRNA anywhere**.
That is a real loss of robustness and it should be stated plainly rather than
papered over: a channel whose crRNA fails at the bench has no backup. The way to
get one is a second amplicon with its own primer pair — two more oligos per
channel, which is a second channel, not a cocktail. Everything this project has
called a "cocktail" since D49 was either inside a primer footprint or propped up
by a folding filter that was rejecting the footprint sites for the wrong reason.

**And the commitments table was under-reporting.** Module 48 read
`12_controls/moldes.tsv`; module 12 writes `controles.tsv`. The file never
existed, so "moldes sintéticos para el piloto" reported NO VERIFICADO with ten
templates sitting on disk. **Ninth join failure of this project** — this one on a
filename. With the name corrected: **11 of 11 commitments verified.**

`tests/test_cadena_ensayo.py` now walks every `data/NN_x/file.tsv` path in module
48 and asserts the module that owns that directory actually writes that filename.
A wrong filename raises no error; it yields an empty result, which is this
project's recurring failure mode in its purest form.

---

## D178 — The repository has been publishing the previous design for four commits

Asked to verify the final sequences, the check was run against the remote rather
than the working copy. `docs/panel/oligos.tsv` on `origin/main` holds **27 oligos
with 64-nt crRNA** — the old direct repeat — and five cocktails that no longer
exist. The last commit touching it predates D169 entirely.

Anyone cloning this repository today and ordering from that file would synthesise
the previous design.

**Why the existing checks missed it.** `tests/test_coherencia_panel.py` validated
`data/09_report/sintesis.tsv`, which is regenerated on every run and was
therefore always current. The published catalogue is a *versioned artefact*: it
only changes when someone commits it. The pipeline had no way to tell the
difference between "not yet regenerated" and "regenerated but not committed", and
nothing was looking at the second case at all.

Two tests now cover it: the published crRNA must start with the config's current
repeat, and every oligo in the synthesis list must appear in the published
catalogue. The first fails loudly in exactly the situation found here, naming the
module to run and the commit to make.

**This is the same class as D159 and D173** — an artefact that survives the
process meant to regenerate it — but with a twist worth naming: the artefact is
*outside* the pipeline's control, in git. A file the pipeline writes but does not
own is a file the pipeline cannot keep honest on its own; the only defence is a
check that compares it against something that is always current.

---

## D179 — Final sweep: the prose had aged, the code had not

With the panel settled, a last pass over text and code.

**The code is clean.** Zero lint findings on `F`, `E9` and `ARG001` across
`workflow/`, `tools/` and `tests/`; zero functions defined and never called,
searched across the whole repository rather than one directory — the mistake of
D148, which nearly deleted `find_genes` because the search excluded the file that
uses it.

**The prose had two statements that the day's work made false.** The limitations
still said *"one cocktail crRNA was withdrawn"*, when there is now no cocktail at
all to withdraw; and the future-work section still announced *"a defined guide
cocktail — now designed, not yet synthesised"*. Both rewritten: the first splits
into the two facts worth keeping (no channel has a backup; a probe can be
conserved for the wrong reason and two specificity modules will not see it), the
second states the geometry that makes a same-amplicon cocktail impossible.

**And the second departure from the proposal is now in the README.** D168 noted
that the document specifies BLAST *"a través del servidor RAST"* while this
pipeline used its own 78-species exclusion set; that had stayed in the decisions
and never reached the limitations, where someone writing a paper would look.

**What the two sweeps together say.** D162 measured the documentation and found
almost no padding; this one found almost no dead code. Both found something else:
text that was accurate when written and silently stopped being so. In a project
this long the enemy is not verbosity or cruft — it is that prose does not
recompute. Every number in the figures is read from the files for exactly that
reason (D150); the sentences cannot be, so they have to be re-read whenever the
thing they describe changes.

---

## D180 — Two pilot templates were built for a design that no longer exists

Asked where the sequences and the templates are, the check found them published
and found two of them wrong.

`docs/panel/templates.tsv` holds nine synthetic templates, one per channel plus
the RT027 allele and its negative. Two — `POS_cdtA` and `POS_tcdA` — **do not
contain the site of the crRNA the panel now uses.** They were generated around
the previous designs, and the ranking moved *cdtA* from rank 1 to 4 and *tcdA*
from 3 to 2 when the direct repeat changed the folding scores (D169).

Ordering them would have produced a silent channel at the bench, and the obvious
reading of a silent channel is *"the design does not work"* — not *"the positive
control is for a different design"*. That is the expensive kind of wrong.

Module 28 now checks every published template against the crRNA of its channel
and names the ones that do not match, with the module to re-run. Verified against
the real files: the warning fires on exactly those two.

**This is the third artefact of the same shape today** — D159 (figures another
module deleted), D173 (a cocktail file surviving its own regeneration), D178 (the
published catalogue four commits behind). All three are versioned outputs that the
pipeline writes but does not own, and all three went stale in a way no module
could see because each module only validates what it produces.

The general form, now stated once: **every versioned artefact needs a check that
compares it against something recomputed on every run.** The catalogue against the
config's repeat, the templates against the catalogue's spacers, the figures
against their source files. Without that, "it is in the repository" means only
that it was true once.

---

## D181 — The catalogue described the panel but was not enough to order from

Asked where the report with the sequences to synthesise is, the answer is
`docs/panel/README.md` — and checking it against that question showed it was
incomplete in exactly one way.

It has the seven channels with their sequences and coverage, the alternatives,
the pilot templates and the RT027 discriminant. It had **no reporter**, and no
word on scale or purification. A lab working from it would order 22 oligos, run
the assay, and read nothing: the reporter is the molecule Cas13a cuts.

The reporter was added to the order sheet in D172, where it is a row in a TSV.
That was enough to be *ordered* and not enough to be *read*: the human-readable
catalogue is what someone opens to understand what the panel is, and it did not
mention the thing the readout depends on.

The catalogue now carries a section with the reporter's sequence, chemistry and
readout, the scale and purification for each oligo class, the note that the crRNA
are better made by in vitro transcription than bought as RNA, and the reagents
that are not oligos at all — the RPA kit, the strips, the Cas13a plasmid, T7.

**The shape of this one.** D172 found a missing molecule and put it where the
machine reads. This one is the same omission one layer up: a document can be
correct about everything it mentions and still be unusable for the purpose it
exists for. The test is not "is every statement true" but "could someone do the
thing with only this".

---

## D182 — Completeness check on the README: one module, three findings, two stale counts

Asked whether the README covers every step and everything that was done, the
check was mechanical rather than impressionistic.

**Modules.** Of the 48 numbered modules in `workflow/`, 47 appeared in the
README. The missing one was **16**, which measures coverage per *sequence group*
rather than per clade — the module that exists because *tcdB*'s diversity does
not follow the strain phylogeny (Shen 2020). Now documented.

**Findings.** Of ten results from this session, three were absent: the repeat
restored to the proposal's (D169), the catalogue publishing a stale design
(D178), and the pilot templates built for a design that no longer existed
(D180). The first changed all seven panel sequences and was nowhere in the
README at all.

Rather than listing them as news, they became **three design principles**, since
that is what they are: a prediction does not outrank a published experiment;
every versioned artefact is checked against something recomputed; an empty
result is a failure mode, not an answer. The principles section had six entries
written before this session; it has nine now, and the three new ones were each
learned by getting them wrong.

**Counts.** `alternatives.tsv` holds 42 candidates and the README said 34;
`templates.tsv` holds 9 and the README said 10. Both were correct when written.
A sweep now compares every panel file's row count against the figure the README
gives beside it — the mechanical version of the lesson D179 stated in prose.

---

## D183 — The list of modules outside the run said "two" and listed nine, three of which run

Asked whether the README mentions things that were not used. It does, and the
mentions are worth keeping: *tpiA* is there because D47 replaced it with *gluD*
and the reasoning matters; BADGERS is there because D138 decided against it **on
a measured basis** and names the bench result that would reverse that. A
documented non-use is not clutter — it is the part of the record that stops
someone re-opening a settled question.

What was wrong is the list itself. It opened *"Two modules sit outside
`run_all.sh`"* and then listed nine, in no order, and **three of them — 46, 47,
48 — are in the run**, because this session put them there and the sentence was
never updated. Meanwhile 29, 30 and 31 are outside the run and appeared nowhere.

Rebuilt as four groups, by the reason each module is outside:

- **contrast tools** (29, 30, 31) that measure the panel against someone else's
  method and decide nothing — with module 31 labelled as what it is: not
  independent evidence, since Fu's model trains on the same data ADAPT uses;
- **held in reserve** (37), with what would call for it;
- **large downloads** (41, 42, 38), the first two marked *not optional before
  ordering*, because 41 is what caught the `cdtB` probe in the CdtLoc remnant;
- **figures** (43, 44, 45).

Verified mechanically: the list now holds exactly the modules absent from
`MODULOS`, none of those in it, and nothing missing.

**And three more stale counts**, found by looking for the digits with a hyphen:
*"65-species exclusion set"* in three places, where the set has held 78 species
since it was widened. The earlier sweep corrected `65 species` and missed
`65-species` — a reminder that a search for a stale number only finds the
spellings you thought of.

---
