# Tricycle / Scanpy score_genes_cell_cycle

BRA module (own; code from not yet recorded)

Stage: S03 Normalization, Variance Stabilization & Feature Selection. Ecosystem: Hybrid. Evidence level: unverified.

## What it answers

Estimate cell cycle phase; use Tricycle for heterogeneous tissues/tumors. Inspect before regressing—in cancer, proliferation is often biological signal, not noise.

Question types: any (supporting step).

## Input contract

- log1p_matrix

## Output contract

- cell_cycle_phase

## When not to use

- Blindly regressing out cell cycle in tumor cohorts destroys malignant cycling states.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Heumos et al. Nat Rev Genet 2023.

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
