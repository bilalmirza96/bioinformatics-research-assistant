# GEARS

BRA pointer module (code in pack skill bio-gene-regulatory-networks-perturbation-simulation)

Stage: S12 Perturbation Modeling, In-Silico Screening & Virtual Cells. Ecosystem: Python. Evidence level: unverified.

## What it answers

Graph neural network leveraging Gene Ontology + co-expression priors to predict single and combinatorial genetic perturbation effects.

Question types: perturbation_response.

## Input contract

- log1p_matrix
- perturbation_labels
- go_coexpression_graph

## Output contract

- predicted_perturbation_effects

## When not to use

- Must be benchmarked against PCA+Linear baseline (Ahlmann-Eltze et al. Nat Methods 2025) and calibrated perturbation metrics (e.g., cell-eval2 / PDS).

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Roohani et al. Nat Biotechnol 2024; Ahlmann-Eltze, Huber & Anders Nat Methods 2025 (PMID:40759747, doi:10.1038/s41592-025-02772-6).

## How to run

The code lives in the pack skill `bio-gene-regulatory-networks-perturbation-simulation`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
