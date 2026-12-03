# GLUE

BRA pointer module (code in pack skill bio-single-cell-multimodal-integration)

Stage: S13 Single-Cell Multi-Omics (ATAC, CITE-seq, TCR/BCR, Long-Read). Ecosystem: Python. Evidence level: unverified.

## What it answers

Graph-linked unified embedding for unpaired (diagonal) single-cell RNA + ATAC/methylation integration using genomic feature-relationship priors.

Question types: multiomic_regulation.

## Input contract

- raw_counts
- scatac_peak_matrix
- genomic_prior_graph

## Output contract

- diagonal_joint_latent

## When not to use

- Not needed when paired 10x Multiome is available (use MultiVI/WNN instead).

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Cao & Gao Nat Biotechnol 2022.

## How to run

The code lives in the pack skill `bio-single-cell-multimodal-integration`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
