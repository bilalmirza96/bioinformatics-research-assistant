# scANVI

BRA pointer module (code in pack skill scvi-tools)

Stage: S05 Batch Correction, Atlas Integration & Query-to-Reference Mapping. Ecosystem: Python. Evidence level: unverified.

## What it answers

Highest overall scIB/Open Problems integration performer when partial or reference cell-type labels are available; preserves fine biological subtypes while removing strong batch effects.

Question types: atlas_mapping.

## Input contract

- raw_counts
- batch_key
- partial_cell_labels

## Output contract

- integrated_latent_space
- predicted_cell_types

## When not to use

- Requires RAW COUNTS and reliable partial/reference labels; mislabeled references propagate error.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Luecken et al. Nat Methods 2022 (scIB); Open Problems 2025.

## How to run

The code lives in the pack skill `scvi-tools`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
