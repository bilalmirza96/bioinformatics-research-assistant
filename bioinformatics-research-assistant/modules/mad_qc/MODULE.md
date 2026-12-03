# MAD-Adaptive Per-Sample QC (Scanpy/scater)

BRA pointer module (code in pack skill bio-single-cell-preprocessing)

Stage: S02 Quality Control, Ambient RNA Removal & Doublet Detection. Ecosystem: Hybrid. Evidence level: unverified.

## What it answers

Mandatory tissue- and sample-adaptive outlier filtering (3-5 MAD on log1p total counts, n_genes, pct_mt) rather than fixed hard cutoffs.

Question types: any (supporting step).

## Input contract

- raw_counts

## Output contract

- qc_filtered_counts

## When not to use

- Never apply one global fixed MT% threshold across heterogeneous tissues or tumor vs normal without inspecting distributions.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Heumos et al. Nat Rev Genet 2023 (PMC10066026, Section 'Filtering low-quality cells and noise correction').

## How to run

The code lives in the pack skill `bio-single-cell-preprocessing`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
