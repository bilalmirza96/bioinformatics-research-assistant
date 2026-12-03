# BPCells (Seurat v5 on-disk)

BRA module (own; code from not yet recorded)

Stage: S00 Data Infrastructure, Storage & Out-of-Core Scaling. Ecosystem: R. Evidence level: unverified.

## What it answers

R/Seurat v5 bit-packed disk-backed matrices enabling million-cell PCA/clustering on standard HPC RAM.

Question types: any (supporting step).

## Input contract

- count_matrix

## Output contract

- bitpacked_disk_matrix

## When not to use

- Python-only scverse pipelines.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Hao et al. Nat Biotechnol 2024 (Seurat v5).

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
