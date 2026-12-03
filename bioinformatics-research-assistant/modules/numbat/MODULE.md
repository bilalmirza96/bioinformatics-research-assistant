# Numbat

BRA pointer module (code in pack skill bio-single-cell-cnv-inference)

Stage: S11 Cancer Genomics: CNV, Somatic Mutations & Clonal Lineage. Ecosystem: R. Evidence level: peer_reviewed.

## What it answers

Calls copy-number events per cell from expression plus phased allele counts (haplotype-aware hidden Markov
model), gives each cell a tumour probability and builds a tumour clone tree.

Question types: clonal_cnv.

Natural next steps (extensions, not answers): `scomatic`, `copykat_scevan`, `infercnv`.

## Input contract

- raw_counts
- aligned_bam_or_allele_counts

## Output contract

- haplotype_cnv_calls
- malignant_probabilities
- clonal_phylogeny

## When not to use

- Needs BAM files (or allele counts from them) and population phasing: cellsnp-lite, eagle2 and a phasing
  reference panel. It cannot run its allele model on a count-only .h5ad.
- Heavier runtime than expression-only callers (Schmid 2025).
- Phasing uses a human reference panel; other species need a different route.

## Author decisions (these win)

- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.

## Evidence

- Method paper: Gao T, et al. Haplotype-aware analysis of somatic copy number variations from single-cell
  transcriptomes. Nature Biotechnology 2023. doi:10.1038/s41587-022-01468-y (PMID 36163550). Crossref type
  journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://github.com/kharchenkolab/numbat (HTTP 200 on 2026-12-02; MIT + file LICENSE); also on CRAN.
  Install: `install.packages('numbat', dependencies = TRUE)`. The vignette also requires cellsnp-lite and eagle2
  on the PATH and offers a Docker image.
- Independent benchmark: Schmid KT, et al. Benchmarking scRNA-seq copy number variation callers. Nature
  Communications 2025;16:8777. doi:10.1038/s41467-025-62359-9. Six callers (InferCNV, copyKat, SCEVAN,
  CONICSmat, CaSpER, Numbat) on 21 datasets with ground-truth CNVs: performance depended on dataset size, the
  number and type of CNVs and the reference chosen; callers that use allelic information were more robust on
  large droplet datasets but slower.

## How to run

The code lives in the pack skill `bio-single-cell-cnv-inference`. Invoke that skill; this page adds only the
metadata BRA needs to suggest the method. CPU only, but the allele pileup and phasing step is long and needs the
BAM files and a phasing reference panel download.

## How to cite

Gao T, et al. Nature Biotechnology 2023. doi:10.1038/s41587-022-01468-y
