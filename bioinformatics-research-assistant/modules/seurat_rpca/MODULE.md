# Seurat v5 RPCA / Bridge Integration

BRA pointer module (code in pack skill bio-single-cell-batch-integration)

Stage: S05 Batch Correction, Atlas Integration & Query-to-Reference Mapping. Ecosystem: R. Evidence level: unverified.

## What it answers

Scalable R/Seurat v5 default integration (faster and less prone to over-correction than CCA).

Question types: atlas_mapping.

## Input contract

- log1p_matrix
- batch_key

## Output contract

- integrated_latent_space

## When not to use

- Avoid Seurat CCA on large/heterogeneous cancer cohorts (slow, over-mixes distinct tumor states).

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Hao et al. Nat Biotechnol 2024; scIB.

## How to run

The code lives in the pack skill `bio-single-cell-batch-integration`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
