# CellTypist

BRA pointer module (code in pack skill bio-single-cell-cell-annotation)

Stage: S06 Cell Type Annotation & Foundation Model Representations. Ecosystem: Python. Evidence level: unverified.

## What it answers

Fast, calibrated logistic-regression classifier with curated immune/tissue models; strong baseline for automated annotation.

Question types: cell_state_discovery, atlas_mapping.

## Input contract

- log1p_matrix

## Output contract

- predicted_cell_types
- annotation_confidence

## When not to use

- Malignant tumor cells lacking a matching reference model (annotate malignant cells via CNV + epithelial markers, not CellTypist alone).

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Dominguez Conde et al. Science 2022; Open Problems Label Projection.

## How to run

The code lives in the pack skill `bio-single-cell-cell-annotation`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
