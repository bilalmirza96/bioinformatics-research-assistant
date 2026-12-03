# Scanorama

BRA pointer module (code in pack skill bio-single-cell-batch-integration)

Stage: S05 Batch Correction, Atlas Integration & Query-to-Reference Mapping. Ecosystem: Python. Evidence level: unverified.

## What it answers

Panoramic MNN stitching for heterogeneous datasets with partially overlapping cell types; strong linear-embedding baseline in scIB.

Question types: atlas_mapping.

## Input contract

- log1p_matrix
- batch_key

## Output contract

- integrated_latent_space
- corrected_expression

## When not to use

- Can over-correct or struggle at >500k cells compared to scVI.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Luecken et al. Nat Methods 2022 (scIB).

## How to run

The code lives in the pack skill `bio-single-cell-batch-integration`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
