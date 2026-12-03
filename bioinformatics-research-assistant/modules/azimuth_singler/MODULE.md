# Azimuth / SingleR

BRA pointer module (code in pack skill bio-single-cell-cell-annotation)

Stage: S06 Cell Type Annotation & Foundation Model Representations. Ecosystem: R. Evidence level: unverified.

## What it answers

R-native reference-based label transfer (Azimuth for Seurat/HuBMAP references; SingleR for correlation-based bulk/SC references).

Question types: cell_state_discovery, atlas_mapping.

## Input contract

- log1p_matrix
- reference_atlas

## Output contract

- predicted_cell_types

## When not to use

- Reference mismatch can force unknown malignant/rare cells into nearest normal label without rejection thresholds.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Heumos et al. Nat Rev Genet 2023.

## How to run

The code lives in the pack skill `bio-single-cell-cell-annotation`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
