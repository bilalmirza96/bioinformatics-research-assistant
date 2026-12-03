# inferCNV

BRA pointer module (code in pack skill bio-single-cell-cnv-inference)

Stage: S11 Cancer Genomics: CNV, Somatic Mutations & Clonal Lineage. Ecosystem: R. Evidence level: unverified.

## What it answers

Widely used expression-only CNV inference when BAMs are unavailable and reliable diploid reference cells (immune/stromal) are present.

Question types: clonal_cnv.

## Input contract

- raw_counts
- normal_reference_cells

## Output contract

- expression_cnv_profiles

## When not to use

- Expression-only CNVs can be confounded by cell-type-specific chromosomal expression (e.g., MHC on chr6, Ig loci); cross-check with CopyKAT/SCEVAN.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Tickle et al. Broad Institute.

## How to run

The code lives in the pack skill `bio-single-cell-cnv-inference`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
