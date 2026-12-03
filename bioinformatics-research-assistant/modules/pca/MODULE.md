# Truncated PCA (on HVGs)

BRA pointer module (code in pack skill scanpy)

Stage: S04 Dimensionality Reduction, Manifold Learning & Clustering. Ecosystem: Hybrid. Evidence level: unverified.

## What it answers

Standard linear reduction (30-50 PCs) feeding kNN graphs, Harmony, and clustering; unexpectedly beats many zero-shot foundation models as a baseline.

Question types: cell_state_discovery.

## Input contract

- log1p_matrix
- hvg_gene_set

## Output contract

- pca_embedding

## When not to use

- Sensitive to strong multi-study batch effects if unintegrated.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Open Problems Nat Biotechnol 2025; Kedzierska et al. Genome Biol 2025.

## How to run

The code lives in the pack skill `scanpy`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
