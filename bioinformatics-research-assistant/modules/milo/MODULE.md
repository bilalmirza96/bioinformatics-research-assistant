# Milo (miloR / milopy)

BRA pointer module (code in pack skill bio-single-cell-differential-abundance)

Stage: S07 Differential Expression & Compositional/Differential Abundance. Ecosystem: Hybrid. Evidence level: unverified.

## What it answers

Cluster-free differential abundance testing on overlapping kNN graph neighborhoods with spatial FDR control; detects fine state shifts missed by discrete clustering.

Question types: differential_expression, composition_change.

## Input contract

- knn_graph
- donor_id_replicates>=3

## Output contract

- da_neighborhoods

## When not to use

- Requires >=3 biological replicates per condition; sensitive to under-integrated batch effects in the kNN graph.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Dann et al. Nat Biotechnol 2022; Heumos et al. 2023.

## How to run

The code lives in the pack skill `bio-single-cell-differential-abundance`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
