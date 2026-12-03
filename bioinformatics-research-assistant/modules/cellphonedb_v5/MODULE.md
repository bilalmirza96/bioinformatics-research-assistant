# CellPhoneDB v5

BRA pointer module (code in pack skill bio-single-cell-cell-communication)

Stage: S10 Cell-Cell & Metabolite Communication. Ecosystem: Python. Evidence level: unverified.

## What it answers

Manually curated heteromeric L-R database (including non-peptide/metabolite-mediated signals in v5) with permutation specificity testing and microenvironment spatial constraints.

Question types: cell_communication.

## Input contract

- log1p_matrix
- cell_type_labels

## Output contract

- specific_lr_interactions

## When not to use

- Permutation testing can be slow on very large atlases unless subsampled or run via LIANA+.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Troule et al. Nat Protoc 2025.

## How to run

The code lives in the pack skill `bio-single-cell-cell-communication`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
