# BANKSY / STAGATE / GraphST

BRA pointer module (code in pack skill bio-spatial-transcriptomics-spatial-domains)

Stage: S14 Spatial Transcriptomics & Cross-Modal Tissue Architecture. Ecosystem: Hybrid. Evidence level: unverified.

## What it answers

Spatially aware clustering & niche/domain identification: BANKSY (fast, scales to millions of cells via neighborhood-augmented PCA), STAGATE/GraphST (graph attention/contrastive GNNs).

Question types: spatial_niche.

## Input contract

- spatial_coords
- log1p_matrix

## Output contract

- spatial_domains

## When not to use

- Always verify spatial domains against H&E histopathology; avoid over-smoothing sharp tumor-stroma boundaries.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Singhal et al. Nat Genet 2024 (BANKSY); Dong & Zhang Nat Commun 2022.

## How to run

The code lives in the pack skill `bio-spatial-transcriptomics-spatial-domains`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
