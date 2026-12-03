# UMAP / t-SNE (Visualization Only)

BRA pointer module (code in pack skill umap-learn)

Stage: S04 Dimensionality Reduction, Manifold Learning & Clustering. Ecosystem: Hybrid. Evidence level: unverified.

## What it answers

2D visual exploration of local neighborhoods ONLY; never cluster on 2D UMAP or interpret inter-cluster distances as biological similarity.

Question types: cell_state_discovery.

## Input contract

- pca_embedding

## Output contract

- 2d_visualization

## When not to use

- NEVER compute distances, pseudotime, or differential statistics on 2D UMAP/t-SNE coordinates.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Chari & Pachter PLoS Comput Biol 2023; sc-best-practices 2026.

## How to run

The code lives in the pack skill `umap-learn`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
