# scArches (Architectural Surgery)

BRA pointer module (code in pack skill bio-machine-learning-atlas-mapping)

Stage: S05 Batch Correction, Atlas Integration & Query-to-Reference Mapping. Ecosystem: Python. Evidence level: unverified.

## What it answers

Map new query cohorts onto an existing frozen reference atlas (scVI/scANVI/totalVI/scPoli) without sharing raw reference data or retraining from scratch.

Question types: atlas_mapping.

## Input contract

- raw_counts
- pretrained_reference_model

## Output contract

- mapped_query_latent
- predicted_cell_types

## When not to use

- Query gene space must match reference model features.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Lotfollahi et al. Nat Biotechnol 2022; sc-best-practices 2026.

## How to run

The code lives in the pack skill `bio-machine-learning-atlas-mapping`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
