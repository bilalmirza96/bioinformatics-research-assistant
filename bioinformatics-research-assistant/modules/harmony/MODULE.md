# Harmony

BRA pointer module (code in pack skill bio-single-cell-batch-integration)

Stage: S05 Batch Correction, Atlas Integration & Query-to-Reference Mapping. Ecosystem: Hybrid. Evidence level: unverified.

## What it answers

Fast, CPU-friendly default for simple-to-moderate batch correction (same assay/tissue) and mandatory simple baseline before complex deep models.

Question types: atlas_mapping.

## Input contract

- pca_embedding
- batch_key

## Output contract

- integrated_latent_space

## When not to use

- Underperforms scVI/scANVI on complex cross-technology or atlas-scale nested batches; does not output corrected counts.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Luecken et al. Nat Methods 2022 (scIB); Heumos et al. 2023.

## How to run

The code lives in the pack skill `bio-single-cell-batch-integration`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
