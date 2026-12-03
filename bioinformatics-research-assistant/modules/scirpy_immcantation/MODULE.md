# scirpy / Dandelion / Immcantation

BRA pointer module (code in pack skill bio-tcr-bcr-analysis-scirpy-analysis)

Stage: S13 Single-Cell Multi-Omics (ATAC, CITE-seq, TCR/BCR, Long-Read). Ecosystem: Hybrid. Evidence level: unverified.

## What it answers

Joint single-cell TCR/BCR repertoire + gene-expression analysis in AnnData/MuData (scirpy/Dandelion) and B-cell somatic hypermutation trees (Immcantation).

Question types: multiomic_regulation.

## Input contract

- vdj_airr_tables
- h5ad_or_zarr

## Output contract

- clonotypes
- repertoire_diversity
- shm_lineages

## When not to use

- Requires paired 5' VDJ sequencing.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Sturm et al. Bioinformatics 2020; sc-best-practices 2026.

## How to run

The code lives in the pack skill `bio-tcr-bcr-analysis-scirpy-analysis`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
