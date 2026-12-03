# scVI (Single-Cell Variational Inference)

BRA pointer module (code in pack skill scvi-tools)

Stage: S05 Batch Correction, Atlas Integration & Query-to-Reference Mapping. Ecosystem: Python. Evidence level: unverified.

## What it answers

Top unsupervised integration method for complex multi-study/multi-protocol atlases (scIB & Open Problems); models raw counts via ZINB/NB VAE.

Question types: atlas_mapping.

## Input contract

- raw_counts
- batch_key

## Output contract

- integrated_latent_space
- scvi_model

## When not to use

- Requires RAW COUNTS (never log1p); overkill for simple 2-sample same-chemistry batches where Harmony suffices.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Lopez et al. Nat Methods 2018 (doi:10.1038/s41592-018-0229-2); Luecken et al. Nat Methods 2022; Kassab et al. bioRxiv 2026.02.10.705093 (Posted Feb 12, 2026, doi:10.64898/2026.02.10.705093).

## How to run

The code lives in the pack skill `scvi-tools`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
