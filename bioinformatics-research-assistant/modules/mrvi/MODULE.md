# MrVI (Multi-Resolution Variational Inference)

BRA module (own; code from not yet recorded)

Stage: S05 Batch Correction, Atlas Integration & Query-to-Reference Mapping. Ecosystem: Python. Evidence level: unverified.

## What it answers

Cohort-level deep generative model separating cell-state space (u) from sample-specific variation (z). Preprint Kassab et al. (2026.02.10.705093) recommends HVG, n_latent in [20,40], u=20, n_layers=1, n_hidden=128.

Question types: atlas_mapping.

## Input contract

- raw_counts
- sample_key
- batch_key

## Output contract

- sample_invariant_u
- sample_aware_z
- sample_distance_matrices

## When not to use

- Avoid n_layers=3 (steeply degrades biology conservation per Feb 2026 benchmark); highest compute cost among VAEs.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Boyeau et al. Nat Methods 2025; Kassab, Maniero & da Veiga Beltrame bioRxiv 2026.02.10.705093 (DOI date 2026.02.10, Posted Feb 12, 2026, doi:10.64898/2026.02.10.705093).

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
