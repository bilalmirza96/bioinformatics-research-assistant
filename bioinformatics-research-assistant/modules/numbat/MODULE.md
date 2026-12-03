# Numbat

BRA pointer module (code in pack skill bio-single-cell-cnv-inference)

Stage: S11 Cancer Genomics: CNV, Somatic Mutations & Clonal Lineage. Ecosystem: R. Evidence level: unverified.

## What it answers

Gold-standard haplotype-aware CNV + allele-frequency + expression HMM separating malignant from diploid normal cells and reconstructing tumor clonal phylogeny.

Question types: clonal_cnv.

## Input contract

- raw_counts
- aligned_bam_or_allele_counts

## Output contract

- haplotype_cnv_calls
- malignant_probabilities
- clonal_phylogeny

## When not to use

- Requires BAM/allele pileups for haplotype phasing (cannot run its allele module on count-only .h5ad).

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Gao et al. Nat Biotechnol 2023.

## How to run

The code lives in the pack skill `bio-single-cell-cnv-inference`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
