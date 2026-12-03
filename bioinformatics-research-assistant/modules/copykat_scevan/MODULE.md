# CopyKAT / SCEVAN

BRA pointer module (code in pack skill bio-single-cell-cnv-inference)

Stage: S11 Cancer Genomics: CNV, Somatic Mutations & Clonal Lineage. Ecosystem: R. Evidence level: unverified.

## What it answers

Reference-free (or semi-automatic) aneuploid vs diploid classification from count matrices/.h5ad when BAMs and explicit normal references are absent.

Question types: clonal_cnv.

## Input contract

- raw_counts

## Output contract

- aneuploid_diploid_calls
- subclonal_cnv

## When not to use

- Misses copy-neutral diploid tumors (e.g., some hematologic or MSI-H tumors); always combine with canonical lineage markers.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Gao et al. Nat Biotechnol 2021; De Falco et al. Nat Commun 2023.

## How to run

The code lives in the pack skill `bio-single-cell-cnv-inference`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
