# The panel

*Clostridioides difficile* · 24 oligos · published 2026-12-29

These are the oligos the pipeline designed, as they would be ordered. Every figure next to them is measured, and the reasoning behind each choice is in [DECISIONS.md](../DECISIONS.md); the reports in [reports/](../reports/) say how they were validated.

The crRNA are written as RNA, 5'→3', direct repeat followed by spacer. The spacer is the reverse complement of its target, which is what makes it hybridise with the transcript (D01). Forward primers carry the T7 promoter at their 5' end, so the amplicon can be transcribed before Cas13a sees it (D12). Where a channel lists two primers of one kind, both go into the same reaction: the population splits between two variants at that position and each primer covers one (D15).

Before ordering, read §*Before ordering synthesis* in [reports/design_report.md](../reports/design_report.md). On the direct repeat, which is the one oligo shared by every crRNA: it is a genuine natural *L. wadei* repeat of the normal 36 nt length, and its hairpin survives in all eleven constructs, so what remains is to match it against the repeat of whatever LwaCas13a protocol the laboratory has already validated (D08, D74).

## cdtA

*binary toxin, enzymatic component* · 100.0 % of 17 RefSeq genomes carrying the gene

| Oligo | What it is | Length | Chemistry | Sequence |
|---|---|---|---|---|
| `crRNA_cdtA` | guide RNA: direct repeat + 28 nt spacer | 64 | RNA | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACCAGUUAAAUUAGUUGGAAUAGGUUCACG` |
| `cdtA_crRNA_b` | second guide RNA of the channel, same amplicon | 64 | RNA | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACUUAAUGCAUUUUCAAUGUUUGUGAUUUU` |
| `cdtA_fw1` | forward primer, carries the T7 promoter | 61 | DNA | `AATTCTAATACGACTCACTATAGGGTCCACTAAAATCACAAACATTGAAAATGCATTAAAA` |
| `cdtA_rv1` | reverse primer | 32 | DNA | `ACCAAATTCTTGAGGACCAGATCTTCTATATA` |

## cdtB

*binary toxin, binding component* · 94.12 % of 17 RefSeq genomes carrying the gene

| Oligo | What it is | Length | Chemistry | Sequence |
|---|---|---|---|---|
| `crRNA_cdtB` | guide RNA: direct repeat + 28 nt spacer | 64 | RNA | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACCAUAUGAAUCUGGUAUAUUAUCAUUAUC` |
| `cdtB_crRNA_b` | second guide RNA of the channel, same amplicon | 64 | RNA | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACUUUCCACUUACUUGUGUUGUUUCUAAUU` |
| `cdtB_fw1` | forward primer, carries the T7 promoter | 61 | DNA | `AATTCTAATACGACTCACTATAGGGTCCATGTCTGATTGGGAAGACGAAGATTTGGATACA` |
| `cdtB_rv1` | reverse primer | 32 | DNA | `AATTAAGTCCTTAATAGTATATCCATTTCGTT` |

## gluD

*species marker, the GDH antigen of clinical screening* · 100.0 % of 60 RefSeq genomes carrying the gene

| Oligo | What it is | Length | Chemistry | Sequence |
|---|---|---|---|---|
| `crRNA_gluD` | guide RNA: direct repeat + 28 nt spacer | 64 | RNA | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACAUAAAGUUGAUGGAUCUACUAUUAUUCC` |
| `gluD_fw1` | forward primer, carries the T7 promoter | 61 | DNA | `AATTCTAATACGACTCACTATAGGGTCCATAACAGGTATACCATATGGTGGAGGTAAAGGT` |
| `gluD_rv1` | reverse primer | 32 | DNA | `TCCTCTACTTAATCTTTCTAATTCACCTTGAG` |

## tcdA

*toxin A, enterotoxin* · 100.0 % of 59 RefSeq genomes carrying the gene

| Oligo | What it is | Length | Chemistry | Sequence |
|---|---|---|---|---|
| `crRNA_tcdA` | guide RNA: direct repeat + 28 nt spacer | 64 | RNA | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACAGCGAGCUUCUGGCAUAAAACCUACUUG` |
| `tcdA_crRNA_b` | second guide RNA of the channel, same amplicon | 64 | RNA | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACUAAGCUCCUGGACCACUUAAACUUAUUG` |
| `tcdA_fw1` | forward primer, carries the T7 promoter | 61 | DNA | `AATTCTAATACGACTCACTATAGGGTCCACTATGTTTTTAACAAAAATAGCACCATACTTA` |
| `tcdA_rv1` | reverse primer | 32 | DNA | `CATAAGCTCCTGGACCACTTAAACTTATTGTG` |

## tcdB

*toxin B, cytotoxin* · 100.0 % of 59 RefSeq genomes carrying the gene

| Oligo | What it is | Length | Chemistry | Sequence |
|---|---|---|---|---|
| `crRNA_tcdB` | guide RNA: direct repeat + 28 nt spacer | 64 | RNA | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACGCAAUAUAUUCAUCUGUAAAAUAAUAUC` |
| `tcdB_crRNA_b` | second guide RNA of the channel, same amplicon | 64 | RNA | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACCAGGAUCAAAAUAAUACUCCUCACCAUC` |
| `tcdB_fw1` | forward primer, carries the T7 promoter | 61 | DNA | `AATTCTAATACGACTCACTATAGGGTCCAAGAATCAATAAACTATACTGGTTGGTTAGATT` |
| `tcdB_rv1` | reverse primer | 32 | DNA | `TCAGGATCAAAATAATACTCCTCATCATCAAT` |
| `tcdB_rv2` | reverse primer | 32 | DNA | `TCAGGATCAAAATAATACTCCTCACCATCAAT` |

## tcdC

*negative regulator of the PaLoc* · 100.0 % of 59 RefSeq genomes carrying the gene

| Oligo | What it is | Length | Chemistry | Sequence |
|---|---|---|---|---|
| `crRNA_tcdC` | guide RNA: direct repeat + 28 nt spacer | 64 | RNA | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACUCAGACAAUUUGCUAUUUAAAGUUUCUA` |
| `tcdC_crRNA_b` | second guide RNA of the channel, same amplicon | 64 | RNA | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACUCGUCUUUCAUUUUGAACCAUGGUUCAG` |
| `tcdC_fw1` | forward primer, carries the T7 promoter | 61 | DNA | `AATTCTAATACGACTCACTATAGGGTCCAAACATCAGTTATAGATTCTCAAAAAACAGAAA` |
| `tcdC_rv1` | reverse primer | 32 | DNA | `TCGTCGTCTTTCATTTTGAACCATGGTTCAGC` |

## Alternatives, if one does not perform

Every candidate that passes the panel's hard filters, in the order the selection criterion ranks them. The first of each gene is the one above; the rest are what to order if it underperforms at the bench. The caveat column is not decoration — a deformed hairpin is a guide that may never load (D52).

| Gene | Order | Rank | Design coverage | At scale | Margin | To keep in mind | crRNA |
|---|---|---|---|---|---|---|---|
| *cdtA* | 1º **←** | 1 | 110/111 | 100.00 % | 8 | 1 primer(s) with low GC | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACCAGUUAAAUUAGUUGGAAUAGGUUCACG` |
| *cdtA* | 2º | 4 | 110/111 | 100.00 % | 7 | hairpin at 44 % | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACGUACUAAUAAAGUUUGGAUAAGACAGUG` |
| *cdtA* | 3º | 3 | 104/111 | 100.00 % | 7 | 2 primer(s) with low GC; homopolymer of 5 in a primer | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACGUACUUACAUUGUUAGUAUUUGUAUAUG` |
| *cdtA* | 4º | 5 | 111/111 | 100.00 % | 3 | margin at the minimum; 1 primer(s) with low GC | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACAUUUUAAAUUUGCUUCCAUGAUUUAAAA` |
| *cdtA* | 5º | 2 | 111/111 | 92.31 % | 8 | hairpin at 44 %; 1 primer(s) with low GC; homopolymer of 6 in a primer; homopolymer of 5 in the spacer | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACUUUCAGAUCUUUCAAGUUUUUGCUCUAU` |
| *cdtB* | 1º **←** | 8 | 112/112 | 100.00 % | 6 | 1 primer(s) with low GC | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACCAUAUGAAUCUGGUAUAUUAUCAUUAUC` |
| *cdtB* | 2º | 1 | 112/112 | 100.00 % | 9 | 1 primer(s) with low GC; homopolymer of 5 in a primer | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACUAUGGAUCUCCAGCAGUAUUUGACUCUA` |
| *cdtB* | 3º | 6 | 112/112 | 100.00 % | 8 | hairpin at 44 %; 2 primer(s) with low GC; homopolymer of 5 in a primer | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACCUCUGGAAACAGUUUUACCUUGAUCAGU` |
| *cdtB* | 4º | 7 | 112/112 | 100.00 % | 4 | — | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACGUAAUAUCUAACAUUUGCAUUUAUAUAU` |
| *cdtB* | 5º | 2 | 112/112 | 92.31 % | 8 | 1 primer(s) with low GC; homopolymer of 6 in the spacer | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACUUUGUCCAGAACUAUUUUUUGUACCAAA` |
| *cdtB* | 6º | 3 | 112/112 | 92.31 % | 7 | 1 primer(s) with low GC | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACCUGGAGUAAUUGCAUAUAUUCUUAAUUU` |
| *cdtB* | 7º | 4 | 112/112 | 92.31 % | 9 | 2 primer(s) with low GC; homopolymer of 5 in a primer | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACUCCAGAAUAUUGUAAAGUAGCUUCAACU` |
| *cdtB* | 8º | 5 | 105/112 | 92.31 % | 6 | 2 primer(s) with low GC; homopolymer of 5 in a primer; homopolymer of 5 in the spacer | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACGUUUAACAUUAUAUAUCUUUUUAUCAGA` |
| *cdtB* | 9º | 9 | 105/112 | 92.31 % | 9 | hairpin at 44 %; 2 primer(s) with low GC; homopolymer of 5 in a primer | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACAUCCUUGUUCUGGUACCAAAUAAUCCGU` |
| *cdtB* | 10º | 10 | 68/112 | 92.31 % | 7 | 1 primer(s) with low GC | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACUCAAGUAUUUCAGGAGUACUAUUUAGCU` |
| *gluD* | 1º **←** | 2 | 329/329 | 100.00 % | 4 | — | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACAUAAAGUUGAUGGAUCUACUAUUAUUCC` |
| *gluD* | 2º | 1 | 329/329 | 100.00 % | 4 | hairpin at 44 %; 1 primer(s) with low GC | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACCUAAUGCAGCUGGUAUUACUAUAUCAAC` |
| *gluD* | 3º | 3 | 329/329 | 100.00 % | 3 | margin at the minimum; homopolymer of 6 in the spacer | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACCACAUGCAUUUUUUACUUGAGAUUGCGC` |
| *gluD* | 4º | 4 | 289/329 | 95.00 % | 6 | — | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACAACAGCAACACCAAAUCCAGUAGCAGCU` |
| *tcdA* | 1º **←** | 3 | 242/242 | 100.00 % | 8 | 1 primer(s) with low GC; homopolymer of 5 in a primer | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACAGCGAGCUUCUGGCAUAAAACCUACUUG` |
| *tcdA* | 2º | 2 | 242/242 | 100.00 % | 6 | 2 primer(s) with low GC; homopolymer of 6 in a primer | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACAUUAUUUUCUGGGAAUUUAAAUUCUAUU` |
| *tcdA* | 3º | 7 | 242/242 | 100.00 % | 4 | 1 primer(s) with low GC | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACUUUAUUAUUGUCACAAAUAAAUUCUACA` |
| *tcdA* | 4º | 10 | 242/242 | 100.00 % | 4 | 1 primer(s) with low GC | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACAGUAUAGUUUUAUACUCAUUUUCUCUUG` |
| *tcdA* | 5º | 4 | 242/242 | 97.50 % | 8 | — | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACAUAGCAGUGUCAGGAUUGAAAUAAUACU` |
| *tcdA* | 6º | 9 | 211/242 | 97.50 % | 5 | 1 primer(s) with low GC; homopolymer of 6 in a primer | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACUUCAUCUUUACCAUGUCCAAUAAAGGUU` |
| *tcdA* | 7º | 6 | 204/242 | 97.50 % | 3 | hairpin at 44 %; margin at the minimum; 1 primer(s) with low GC; homopolymer of 5 in the spacer | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACAUACUAUUUUUAGGAUUUUUAGAAAAUA` |
| *tcdA* | 8º | 8 | 178/242 | 72.50 % | 3 | hairpin at 44 %; margin at the minimum | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACGUCUAGAUAUUGUUUUAAAUAAAUCAGA` |
| *tcdB* | 1º | 10 | 266/274 | 100.00 % | 4 | 4 primer(s) with low GC | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACUGAUUUAGAUAAUAAAUCAACUUCUAUA` |
| *tcdB* | 2º | 3 | 272/274 | 100.00 % | 3 | margin at the minimum; 1 primer(s) with low GC | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACAAUACUCUAUUUGGAGCAUUAGGUAAUA` |
| *tcdB* | 3º **←** | 7 | 271/274 | 100.00 % | 3 | margin at the minimum; 1 primer(s) with low GC | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACGCAAUAUAUUCAUCUGUAAAAUAAUAUC` |
| *tcdB* | 4º | 8 | 207/274 | 72.50 % | 7 | 2 primer(s) with low GC | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACAGUGUAUUAGCUGGGGCAAAAUAUUUAA` |
| *tcdC* | 1º **←** | 1 | 269/269 | 100.00 % | 5 | 1 primer(s) with low GC; homopolymer of 6 in a primer | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACUCAGACAAUUUGCUAUUUAAAGUUUCUA` |
| *tcdC* | 2º | 2 | 269/269 | 100.00 % | 6 | hairpin at 0 %; 1 primer(s) with low GC; homopolymer of 5 in the spacer | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACUUUUACCUUUUUGUACUUAUAAUCAUCA` |
| *tcdC* | 3º | 3 | 233/269 | 97.50 % | 6 | 1 primer(s) with low GC; homopolymer of 6 in the spacer | `GAUUUAGACUACCCCAAAAACGAAGGGGACUAAAACGAAGGAGUUAUUGAUUUUUUAUAACUAC` |

Primers for each alternative are in [alternatives.tsv](alternatives.tsv).

## Synthetic templates for the pilot

Double-stranded DNA with its own T7 promoter, to be transcribed in vitro. They are RNA and not DNA on purpose: a DNA control would enter the reaction **after** reverse transcription and leave the first step of the assay unvalidated (D25). Two of them are what decide whether the design works — the allele negative, identical to its positive but for the single discriminating base, and the species negative, built from the homologous region of *P. sordellii*.

| Template | For | Length | Transcript | Verdict |
|---|---|---|---|---|
| `POS_cdtA` | cdtA | 171 nt | 142 nt | ok |
| `POS_cdtB` | cdtB | 171 nt | 142 nt | ok |
| `POS_gluD` | gluD | 171 nt | 142 nt | ok |
| `POS_tcdA` | tcdA | 172 nt | 143 nt | ok |
| `POS_tcdB` | tcdB | 202 nt | 173 nt | ok |
| `POS_tcdC` | tcdC | 172 nt | 143 nt | ok |
| `POS_tcdC_RT027` | tcdC_RT027 | 217 nt | 188 nt | ok |
| `NEG_tcdC_noRT027` | tcdC_RT027 | 217 nt | 188 nt | ok |
| `NEG_tcdB_sordellii` | tcdB | 351 nt | 322 nt | ok |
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

