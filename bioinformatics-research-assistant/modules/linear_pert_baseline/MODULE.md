# PCA + Linear Perturbation Baseline (Ahlmann-Eltze)

BRA module (own; code from not yet recorded)

Stage: S12 Perturbation Modeling, In-Silico Screening & Virtual Cells. Ecosystem: Hybrid. Evidence level: unverified.

## What it answers

MANDATORY null/simple baseline for every perturbation prediction benchmark; Ahlmann-Eltze et al. (Nat Methods 2025) showed deep models often fail to beat it on naive metrics.

Question types: perturbation_response.

## Input contract

- log1p_matrix
- perturbation_labels

## Output contract

- baseline_perturbation_predictions

## When not to use

- Not a mechanistic model for nonlinear epistatic interactions; serves as required calibration bar.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Ahlmann-Eltze, Huber & Anders, Nat Methods 2025 Aug;22(8):1657-1661 (PMID:40759747, PMC12328236, doi:10.1038/s41592-025-02772-6).

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
