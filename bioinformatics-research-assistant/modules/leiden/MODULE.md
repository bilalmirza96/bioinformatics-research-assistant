# Leiden Community Detection

BRA pointer module (code in pack skill bio-single-cell-clustering)

Stage: S04 Dimensionality Reduction, Manifold Learning & Clustering. Ecosystem: Hybrid. Evidence level: unverified.

## What it answers

Default graph-based clustering (guarantees well-connected communities, replacing Louvain); sweep resolutions and validate cluster stability.

Question types: cell_state_discovery.

## Input contract

- knn_graph

## Output contract

- cluster_labels

## When not to use

- Never treat clusters as ground-truth biological types without marker/reference validation; avoid Louvain (can yield disconnected communities).

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Heumos et al. Nat Rev Genet 2023; sc-best-practices 2026.

## How to run

The code lives in the pack skill `bio-single-cell-clustering`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
