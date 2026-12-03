# Nicheformer

BRA module (own; code from not yet recorded)

Stage: S14 Spatial Transcriptomics & Cross-Modal Tissue Architecture. Ecosystem: Python. Evidence level: unverified.

## What it answers

First transformer foundation model jointly pre-trained on dissociated scRNA-seq + spatial transcriptomics (Nat Methods Dec 2025) for niche/label transfer and spatial context prediction.

Question types: spatial_niche.

## Input contract

- raw_counts
- spatial_coords_optional

## Output contract

- spatial_niche_embeddings
- predicted_niches

## When not to use

- High GPU requirement; benchmark against BANKSY / Squidpy baselines on target tissue.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Schaar et al. Nat Methods 2025 Dec;22(12):2525-2538.

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
