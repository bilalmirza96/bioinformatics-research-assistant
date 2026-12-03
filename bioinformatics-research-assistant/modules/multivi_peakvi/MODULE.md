# MultiVI / PeakVI (scvi-tools)

BRA pointer module (code in pack skill scvi-tools)

Stage: S13 Single-Cell Multi-Omics (ATAC, CITE-seq, TCR/BCR, Long-Read). Ecosystem: Python. Evidence level: unverified.

## What it answers

Deep generative joint integration of paired 10x Multiome (RNA + ATAC) and unpaired/partially paired RNA-only or ATAC-only cohorts.

Question types: multiomic_regulation.

## Input contract

- raw_counts
- scatac_peak_matrix
- batch_key

## Output contract

- joint_rna_atac_latent

## When not to use

- Requires GPU; check peak-calling harmonization across batches.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Ashuach et al. Nat Methods 2023; sc-best-practices 2026.

## How to run

The code lives in the pack skill `scvi-tools`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
