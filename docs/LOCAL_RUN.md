# Running this locally, step by step

Written for a machine with **16 physical cores, 31 GB of RAM and an RTX 4060
(8 GB, CUDA 13)** — the hardware this pipeline was moved to after being built in
a 4-core container. Each step below says what it does, what it is limited by on
that hardware, and whether there is a published improvement worth making.

`config/config.yaml` now sets `threads: 16`. MAFFT and BLAST, which consume it,
scale on physical cores; the remaining 8 logical threads keep the machine usable
during a cold run.

## What the GPU can and cannot do here

**ADAPT will not use it.** It pins TensorFlow 2.3.2, which requires CUDA 10.1.
With CUDA 13 installed the GPU is invisible to it, and forcing the issue would
mean a container with the old toolkit. Module 06 runs on CPU; that is expected,
not a misconfiguration.

**The Fu et al. 2025 activity model will**, in `env/fu-gpu.yml` — a separate
environment, because PyTorch and the CUDA runtime are ~3 GB that no pipeline
module needs. It is PyTorch, and training it was
the slowest thing attempted in the cloud container — epoch 27 of 150 after two
hours on CPU, never converged. On this GPU it is minutes, and that is the one
step where the hardware changes the answer rather than the wait (D67, D81).

## The steps

| # | Module | Limited by | Worth doing differently here |
|---|---|---|---|
| 01 | `download` | Network, not CPU | Nothing. ~2 GB from NCBI |
| 02 | `typing` | CPU, trivial | Nothing |
| 03 | `extract_cds` | CPU, trivial | Nothing |
| 04 | `align` | **MAFFT on *tcdA*/*tcdB*** | The main CPU win from 8→16 threads |
| 05 | `accessibility` | RNAplfold, single-threaded | Nothing available |
| 06 | `design` | **ADAPT, single-threaded, CPU only** | Nothing. The longest step |
| 07 | `oligos` | CPU, trivial | Nothing |
| 08 | `specificity` | BLAST | Benefits from 16 threads |
| 09 | `report` | CPU, trivial | Nothing |
| 10–16 | discriminant, control, templates, folding, holdout, 16S, subtypes | Mixed | Nothing |
| **17** | **`refseq_scale`** | **Download + disk** | **See below — the one real upgrade** |
| 18–28 | amplicons, paralogues, provenance, cocktail, reports, figures, panel | CPU, light | Nothing |
| 29 | `primedrpa_crosscheck` | Needs a pandas<2 environment | Already documented |
| 30–36 | activity features, Fu model, clade coverage, toxinotypes, dimers, interference, mismatch tolerance | CPU, light; **31 needs the GPU** | See above |

## The one upgrade this hardware unlocks

**Module 17 measures coverage by exact match only, because it streams 3,547
genomes through a temporary directory and deletes them.** With 31 GB of RAM and
real disk, they can be kept, and coverage re-measured allowing one and two
mismatches.

Why that matters, measured rather than assumed: across the 329 design genomes,
**every single coverage gap is one mismatch**, and four of the five fall outside
the HEPN switch and the central seed — the regions Molina Vargas et al. 2024
([DOI](https://doi.org/10.1093/nar/gkad1132)) and Leski et al. 2023 show Cas13a
does not forgive. So "98.64 % coverage for *tcdB*" almost certainly understates
the assay (D81). Confirming that at RefSeq scale is the most valuable number
this project does not yet have, and it needs disk, not cleverness.

## What is still not worth doing, with the reason

- **Replacing MAFFT with a pangenome tool.** Panaroo and its peers answer "which
  genes are present", not "which nucleotides within a gene vary". The published
  bacterial equivalent of this pipeline (PathoGD, Low et al. 2025,
  [DOI](https://doi.org/10.1038/s42003-025-07591-1)) uses per-gene MAFFT for
  exactly this reason (D-roadmap).
- **A genome graph.** pggb needed ~16 h and 24 GB for *two* haplotypes in
  published benchmarks; no method exists for picking diagnostic sites from a
  graph anyway.
- **Panaroo as QC** is cheap here and defensible, but it checks assembly
  annotation rather than the panel, so it belongs after the bench, not before.

## Order to run

```bash
conda activate sherlock
```

```bash
bash run_all.sh
```

About three hours cold on this machine, most of it module 06. Re-runs are
minutes. If a module stops, it names what is missing and which module produces
it.
