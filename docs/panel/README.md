# The panel

*Clostridioides difficile* · 22 oligos · published 2026-12-30

These are the oligos the pipeline designed, as they would be ordered. Every figure next to them is measured, and the reasoning behind each choice is in [DECISIONS.md](../DECISIONS.md); the reports in [reports/](../reports/) say how they were validated.

The crRNA are written as RNA, 5'→3', direct repeat followed by spacer. The spacer is the reverse complement of its target, which is what makes it hybridise with the transcript (D01). Forward primers carry the T7 promoter at their 5' end, so the amplicon can be transcribed before Cas13a sees it (D12). Where a channel lists two primers of one kind, both go into the same reaction: the population splits between two variants at that position and each primer covers one (D15).

Before ordering, read §*Before ordering synthesis* in [reports/design_report.md](../reports/design_report.md). On the direct repeat, which is the one oligo shared by every crRNA: it is a genuine natural *L. wadei* repeat of the normal 36 nt length, and its hairpin survives in all eleven constructs, so what remains is to match it against the repeat of whatever LwaCas13a protocol the laboratory has already validated (D08, D74).

## cdtA

*binary toxin, enzymatic component* · 100.0 % of 678 RefSeq genomes carrying the gene

| Oligo | What it is | Length | Chemistry | Sequence |
|---|---|---|---|---|
| `crRNA_cdtA` | guide RNA: direct repeat + 28 nt spacer | 69 | RNA | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACGUACUAAUAAAGUUUGGAUAAGACAGUG` |
| `cdtA_fw1` | forward primer, carries the T7 promoter | 61 | DNA | `AATTCTAATACGACTCACTATAGGGTCCATAGATGCTTTTAAATCAAAATGGGAAGGACAA` |
| `cdtA_rv1` | reverse primer | 32 | DNA | `GCAAATGCACTCATATTCACACTACCAATACT` |

## cdtB

*binary toxin, binding component* · 99.71 % of 683 RefSeq genomes carrying the gene

| Oligo | What it is | Length | Chemistry | Sequence |
|---|---|---|---|---|
| `crRNA_cdtB` | guide RNA: direct repeat + 28 nt spacer | 69 | RNA | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACUUUGUCCAGAACUAUUUUUUGUACCAAA` |
| `cdtB_fw1` | forward primer, carries the T7 promoter | 61 | DNA | `AATTCTAATACGACTCACTATAGGGTCCATTAAATTAGAAACAACACAAGTAAGTGGAAAT` |
| `cdtB_rv1` | reverse primer | 32 | DNA | `ATAGTCTGACCAACTATTTCCTTCTGTTACTA` |

## control_16S

| Oligo | What it is | Length | Chemistry | Sequence |
|---|---|---|---|---|
| `crRNA_16S` | guide RNA: direct repeat + 28 nt spacer | 69 | RNA | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACUCCACUCUCCUCUCCUGCACUCAAGUCU` |
| `16S_fw1` | primer_fw | 61 | DNA | `AATTCTAATACGACTCACTATAGGGTCCACGGCTCAACCGTAGTAAGCTCTTGAAACTGGG` |
| `16S_rv1` | primer_rv | 32 | DNA | `ATATCTACGCATTTCACCGCTACACTAGGAAT` |

## gluD

*species marker, the GDH antigen of clinical screening* · 99.97 % of 2932 RefSeq genomes carrying the gene

| Oligo | What it is | Length | Chemistry | Sequence |
|---|---|---|---|---|
| `crRNA_gluD` | guide RNA: direct repeat + 28 nt spacer | 69 | RNA | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACAUAAAGUUGAUGGAUCUACUAUUAUUCC` |
| `gluD_fw1` | forward primer, carries the T7 promoter | 61 | DNA | `AATTCTAATACGACTCACTATAGGGTCCATAACAGGTATACCATATGGTGGAGGTAAAGGT` |
| `gluD_rv1` | reverse primer | 32 | DNA | `TCCTCTACTTAATCTTTCTAATTCACCTTGAG` |

## tcdA

*toxin A, enterotoxin* · 99.96 % of 2547 RefSeq genomes carrying the gene

| Oligo | What it is | Length | Chemistry | Sequence |
|---|---|---|---|---|
| `crRNA_tcdA` | guide RNA: direct repeat + 28 nt spacer | 69 | RNA | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACAUUAUUUUCUGGGAAUUUAAAUUCUAUU` |
| `tcdA_fw1` | forward primer, carries the T7 promoter | 61 | DNA | `AATTCTAATACGACTCACTATAGGGTCCAACTATAGAAAAAACTTTAAAAGCATCAGATTT` |
| `tcdA_rv1` | reverse primer | 32 | DNA | `CTATTTATTTCTTGTTCTGTCAATTGAGATAG` |

## tcdB

*toxin B, cytotoxin* · 98.59 % of 2553 RefSeq genomes carrying the gene

| Oligo | What it is | Length | Chemistry | Sequence |
|---|---|---|---|---|
| `crRNA_tcdB` | guide RNA: direct repeat + 28 nt spacer | 69 | RNA | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACGCAAUAUAUUCAUCUGUAAAAUAAUAUC` |
| `tcdB_fw1` | forward primer, carries the T7 promoter | 61 | DNA | `AATTCTAATACGACTCACTATAGGGTCCAAGAATCAATAAACTATACTGGTTGGTTAGATT` |
| `tcdB_rv1` | reverse primer | 32 | DNA | `TCAGGATCAAAATAATACTCCTCATCATCAAT` |
| `tcdB_rv2` | reverse primer | 32 | DNA | `TCAGGATCAAAATAATACTCCTCACCATCAAT` |

## tcdC

*negative regulator of the PaLoc* · 99.96 % of 2552 RefSeq genomes carrying the gene

| Oligo | What it is | Length | Chemistry | Sequence |
|---|---|---|---|---|
| `crRNA_tcdC` | guide RNA: direct repeat + 28 nt spacer | 69 | RNA | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACUCAGACAAUUUGCUAUUUAAAGUUUCUA` |
| `tcdC_fw1` | forward primer, carries the T7 promoter | 61 | DNA | `AATTCTAATACGACTCACTATAGGGTCCAAACATCAGTTATAGATTCTCAAAAAACAGAAA` |
| `tcdC_rv1` | reverse primer | 32 | DNA | `TCGTCGTCTTTCATTTTGAACCATGGTTCAGC` |

## Alternatives, if one does not perform

Every candidate that passes the panel's hard filters, in the order the selection criterion ranks them. The first of each gene is the one above; the rest are what to order if it underperforms at the bench. The caveat column is not decoration — a deformed hairpin is a guide that may never load (D52).

| Gene | Order | Rank | Design coverage | At scale | Margin | To keep in mind | crRNA |
|---|---|---|---|---|---|---|---|
| *cdtA* | 1º **←** | 4 | 110/111 | 100.00 % | 7 | — | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACGUACUAAUAAAGUUUGGAUAAGACAGUG` |
| *cdtA* | 2º | 1 | 110/111 | 100.00 % | 8 | hairpin at 36 %; 1 primer(s) with low GC | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACCAGUUAAAUUAGUUGGAAUAGGUUCACG` |
| *cdtA* | 3º | 5 | 111/111 | 100.00 % | 3 | margin at the minimum; 1 primer(s) with low GC | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACAUUUUAAAUUUGCUUCCAUGAUUUAAAA` |
| *cdtA* | 4º | 2 | 111/111 | 99.72 % | 8 | hairpin at 0 %; 1 primer(s) with low GC; homopolymer of 6 in a primer; homopolymer of 5 in the spacer | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACUUUCAGAUCUUUCAAGUUUUUGCUCUAU` |
| *cdtA* | 5º | 3 | 104/111 | 94.47 % | 7 | 2 primer(s) with low GC; homopolymer of 5 in a primer | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACGUACUUACAUUGUUAGUAUUUGUAUAUG` |
| *cdtB* | 1º **←** | 2 | 112/112 | 99.58 % | 8 | 1 primer(s) with low GC; homopolymer of 6 in the spacer | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACUUUGUCCAGAACUAUUUUUUGUACCAAA` |
| *cdtB* | 2º | 8 | 112/112 | 99.30 % | 6 | 1 primer(s) with low GC | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACCAUAUGAAUCUGGUAUAUUAUCAUUAUC` |
| *cdtB* | 3º | 3 | 112/112 | 99.58 % | 7 | 1 primer(s) with low GC | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACCUGGAGUAAUUGCAUAUAUUCUUAAUUU` |
| *cdtB* | 4º | 4 | 112/112 | 99.72 % | 9 | 2 primer(s) with low GC; homopolymer of 5 in a primer | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACUCCAGAAUAUUGUAAAGUAGCUUCAACU` |
| *cdtB* | 5º | 6 | 112/112 | 99.44 % | 8 | 2 primer(s) with low GC; homopolymer of 5 in a primer | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACCUCUGGAAACAGUUUUACCUUGAUCAGU` |
| *cdtB* | 6º | 7 | 112/112 | 99.72 % | 4 | — | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACGUAAUAUCUAACAUUUGCAUUUAUAUAU` |
| *cdtB* | 7º | 1 | 112/112 | 96.20 % | 9 | hairpin at 36 %; 1 primer(s) with low GC; homopolymer of 5 in a primer | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACUAUGGAUCUCCAGCAGUAUUUGACUCUA` |
| *cdtB* | 8º | 5 | 105/112 | 94.51 % | 6 | 2 primer(s) with low GC; homopolymer of 5 in a primer; homopolymer of 5 in the spacer | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACGUUUAACAUUAUAUAUCUUUUUAUCAGA` |
| *cdtB* | 9º | 9 | 105/112 | 94.65 % | 7 | hairpin at 36 %; 2 primer(s) with low GC; homopolymer of 5 in a primer | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACAUCCUUGUUCUGGUACCAAAUAAUCCGU` |
| *cdtB* | 10º | 10 | 68/112 | 56.34 % | 7 | 1 primer(s) with low GC | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACUCAAGUAUUUCAGGAGUACUAUUUAGCU` |
| *gluD* | 1º **←** | 2 | 329/329 | 99.97 % | 4 | — | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACAUAAAGUUGAUGGAUCUACUAUUAUUCC` |
| *gluD* | 2º | 1 | 329/329 | 99.97 % | 4 | 1 primer(s) with low GC | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACCUAAUGCAGCUGGUAUUACUAUAUCAAC` |
| *gluD* | 3º | 3 | 329/329 | 99.90 % | 3 | margin at the minimum; homopolymer of 6 in the spacer | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACCACAUGCAUUUUUUACUUGAGAUUGCGC` |
| *gluD* | 4º | 4 | 289/329 | 89.78 % | 6 | — | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACAACAGCAACACCAAAUCCAGUAGCAGCU` |
| *tcdA* | 1º **←** | 2 | 242/242 | 99.93 % | 6 | 2 primer(s) with low GC; homopolymer of 6 in a primer | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACAUUAUUUUCUGGGAAUUUAAAUUCUAUU` |
| *tcdA* | 2º | 3 | 242/242 | 99.93 % | 8 | 1 primer(s) with low GC; homopolymer of 5 in a primer | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACAGCGAGCUUCUGGCAUAAAACCUACUUG` |
| *tcdA* | 3º | 1 | 242/242 | 99.96 % | 4 | 2 primer(s) with low GC; homopolymer of 6 in a primer | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACUUAUUGAUUUGAGAUUUAUAAUAAUUUA` |
| *tcdA* | 4º | 7 | 242/242 | 99.59 % | 4 | 1 primer(s) with low GC | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACUUUAUUAUUGUCACAAAUAAAUUCUACA` |
| *tcdA* | 5º | 10 | 242/242 | 99.34 % | 4 | hairpin at 0 %; 1 primer(s) with low GC | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACAGUAUAGUUUUAUACUCAUUUUCUCUUG` |
| *tcdA* | 6º | 5 | 242/242 | 90.72 % | 6 | 1 primer(s) with low GC; homopolymer of 5 in a primer; homopolymer of 6 in the spacer | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACUCUAUUUUUUACUUGUUCUAUUACUAGG` |
| *tcdA* | 7º | 4 | 242/242 | 89.72 % | 8 | — | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACAUAGCAGUGUCAGGAUUGAAAUAAUACU` |
| *tcdA* | 8º | 9 | 211/242 | 89.43 % | 5 | 1 primer(s) with low GC; homopolymer of 6 in a primer | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACUUCAUCUUUACCAUGUCCAAUAAAGGUU` |
| *tcdA* | 9º | 6 | 204/242 | 87.85 % | 3 | hairpin at 36 %; margin at the minimum; 1 primer(s) with low GC; homopolymer of 5 in the spacer | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACAUACUAUUUUUAGGAUUUUUAGAAAAUA` |
| *tcdA* | 10º | 8 | 178/242 | 87.55 % | 6 | hairpin at 0 % | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACGUCUAGAUAUUGUUUUAAAUAAAUCAGA` |
| *tcdB* | 1º | 9 | 273/274 | 99.89 % | 4 | hairpin at 91 %; 4 primer(s) with low GC | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACUGAAGAUAUAUCUCCAGAAUCAUCUAAA` |
| *tcdB* | 2º **←** | 7 | 271/274 | 98.64 % | 5 | 1 primer(s) with low GC | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACGCAAUAUAUUCAUCUGUAAAAUAAUAUC` |
| *tcdB* | 3º | 10 | 266/274 | 98.68 % | 4 | 4 primer(s) with low GC | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACUGAUUUAGAUAAUAAAUCAACUUCUAUA` |
| *tcdB* | 4º | 3 | 272/274 | 97.94 % | 5 | 1 primer(s) with low GC | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACAAUACUCUAUUUGGAGCAUUAGGUAAUA` |
| *tcdB* | 5º | 5 | 257/274 | 90.74 % | 8 | 2 primer(s) with low GC | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACCUUGACUUAUAGAUGGCAUUAAUUCUGA` |
| *tcdB* | 6º | 4 | 256/274 | 89.38 % | 5 | 3 primer(s) with low GC; homopolymer of 5 in a primer; homopolymer of 5 in the spacer | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACAAAAACAUUAACAUUAUAAUCACUAUUU` |
| *tcdB* | 7º | 1 | 237/274 | 87.39 % | 5 | 1 primer(s) with low GC | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACGUAUUUAAACCAGUACUAAAUAAUUGAG` |
| *tcdB* | 8º | 8 | 207/274 | 86.18 % | 7 | 2 primer(s) with low GC | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACAGUGUAUUAGCUGGGGCAAAAUAUUUAA` |
| *tcdB* | 9º | 6 | 221/274 | 79.41 % | 5 | hairpin at 91 %; 1 primer(s) with low GC; homopolymer of 5 in a primer | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACAUCUAUAUUUGAAAUAACAUUUAUCUCA` |
| *tcdB* | 10º | 2 | 74/274 | 14.67 % | 5 | — | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACCUGUUAAAUUUACUGCCAUUAUACCUAU` |
| *tcdC* | 1º **←** | 1 | 269/269 | 99.96 % | 5 | 1 primer(s) with low GC; homopolymer of 6 in a primer | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACUCAGACAAUUUGCUAUUUAAAGUUUCUA` |
| *tcdC* | 2º | 2 | 269/269 | 99.82 % | 6 | hairpin at 0 %; 1 primer(s) with low GC; homopolymer of 5 in the spacer | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACUUUUACCUUUUUGUACUUAUAAUCAUCA` |
| *tcdC* | 3º | 3 | 233/269 | 88.49 % | 6 | 1 primer(s) with low GC; homopolymer of 6 in the spacer | `GGGGAUUUAGACUACCCCAAAAACGAAGGGGGGACUAAAACGAAGGAGUUAUUGAUUUUUUAUAACUAC` |

Primers for each alternative are in [alternatives.tsv](alternatives.tsv).

## The reporter, and what to tell the synthesis house

The panel detects nothing on its own: Cas13a cuts a reporter, and the reporter is what the instrument or the strip reads. **One serves the whole panel**, not one per channel.

| | |
|---|---|
| Sequence | `/56-FAM/mArArU rGrGrC mAmArA rUrGrG rCmA/3Bio/` |
| Chemistry | RNA with 2'-O-methyl positions, FAM at the 5' end, biotin at the 3' |
| Length | 14 nt |
| Reads with | HybriDetect lateral-flow strips (Milenia Biotec), or fluorescence |

It is the sequence the funded proposal specifies, quoted in [../proyecto/especificaciones.md](../proyecto/especificaciones.md).

**Scale and purification.** The primers are ordinary DNA oligos: 100 nmol, desalted. The crRNA are 69 nt of RNA, which is expensive to synthesise chemically; [hoja_de_pedido.tsv](hoja_de_pedido.tsv) carries, for each one, the DNA template to transcribe it in vitro instead — the route this group's own 2024 paper used, with a minimal T7 promoter that leaves the crRNA exactly as designed (D165, D169). The reporter is RNA and needs HPLC.

**Also needed, and not oligos:** the TwistAmp Basic RT kit (TwistDx), HybriDetect strips (Milenia Biotec), purified *lw*Cas13a from pC013-huLwCas13a (Addgene #90097), and T7 polymerase for the transcription.

## Synthetic templates for the pilot

Double-stranded DNA with its own T7 promoter, to be transcribed in vitro. They are RNA and not DNA on purpose: a DNA control would enter the reaction **after** reverse transcription and leave the first step of the assay unvalidated (D25). Two of them are what decide whether the design works — the allele negative, identical to its positive but for the single discriminating base, and the species negative, built from the homologous region of *P. sordellii*.

| Template | For | Length | Transcript | Verdict |
|---|---|---|---|---|
| `POS_cdtA` | cdtA | 173 nt | 144 nt | ok |
| `POS_cdtB` | cdtB | 171 nt | 142 nt | ok |
| `POS_gluD` | gluD | 171 nt | 142 nt | ok |
| `POS_tcdA` | tcdA | 171 nt | 142 nt | ok |
| `POS_tcdB` | tcdB | 202 nt | 173 nt | ok |
| `POS_tcdC` | tcdC | 172 nt | 143 nt | ok |
| `POS_tcdC_RT027` | tcdC_RT027 | 217 nt | 188 nt | ok |
| `NEG_tcdC_noRT027` | tcdC_RT027 | 217 nt | 188 nt | ok |
| `POS_control_16S` | control_16S | 171 nt | 142 nt | ok |

Sequences in [templates.tsv](templates.tsv). They do not fix the positivity threshold; they are what lets the pilot measure it.

## The ribotype 027 discriminant

ADAPT does not produce this one: it is built by hand, on the position-524 deletion, with the difference from the wild-type allele at spacer position 3 and a **synthetic mismatch at position 5** that matches neither natural variant (D05). One mismatch against its own allele, 2 against the other.

Its mismatch sits in region 5-8, the HEPN nuclease switch, which is why it discriminates and also why it lowers the signal of its own target. If that signal is weak in the pilot, this position is the first thing to move (D40). Sequences in [rt027_discriminant.tsv](rt027_discriminant.tsv).

## What it was designed on

The 329 assemblies, with accession, strain, country, collection date, host, BioSample and clade, in [strains.tsv](strains.tsv). The genomes themselves are not in this repository: they are gigabytes that NCBI serves, and the accessions plus the download date in the provenance manifest are what makes the figures reproducible (D43).

## How to cite

If you use this panel, cite this repository — <https://github.com/omicsoldier/sherlock_v2> — and the project it belongs to; both are in the main [README](../../README.md), along with ADAPT and the SHERLOCK platform papers the design rests on.

The design is computational. It has not been validated at the bench: the limit of detection, the sensitivity and the specificity are unknown until someone measures them, and the caveats in [../reports/design_report.md](../reports/design_report.md) apply to whoever picks it up.

