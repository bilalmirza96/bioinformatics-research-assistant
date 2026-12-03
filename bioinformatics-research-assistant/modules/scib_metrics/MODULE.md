# scib-metrics (GPU-accelerated)

BRA module (own; code from not yet recorded)

Stage: S05 Batch Correction, Atlas Integration & Query-to-Reference Mapping. Ecosystem: Python. Evidence level: unverified.

## What it answers

Mandatory quantitative audit of every integration run (Batch ASW, iLISI, PCR, cLISI, NMI, ARI, Isolated Label F1/ASW) against unintegrated/PCA baselines.

Question types: atlas_mapping.

## Input contract

- integrated_latent_space
- batch_key
- cell_type_labels

## Output contract

- batch_bio_scorecard

## When not to use

- Requires at least coarse cell labels for biological conservation metrics.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Luecken et al. Nat Methods 2022;19(1):41-50 (doi:10.1038/s41592-021-01336-8); Kassab et al. bioRxiv 2026.02.10.705093.

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
