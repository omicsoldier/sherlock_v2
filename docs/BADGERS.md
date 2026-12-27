# BADGERS for the tcdC RT027 channel

[Mantena et al. 2025](https://doi.org/10.1038/s41587-024-02422-w), *Nature
Biotechnology* 43(8):1266-1273, design **artificial** Cas13a guides — guides
carrying several mismatches to every natural sequence — that maximise a fitness
objective. Their `diff` objective maximises the activity gap between an
on-target set and an off-target set, which is this panel's hardest problem stated
exactly.

## Why only this one channel

The five panel genes are solved with natural guides. ADAPT already reaches 100 %
coverage down to 95 % identity on all of them (D75), and an artificial guide
cannot improve on 100 %. Spending synthesis and validation budget there buys
nothing.

The RT027 channel is different. Discriminating the tcdC Δ117 deletion means
telling one base apart, and module 10 does it by placing a **hand-chosen**
synthetic mismatch in the seed region. Mantena et al. report that their designs
converge on the same tactic — the discriminating SNP lands in Cas13a's
mismatch-sensitive region — but reached by search rather than by eye. That is a
like-for-like comparison worth running.

## How it fits the pipeline

Module 37 does not invoke BADGERS: it lives in its own Python 3.7 environment
with ADAPT as a dependency. The module prepares its input and reads its output,
the same split module 29 uses for PrimedRPA.

```bash
python3 workflow/37_badgers_tcdc.py
```

First pass writes `data/37_badgers/entrada/` — two FASTA files, the RT027
sequences and the rest, aligned to one another as `diff` requires — and prints
the command to run. Then, in the BADGERS environment:

```bash
conda env create -f env/badgers.yml && conda activate badgers
```

```bash
git lfs clone https://github.com/broadinstitute/badgers-cas13 ~/badgers_work/badgers-cas13
```

```bash
cd ~/badgers_work/badgers-cas13 && ./setup.sh
```

```bash
python design_guides.py diff both <input dir printed above> ~/badgers_work/resultados
```

Running module 37 again then converts each design to a crRNA — reverse
complement, DNA to RNA, direct repeat prepended — and reports how many mismatches
separate it from module 10's guide and which regions those fall in.

## What to be careful about

- **It was built for viral diversity.** The README says so, and ADAPT's activity
  models were trained on viral targets. Applying it to a bacterial gene is an
  extrapolation, and a paper using it should say as much.
- **It looks barely maintained**: four commits, the last in July 2024, with four
  open issues.
- **An artificial guide exists nowhere in nature**, so it carries a heavier
  validation burden than a natural one. For a pilot with 25 samples a month, that
  is a real cost, which is why this is framed as a comparison against the
  existing design rather than a replacement for it.
- **The environment is only half verified.** Python 3.7, pip and git-lfs resolve.
  Whether their `requirements.txt` still installs on a 2026 index was not
  tested — there is no GPU-free way to check it here, and pinning their
  dependencies by guess is what D87 warns against.
