# Seurat v5 WNN (Weighted Nearest Neighbors)

BRA pointer module (code in pack skill bio-single-cell-multimodal-integration)

Stage: S13 Single-Cell Multi-Omics (ATAC, CITE-seq, TCR/BCR, Long-Read). Ecosystem: R. Evidence level: unverified.

## What it answers

Fast, non-parametric per-cell modality-weighting graph for paired CITE-seq or 10x Multiome in R.

Question types: multiomic_regulation.

## Input contract

- pca_embedding
- second_modality_embedding

## Output contract

- joint_wnn_graph

## When not to use

- Requires paired modalities measured in the same cells; does not natively integrate unpaired batches without upstream alignment.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Hao et al. Cell 2021; Heumos et al. 2023.

## How to run

The code lives in the pack skill `bio-single-cell-multimodal-integration`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
