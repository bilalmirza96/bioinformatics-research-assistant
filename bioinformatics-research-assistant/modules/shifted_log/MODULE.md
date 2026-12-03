# Shifted Logarithm (log1p CP10k / scran pooling)

BRA pointer module (code in pack skill scanpy)

Stage: S03 Normalization, Variance Stabilization & Feature Selection. Ecosystem: Hybrid. Evidence level: unverified.

## What it answers

Top-performing general transformation in Ahlmann-Eltze & Huber (Nat Methods 2023) for PCA, kNN, and clustering; pair with scran size factors when library sizes vary widely.

Question types: any (supporting step).

## Input contract

- raw_counts

## Output contract

- log1p_matrix

## When not to use

- NEVER pass log1p values into raw-count models (scVI, MrVI, DESeq2, edgeR, CellBender).

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Ahlmann-Eltze & Huber Nat Methods 2023; sc-best-practices 2026.

## How to run

The code lives in the pack skill `scanpy`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
