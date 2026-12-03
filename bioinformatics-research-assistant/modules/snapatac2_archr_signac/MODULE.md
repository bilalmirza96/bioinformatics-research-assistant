# SnapATAC2 / ArchR / Signac + AMULET

BRA pointer module (code in pack skill bio-single-cell-scatac-analysis)

Stage: S13 Single-Cell Multi-Omics (ATAC, CITE-seq, TCR/BCR, Long-Read). Ecosystem: Hybrid. Evidence level: unverified.

## What it answers

End-to-end scATAC-seq analysis: SnapATAC2 (Rust/Python, scales to millions of cells via spectral embedding), ArchR/Signac (R); pair with AMULET fragment-overlap doublet detection.

Question types: multiomic_regulation.

## Input contract

- scatac_fragments

## Output contract

- atac_embeddings
- atac_peaks
- atac_doublets

## When not to use

- Do not use RNA-only doublet callers alone on scATAC; AMULET catches homotypic doublets via >2 fragments per diploid locus.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Zhang et al. Nat Methods 2024 (SnapATAC2); Heumos et al. 2023.

## How to run

The code lives in the pack skill `bio-single-cell-scatac-analysis`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
