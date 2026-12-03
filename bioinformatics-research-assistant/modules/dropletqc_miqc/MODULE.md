# DropletQC / miQC

BRA module (own; code from not yet recorded)

Stage: S02 Quality Control, Ambient RNA Removal & Doublet Detection. Ecosystem: R. Evidence level: unverified.

## What it answers

Detect damaged/empty cells via nuclear fraction (DropletQC, needs unspliced counts) or mixture-model MT% vs gene count (miQC).

Question types: any (supporting step).

## Input contract

- raw_counts

## Output contract

- damaged_cell_flags

## When not to use

- DropletQC requires intronic/exonic counts; miQC can misclassify metabolically active cells (e.g., hepatocytes, cardiomyocytes).

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Heumos et al. Nat Rev Genet 2023.

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
