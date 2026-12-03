# Batch-Aware HVG Selection (seurat_v3 / deviance)

BRA pointer module (code in pack skill scanpy)

Stage: S03 Normalization, Variance Stabilization & Feature Selection. Ecosystem: Hybrid. Evidence level: unverified.

## What it answers

Mandatory batch-aware HVG selection (2,000-5,000 genes) before PCA/integration so batch-specific genes do not dominate latent space.

Question types: any (supporting step).

## Input contract

- raw_counts

## Output contract

- hvg_gene_set

## When not to use

- Never select HVGs on log-normalized data with seurat_v3 flavor (expects raw counts).

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Luecken et al. Nat Methods 2022 (scIB); sc-best-practices 2026.

## How to run

The code lives in the pack skill `scanpy`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
