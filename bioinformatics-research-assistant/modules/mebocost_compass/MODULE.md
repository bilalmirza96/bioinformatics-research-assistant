# MEBOCOST / Compass / scFEA

BRA pointer module (code in pack skill bio-single-cell-metabolite-communication)

Stage: S10 Cell-Cell & Metabolite Communication. Ecosystem: Python. Evidence level: unverified.

## What it answers

Infer metabolite-mediated cell-cell communication (MEBOCOST enzyme-to-sensor) or single-cell metabolic flux states (Compass FBA, scFEA GNN).

Question types: cell_communication.

## Input contract

- log1p_matrix
- cell_type_labels

## Output contract

- metabolite_ccc_or_flux

## When not to use

- Transcript-inferred metabolic flux is indirect; validate with metabolomics or spatial imaging where possible.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Zheng et al. 2022; Wagner et al. Cell 2021.

## How to run

The code lives in the pack skill `bio-single-cell-metabolite-communication`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
