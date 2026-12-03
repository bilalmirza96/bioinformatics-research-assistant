# Analytic Pearson Residuals (Scanpy / SCTransform v2)

BRA module (own; code from not yet recorded)

Stage: S03 Normalization, Variance Stabilization & Feature Selection. Ecosystem: Hybrid. Evidence level: unverified.

## What it answers

Preserves biological variance of rare cell types and highly expressed genes without over-inflating low-count noise; strong for HVG selection and rare-population detection.

Question types: any (supporting step).

## Input contract

- raw_counts

## Output contract

- pearson_residuals

## When not to use

- Do not use as input to count-based DE or scVI; memory-intensive if densified across all genes.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Lause et al. Genome Biol 2021; Ahlmann-Eltze & Huber Nat Methods 2023.

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
