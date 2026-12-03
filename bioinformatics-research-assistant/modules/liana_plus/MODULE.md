# LIANA+

BRA pointer module (code in pack skill bio-single-cell-cell-communication)

Stage: S10 Cell-Cell & Metabolite Communication. Ecosystem: Python. Evidence level: unverified.

## What it answers

Gold-standard consensus ligand-receptor & multi-view intracellular/extracellular communication framework (aggregates CellPhoneDB, CellChat, Connectome, NATMI, SingleCellSignalR + Tensor-cell2cell + spatial bivariate).

Question types: cell_communication.

## Input contract

- log1p_matrix
- cell_type_labels

## Output contract

- consensus_lr_interactions
- spatial_bivariate_scores

## When not to use

- Dissociated scRNA-seq L-R calls are HYPOTHESES of physical interaction until validated spatially or functionally.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Dimitrov et al. Nat Cell Biol 2024; sc-best-practices 2026.

## How to run

The code lives in the pack skill `bio-single-cell-cell-communication`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
