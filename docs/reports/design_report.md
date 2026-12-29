# crRNA panel for toxigenic *Clostridioides difficile*

Generated on 2026-12-29 by the sherlock_v2 pipeline. Every figure in this report comes from a check against the downloaded genomes, not from an unverified prediction.

## Summary: one candidate per gene

| Gene | Role | Rank | Coverage | Margin | Amplicon | Activity |
|---|---|---|---|---|---|---|
| cdtA | binary toxin, enzymatic component | 1 | 110/111 (99.1 %) | 8 | 92 nt | 3.4567 |
| cdtB | binary toxin, binding component | 2 | 112/112 (100.0 %) | 8 | 92 nt | 3.5027 |
| gluD | species marker, the GDH antigen of clinical screening | 2 | 329/329 (100.0 %) | 4 | 92 nt | 3.408 |
| tcdA | toxin A, enterotoxin | 3 | 242/242 (100.0 %) | 8 | 93 nt | 3.5758 |
| tcdB | toxin B, cytotoxin | 7 | 271/274 (98.91 %) | 5 | 123 nt | 3.403 |
| tcdC | negative regulator of the PaLoc | 1 | 269/269 (100.0 %) | 5 | 93 nt | 3.4499 |

**Coverage**: isolates of the set in which the spacer appears without a single mismatch. **Margin**: minimum mismatches against the 78 non-target species of the exclusion database; the higher the better. A margin of 0 means the crRNA does not tell the species apart on its own.


## Map of the targets along each gene

```
  cdtA  1──────────────────────────────────────────────────────────────1392
                 *                                                       rank  2 pos   229  cov   111/111  margin  8
                                     *                                   rank  3 pos   653  cov   104/111  margin  7
                                                    *                    rank  1 pos  1000  cov   110/111  margin  8
                                                           *             rank  4 pos  1139  cov   110/111  margin  7
                                                                  *      rank  5 pos  1295  cov   111/111  margin  3

  cdtB  1──────────────────────────────────────────────────────────────2631
                       *                                                 rank  8 pos   664  cov   112/112  margin  6
                          *                                              rank  1 pos   785  cov   112/112  margin  9
                              *                                          rank  6 pos   949  cov   112/112  margin  8
                                   *                                     rank  7 pos  1161  cov   112/112  margin  4
                                          *                              rank  2 pos  1459  cov   112/112  margin  8
                                                  *                      rank  5 pos  1786  cov   105/112  margin  6
                                                         *               rank  9 pos  2083  cov   105/112  margin  7
                                                            *            rank 10 pos  2219  cov    68/112  margin  7
                                                                 *       rank  4 pos  2415  cov   112/112  margin  9
                                                                     *   rank  3 pos  2569  cov   112/112  margin  7

  gluD  1──────────────────────────────────────────────────────────────1266
        *                                                                rank  3 pos    34  cov   329/329  margin  3
                       *                                                 rank  2 pos   325  cov   329/329  margin  4
                                   *                                     rank  4 pos   564  cov   289/329  margin  6
                                                   *                     rank  1 pos   877  cov   329/329  margin  4
                                                              *          rank  5 pos  1107  cov   327/329  margin  2
                                                                   #     rank  6 pos  1205  cov   328/329  margin  3

  tcdA  1──────────────────────────────────────────────────────────────8133
       *                                                                 rank 10 pos    53  cov   242/242  margin  4
           *                                                             rank  1 pos   557  cov   242/242  margin  4
             *                                                           rank  8 pos   880  cov   178/242  margin  6
                *                                                        rank  5 pos  1188  cov   242/242  margin  6
                 *                                                       rank  3 pos  1360  cov   242/242  margin  8
                  *                                                      rank  2 pos  1491  cov   242/242  margin  6
                     *                                                   rank  6 pos  1796  cov   204/242  margin  3
                      *                                                  rank  9 pos  1950  cov   211/242  margin  5
                                             *                           rank  7 pos  4854  cov   242/242  margin  4
                                                     *                   rank  4 pos  5921  cov   242/242  margin  8

  tcdB  1──────────────────────────────────────────────────────────────7101
          *                                                              rank  4 pos   363  cov   256/274  margin  5
                          *                                              rank  5 pos  2170  cov   257/274  margin  8
                             *                                           rank  6 pos  2472  cov   221/274  margin  5
                                 *                                       rank  1 pos  2972  cov   237/274  margin  5
                                   *                                     rank  2 pos  3190  cov    74/274  margin  5
                                        *                                rank  3 pos  3662  cov   272/274  margin  5
                                             *                           rank 10 pos  4245  cov   266/274  margin  4
                                                   *                     rank  9 pos  4986  cov   273/274  margin  4
                                                          *              rank  8 pos  5714  cov   207/274  margin  7
                                                                      *  rank  7 pos  6995  cov   271/274  margin  5

  tcdC  1──────────────────────────────────────────────────────────────680
                           *                                             rank  1 pos   217  cov   269/269  margin  5
                                             *                           rank  2 pos   413  cov   269/269  margin  6
                                                         *               rank  3 pos   532  cov   233/269  margin  6

```

`*` eligible candidate · `#` flagged as risky by module 08

## Panel sequences

Not repeated here, because they have a place of their own: the oligos are published in [`../panel/`](../panel/), with the alternatives for every gene beside them (D61). What this report carries is the reasoning — positions, coverages, margins, and why each candidate was kept or dropped.

## The recommended panel

The project commits to 4 crRNA. In order of justification (D06):

| # | Target | Role | Verification |
|---|---|---|---|
| 1 | **tcdB** | toxin B, cytotoxin | 271/274 isolates, margin 5 |
| 2 | **tcdA** | toxin A, enterotoxin | 242/242 isolates, margin 8 |
| 3 | **control_16S** | reaction control (species confirmation withdrawn, D33) | 320/320 genomes — universal primers: si; amplicon 92 nt |
| 4 | **tcdC_RT027** | discriminates ribotype 027 | 67/67 of the group, 202/202 of the rest — site at position 524, 1 mismatch against its own allele and 2 against the other |
| 5 | cdtB *(beyond the 4)* | binary toxin, binding component | 112/112 isolates, margin 8 |
| 6 | cdtA *(beyond the 4)* | binary toxin, enzymatic component | 110/111 isolates, margin 8 |
| 7 | tcdC *(beyond the 4)* | negative regulator of the PaLoc | 269/269 isolates, margin 5 |

## Eligible candidates per gene

**Every** candidate that passes the hard filters is listed, not a fixed number: how many there are is itself a fact about the gene, and capping the list at three hid that *tcdC* has no more than three while *cdtB* has ten. Order of preference follows the panel's own criterion: coverage at scale, specificity margin, repeat hairpin, primer composition. The sequences are in [`../panel/alternatives.tsv`](../panel/alternatives.tsv).

| Gene | Order | Rank | Design coverage | At scale | Margin | Amplicones espurios | Horquilla | Actividad | A tener en cuenta |
|---|---|---|---|---|---|---|---|---|---|
| cdtA | 1º **←** | 1 | 110/111 | 100.00 % | 8 | 0 | 100 % | 3.4567 | 1 primer(s) with low GC |
| cdtA | 2º | 4 | 110/111 | 100.00 % | 7 | 0 | 44 % | 3.4014 | hairpin at 44 % |
| cdtA | 3º | 5 | 111/111 | 100.00 % | 3 | 0 | 100 % | 3.4825 | margin at the minimum; 1 primer(s) with low GC |
| cdtA | 4º | 2 | 111/111 | 99.72 % | 8 | 0 | 44 % | 3.4656 | hairpin at 44 %; 1 primer(s) with low GC; homopolymer of 6 in a primer; homopolymer of 5 in the spacer |
| cdtA | 5º | 3 | 104/111 | 94.21 % | 7 | 0 | 100 % | 3.4185 | 2 primer(s) with low GC; homopolymer of 5 in a primer |
| cdtB | 1º **←** | 2 | 112/112 | 99.59 % | 8 | 0 | 100 % | 3.5027 | 1 primer(s) with low GC; homopolymer of 6 in the spacer |
| cdtB | 2º | 3 | 112/112 | 99.59 % | 7 | 0 | 100 % | 3.5004 | 1 primer(s) with low GC |
| cdtB | 3º | 4 | 112/112 | 99.73 % | 9 | 0 | 100 % | 3.4843 | 2 primer(s) with low GC; homopolymer of 5 in a primer |
| cdtB | 4º | 8 | 112/112 | 99.32 % | 6 | 0 | 100 % | 3.4316 | 1 primer(s) with low GC |
| cdtB | 5º | 6 | 112/112 | 99.45 % | 8 | 0 | 44 % | 3.5174 | hairpin at 44 %; 2 primer(s) with low GC; homopolymer of 5 in a primer |
| cdtB | 6º | 7 | 112/112 | 99.73 % | 4 | 0 | 100 % | 3.459 | — |
| cdtB | 7º | 1 | 112/112 | 96.30 % | 9 | 0 | 100 % | 3.5214 | 1 primer(s) with low GC; homopolymer of 5 in a primer |
| cdtB | 8º | 5 | 105/112 | 94.38 % | 6 | 0 | 100 % | 3.4688 | 2 primer(s) with low GC; homopolymer of 5 in a primer; homopolymer of 5 in the spacer |
| cdtB | 9º | 9 | 105/112 | 94.52 % | 7 | 0 | 44 % | 3.5599 | hairpin at 44 %; 2 primer(s) with low GC; homopolymer of 5 in a primer |
| cdtB | 10º | 10 | 68/112 | 56.58 % | 7 | 0 | 100 % | 3.3826 | 1 primer(s) with low GC |
| gluD | 1º **←** | 2 | 329/329 | 99.97 % | 4 | 0 | 100 % | 3.408 | — |
| gluD | 2º | 1 | 329/329 | 99.97 % | 4 | 0 | 44 % | 3.5202 | hairpin at 44 %; 1 primer(s) with low GC |
| gluD | 3º | 3 | 329/329 | 99.91 % | 3 | 0 | 100 % | 3.2244 | margin at the minimum; homopolymer of 6 in the spacer |
| gluD | 4º | 4 | 289/329 | 89.77 % | 6 | 1 | 100 % | 3.2371 | — |
| tcdA | 1º **←** | 3 | 242/242 | 99.93 % | 8 | 0 | 100 % | 3.5758 | 1 primer(s) with low GC; homopolymer of 5 in a primer |
| tcdA | 2º | 2 | 242/242 | 99.93 % | 6 | 0 | 100 % | 3.5935 | 2 primer(s) with low GC; homopolymer of 6 in a primer |
| tcdA | 3º | 1 | 242/242 | 99.96 % | 4 | 0 | 44 % | 3.6507 | hairpin at 44 %; 2 primer(s) with low GC; homopolymer of 6 in a primer |
| tcdA | 4º | 7 | 242/242 | 99.57 % | 4 | 0 | 100 % | 3.512 | 1 primer(s) with low GC |
| tcdA | 5º | 10 | 242/242 | 99.35 % | 4 | 0 | 100 % | 3.4805 | 1 primer(s) with low GC |
| tcdA | 6º | 5 | 242/242 | 90.66 % | 6 | 0 | 100 % | 3.5339 | 1 primer(s) with low GC; homopolymer of 5 in a primer; homopolymer of 6 in the spacer |
| tcdA | 7º | 4 | 242/242 | 89.69 % | 8 | 0 | 100 % | 3.5573 | — |
| tcdA | 8º | 9 | 211/242 | 89.40 % | 5 | 0 | 100 % | 3.5084 | 1 primer(s) with low GC; homopolymer of 6 in a primer |
| tcdA | 9º | 8 | 178/242 | 87.49 % | 6 | 0 | 44 % | 3.4958 | hairpin at 44 % |
| tcdA | 10º | 6 | 204/242 | 87.74 % | 3 | 0 | 44 % | 3.5661 | hairpin at 44 %; margin at the minimum; 1 primer(s) with low GC; homopolymer of 5 in the spacer |
| tcdB | 1º | 9 | 273/274 | 99.89 % | 4 | 0 | 44 % | 3.418 | hairpin at 44 %; 4 primer(s) with low GC |
| tcdB | 2º **←** | 7 | 271/274 | 98.63 % | 5 | 0 | 100 % | 3.403 | 1 primer(s) with low GC |
| tcdB | 3º | 10 | 266/274 | 98.63 % | 4 | 0 | 100 % | 3.4562 | 4 primer(s) with low GC |
| tcdB | 4º | 3 | 272/274 | 97.91 % | 5 | 0 | 100 % | 3.1728 | 1 primer(s) with low GC |
| tcdB | 5º | 5 | 257/274 | 90.72 % | 8 | 0 | 100 % | 3.6134 | 2 primer(s) with low GC |
| tcdB | 6º | 4 | 256/274 | 89.31 % | 5 | 0 | 100 % | 3.4078 | 3 primer(s) with low GC; homopolymer of 5 in a primer; homopolymer of 5 in the spacer |
| tcdB | 7º | 1 | 237/274 | 87.37 % | 5 | 0 | 100 % | 3.4879 | 1 primer(s) with low GC |
| tcdB | 8º | 8 | 207/274 | 86.07 % | 7 | 0 | 100 % | 3.2179 | 2 primer(s) with low GC |
| tcdB | 9º | 6 | 221/274 | 79.31 % | 5 | 0 | 100 % | 3.4206 | 1 primer(s) with low GC; homopolymer of 5 in a primer |
| tcdB | 10º | 2 | 74/274 | 14.83 % | 5 | 0 | 100 % | 3.5274 | — |
| tcdC | 1º **←** | 1 | 269/269 | 99.96 % | 5 | 0 | 100 % | 3.4499 | 1 primer(s) with low GC; homopolymer of 6 in a primer |
| tcdC | 2º | 2 | 269/269 | 99.82 % | 6 | 0 | 0 % | 3.4759 | hairpin at 0 %; 1 primer(s) with low GC; homopolymer of 5 in the spacer |
| tcdC | 3º | 3 | 233/269 | 88.44 % | 6 | 0 | 100 % | 3.4328 | 1 primer(s) with low GC; homopolymer of 6 in the spacer |

### Why there are no more candidates in each gene

A gene with few eligible candidates is not a pipeline failure: it is what ADAPT found and what the filters let through. This table says where each number comes from, so it does not have to be inferred.

| Gene | ADAPT candidates | Eligible | Dropped for specificity risk | Dropped for low margin |
|---|---|---|---|---|
| cdtA | 5 | **5** | 0 | 0 |
| cdtB | 10 | **10** | 0 | 0 |
| gluD | 6 | **4** | 1 | 1 |
| tcdA | 10 | **10** | 0 | 0 |
| tcdB | 10 | **10** | 0 | 0 |
| tcdC | 3 | **3** | 0 | 0 |
| tpiA | 2 | **0** | 1 | 1 |

Those dropped for risk are the ones module 08 flags because both layers coincide in some exclusion species: there is a spurious amplicon **and** the spacer recognises it. Those dropped for low margin sit below 3 mismatches against the 78 species, which is the minimum the panel requires. Neither group can be rescued by tuning parameters: they are designs that do not distinguish *C. difficile* from its neighbours.

## Every candidate evaluated

| Gene | Rank | Coverage | At scale | Margin | Spurious amplicons | Activity | Hairpin | Spacer free | Accessibility | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| cdtA | 5 | 111/111 | 100.00 % | 3 | 0 | 3.4825 | 100 % | 36 % | 0.0000 | ok |
| cdtA | 2 | 111/111 | 99.72 % | 8 | 0 | 3.4656 | 44 % | 54 % | 0.0035 | ok |
| cdtA | 1 **←** | 110/111 | 100.00 % | 8 | 0 | 3.4567 | 100 % | 54 % | 0.0026 | ok |
| cdtA | 4 | 110/111 | 100.00 % | 7 | 0 | 3.4014 | 44 % | 61 % | 0.0001 | ok |
| cdtA | 3 | 104/111 | 94.21 % | 7 | 0 | 3.4185 | 100 % | 50 % | 0.0007 | ok |
| cdtB | 1 | 112/112 | 96.30 % | 9 | 0 | 3.5214 | 100 % | 64 % | 0.0001 | ok |
| cdtB | 6 | 112/112 | 99.45 % | 8 | 0 | 3.5174 | 44 % | 57 % | 0.0000 | ok |
| cdtB | 2 **←** | 112/112 | 99.59 % | 8 | 0 | 3.5027 | 100 % | 50 % | 0.0001 | ok |
| cdtB | 3 | 112/112 | 99.59 % | 7 | 0 | 3.5004 | 100 % | 57 % | 0.0001 | ok |
| cdtB | 4 | 112/112 | 99.73 % | 9 | 0 | 3.4843 | 100 % | 50 % | 0.0000 | ok |
| cdtB | 7 | 112/112 | 99.73 % | 4 | 0 | 3.459 | 100 % | 71 % | 0.0006 | ok |
| cdtB | 8 | 112/112 | 99.32 % | 6 | 0 | 3.4316 | 100 % | 79 % | 0.0008 | ok |
| cdtB | 9 | 105/112 | 94.52 % | 7 | 0 | 3.5599 | 44 % | 68 % | 0.0007 | ok |
| cdtB | 5 | 105/112 | 94.38 % | 6 | 0 | 3.4688 | 100 % | 100 % | 0.0003 | ok |
| cdtB | 10 | 68/112 | 56.58 % | 7 | 0 | 3.3826 | 100 % | 50 % | 0.0002 | ok |
| gluD | 1 | 329/329 | 99.97 % | 4 | 0 | 3.5202 | 44 % | 36 % | 0.0000 | ok |
| gluD | 2 **←** | 329/329 | 99.97 % | 4 | 0 | 3.408 | 100 % | 57 % | 0.0000 | ok |
| gluD | 3 | 329/329 | 99.91 % | 3 | 0 | 3.2244 | 100 % | 50 % | 0.0006 | ok |
| gluD | 6 | 328/329 | 100.00 % | 3 | 9 | 3.2726 | 100 % | 57 % | 0.0000 | RIESGO |
| gluD | 5 | 327/329 | 100.00 % | 2 | 2 | 3.3812 | 0 % | 36 % | 0.0024 | ok |
| gluD | 4 | 289/329 | 89.77 % | 6 | 1 | 3.2371 | 100 % | 71 % | 0.0000 | ok |
| tcdA | 1 | 242/242 | 99.96 % | 4 | 0 | 3.6507 | 44 % | 61 % | 0.0001 | ok |
| tcdA | 2 | 242/242 | 99.93 % | 6 | 0 | 3.5935 | 100 % | 64 % | 0.0033 | ok |
| tcdA | 3 **←** | 242/242 | 99.93 % | 8 | 0 | 3.5758 | 100 % | 71 % | 0.0000 | ok |
| tcdA | 4 | 242/242 | 89.69 % | 8 | 0 | 3.5573 | 100 % | 71 % | 0.0000 | ok |
| tcdA | 5 | 242/242 | 90.66 % | 6 | 0 | 3.5339 | 100 % | 71 % | 0.0008 | ok |
| tcdA | 7 | 242/242 | 99.57 % | 4 | 0 | 3.512 | 100 % | 64 % | 0.0001 | ok |
| tcdA | 10 | 242/242 | 99.35 % | 4 | 0 | 3.4805 | 100 % | 57 % | 0.0007 | ok |
| tcdA | 9 | 211/242 | 89.40 % | 5 | 0 | 3.5084 | 100 % | 50 % | 0.0001 | ok |
| tcdA | 6 | 204/242 | 87.74 % | 3 | 0 | 3.5661 | 44 % | 57 % | 0.0001 | ok |
| tcdA | 8 | 178/242 | 87.49 % | 6 | 0 | 3.4958 | 44 % | 71 % | 0.0001 | ok |
| tcdB | 9 | 273/274 | 99.89 % | 4 | 0 | 3.418 | 44 % | 39 % | 0.0000 | ok |
| tcdB | 3 | 272/274 | 97.91 % | 5 | 0 | 3.1728 | 100 % | 71 % | 0.0000 | ok |
| tcdB | 7 **←** | 271/274 | 98.63 % | 5 | 0 | 3.403 | 100 % | 100 % | 0.0004 | ok |
| tcdB | 10 | 266/274 | 98.63 % | 4 | 0 | 3.4562 | 100 % | 50 % | 0.0000 | ok |
| tcdB | 5 | 257/274 | 90.72 % | 8 | 0 | 3.6134 | 100 % | 100 % | 0.0003 | ok |
| tcdB | 4 | 256/274 | 89.31 % | 5 | 0 | 3.4078 | 100 % | 100 % | 0.0000 | ok |
| tcdB | 1 | 237/274 | 87.37 % | 5 | 0 | 3.4879 | 100 % | 64 % | 0.0003 | ok |
| tcdB | 6 | 221/274 | 79.31 % | 5 | 0 | 3.4206 | 100 % | 100 % | 0.0000 | ok |
| tcdB | 8 | 207/274 | 86.07 % | 7 | 0 | 3.2179 | 100 % | 75 % | 0.0000 | ok |
| tcdB | 2 | 74/274 | 14.83 % | 5 | 0 | 3.5274 | 100 % | 100 % | 0.0002 | ok |
| tcdC | 2 | 269/269 | 99.82 % | 6 | 0 | 3.4759 | 0 % | 68 % | 0.0001 | ok |
| tcdC | 1 **←** | 269/269 | 99.96 % | 5 | 0 | 3.4499 | 100 % | 43 % | 0.0004 | ok |
| tcdC | 3 | 233/269 | 88.44 % | 6 | 0 | 3.4328 | 100 % | 57 % | 0.0001 | ok |
| tpiA | 1 | 329/329 | 100.00 % | 3 | 9 | 3.4718 | 100 % | 64 % | 0.0000 | RIESGO |
| tpiA | 2 | 326/329 | 99.00 % | 1 | 0 | 3.53 | 100 % | 100 % | 0.0005 | ok |

## Before ordering synthesis

1. **Direct repeat (D08)**: the sequence in use carries one G too many in the poly-G stretch relative to the natural *L. wadei* repeats. It affects every crRNA at once.
2. **tcdB (D18)**: species discrimination in this gene comes from the primers, not the crRNA. A candidate with margin is preferable.
3. **tcdC (D05, D40)**: the RT027 discriminating crRNA is designed and verified in module 10, with the synthetic mismatch at position 5 that ADAPT does not produce. That mismatch falls in region 5-8, the HEPN nuclease switch, so it also lowers the signal of its own target: if it proves weak in the pilot, that is the first parameter to move.
4. **Species control (D47)**: it is *gluD*, the GDH antigen used by clinical screening, not 16S and not *tpiA*. No spurious amplicon in any of the 78 exclusion species.
5. **Negative controls for the pilot (D45)**: *Romboutsia hominis* and *R. maritimum*, the two closest relatives in the family.
6. **Positivity threshold (D25)**: it does not come from the computer. It is set by measuring the positive templates against the no-template negatives in the pilot itself.
