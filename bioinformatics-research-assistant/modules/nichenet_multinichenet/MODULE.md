# NicheNet / MultiNicheNet

BRA pointer module (code in pack skill bio-single-cell-cell-communication)

Stage: S10 Cell-Cell & Metabolite Communication. Ecosystem: R. Evidence level: unverified.

## What it answers

Links sender ligands to receiver downstream DE target genes via intracellular signaling networks; use MultiNicheNet for multi-sample/multi-condition cohorts (donor-aware pseudobulk).

Question types: cell_communication.

## Input contract

- log1p_matrix
- de_gene_table
- donor_id_replicates>=3

## Output contract

- prioritized_ligands_and_targets

## When not to use

- Do not use single-sample NicheNet for multi-donor comparisons without donor-level DE.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Browaeys et al. Nat Methods 2020; Browaeys et al. 2023 (MultiNicheNet).

## How to run

The code lives in the pack skill `bio-single-cell-cell-communication`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
