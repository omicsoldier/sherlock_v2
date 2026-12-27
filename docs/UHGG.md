# Screening the panel against the gut microbiome

Module 08 screens the panel against a hand-picked exclusion base of 66 species:
the near Clostridia, the genera that reclassification split off from
*Clostridioides*, and the abundant gut residents. It is a well-chosen list and it
already finds real risks, which is the point — the gut background does interfere.

But the assay runs on stool, and the real background is thousands of species. The
UHGG ([Almeida et al. 2021](https://doi.org/10.1038/s41587-020-0603-3)) collects
204,938 non-redundant genomes from **4,644 gut prokaryotes**, and the number that
matters here is a different one: **more than 70 % of those species have no
cultured representative**. They are in no curated list, not in RefSeq, and still
in the sample.

Module 08b repeats module 08's screen against that catalogue, with the same
two-layer criterion: a risk is declared only where one species gives both a
spurious amplicon and a spacer that recognises it.

## Getting the genomes

They are not downloaded by the pipeline: roughly 12 GB, and the EBI path changes
between releases. Fetch the species representatives and the metadata, then point
the module at them.

```bash
mkdir -p ~/uhgg && cd ~/uhgg
```

**v2 is out, and the module takes it without changes** — it reads whatever
directory of FASTA files you point it at, so the release only decides what you
download. The one thing that can differ between releases is the metadata file's
column names; the module checks for them and stops with the list of columns it
actually found rather than carrying on. That matters because a silently empty
taxonomy map makes risks group by genome instead of by species, which is not
module 08's criterion, and the output would look fine.

The current release is listed at
`https://ftp.ebi.ac.uk/pub/databases/metagenomics/mgnify_genomes/human-gut/` —
take the newest version directory, then its `species_catalogue/` (one
subdirectory per species, each with the representative genome) and
`genomes-all_metadata.tsv`. The metadata file is what turns `MGYG…` identifiers
into species names; without it the output names genomes instead of species.

```bash
python3 workflow/08b_uhgg_screen.py --genomas ~/uhgg --metadatos ~/uhgg/genomes-all_metadata.tsv
```

It concatenates the genomes once, builds one BLAST database, and screens every
probe in a single pass — far faster than one BLAST per genome. The concatenation
and the database are kept, so a second run skips straight to the screen.

## Reading the result

The output is deliberately comparable with module 08's, so the question it
answers is narrow: **does the wider catalogue find a risk that 66 species
missed?** A design that is `ok` in both is one the gut background does not touch,
as far as public genomes go. A design that is `ok` against 66 species and `RIESGO`
against the UHGG is the finding worth having.

## Why this module can be trusted to be comparable

Because it was checked. Run against module 08's own exclusion base, module 08b
reproduces its verdict on **30 of 30 designs**, including all six risks, down to
the species named. Four things had to match for that, and each was wrong at first:
grouping by contig rather than by species, pairing forward primers with reverse
ones rather than with each other, disabling DUST and soft masking as module 08
does, and keying designs by guide number as well as by range.
