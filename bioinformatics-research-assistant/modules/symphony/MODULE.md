# Symphony

BRA pointer module (code in pack skill bio-machine-learning-atlas-mapping)

Stage: S05 Batch Correction, Atlas Integration & Query-to-Reference Mapping. Ecosystem: R. Evidence level: unverified.

## What it answers

Ultra-fast CPU query-to-reference mapping into a pre-built Harmony reference embedding.

Question types: atlas_mapping.

## Input contract

- log1p_matrix
- harmony_reference

## Output contract

- mapped_query_latent
- predicted_cell_types

## When not to use

- Less flexible for nonlinear cross-modality shifts than scArches.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Kang et al. Nat Commun 2021.

## How to run

The code lives in the pack skill `bio-machine-learning-atlas-mapping`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
