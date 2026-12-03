# CellOracle

BRA pointer module (code in pack skill bio-gene-regulatory-networks-perturbation-simulation)

Stage: S08 Gene Programs, Pathway Activity & Gene Regulatory Networks. Ecosystem: Python. Evidence level: unverified.

## What it answers

Linearized GRN perturbation simulator predicting cell-identity shift vectors after TF knockout/overexpression.

Question types: pathway_program.

## Input contract

- log1p_matrix
- base_grn_or_scatac

## Output contract

- in_silico_tf_ko_shifts

## When not to use

- Assumes local linear propagation on observed manifold; cannot predict truly novel states outside training manifold.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Kamimoto et al. Nature 2023.

## How to run

The code lives in the pack skill `bio-gene-regulatory-networks-perturbation-simulation`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
