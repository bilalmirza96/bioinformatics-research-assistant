# SOLO (scvi-tools)

BRA module (own; code from not yet recorded)

Stage: S02 Quality Control, Ambient RNA Removal & Doublet Detection. Ecosystem: Python. Evidence level: unverified.

## What it answers

Semi-supervised deep generative doublet classifier built on a trained scVI latent space.

Question types: any (supporting step).

## Input contract

- raw_counts
- scvi_model

## Output contract

- doublet_calls

## When not to use

- Overkill if scVI is not already being trained per sample.

## Author decisions (these win)

- Author decision 2026-11-29 (restated 2026-12-02, A2): doublet detection runs before SoupX or DecontX; CellBender may run first on the raw droplet matrix. Enforced by BRA lint S16. This overrides the pack order and any registry text that calls the order an open conflict.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: scvi-tools; sc-best-practices 2026.

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
