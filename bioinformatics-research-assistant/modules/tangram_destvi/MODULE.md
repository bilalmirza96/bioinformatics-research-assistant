# Tangram / DestVI

BRA module (own; code from not yet recorded)

Stage: S14 Spatial Transcriptomics & Cross-Modal Tissue Architecture. Ecosystem: Python. Evidence level: unverified.

## What it answers

Deep-learning mapping of full scRNA-seq transcriptomes to space (Tangram, ~16 min) and continuous within-cell-type state deconvolution (DestVI).

Question types: spatial_niche.

## Input contract

- spatial_spot_counts
- scrna_reference

## Output contract

- mapped_sc_profiles
- continuous_spatial_states

## When not to use

- Tangram can overfit noisy genes; DestVI is compute-heavy (~4.5h in Open Problems).

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Biancalani et al. Nat Methods 2021; Lopez et al. Nat Biotechnol 2022; Open Problems.

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
