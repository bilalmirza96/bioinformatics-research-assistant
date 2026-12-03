# CellBender

BRA module (own; code from not yet recorded)

Stage: S02 Quality Control, Ambient RNA Removal & Doublet Detection. Ecosystem: Python. Evidence level: unverified.

## What it answers

Deep generative model for joint empty-droplet calling and ambient RNA removal; ONLY ambient tool shown to preserve/improve downstream doublet detection.

Question types: any (supporting step).

## Input contract

- unfiltered_droplets

## Output contract

- decontaminated_counts
- called_cells

## When not to use

- Cannot run on pre-filtered count matrices/.h5ad lacking empty droplets; requires GPU for practical speed.

## Author decisions (these win)

- Author decision 2026-11-29 (restated 2026-12-02, A2): doublet detection runs before SoupX or DecontX; CellBender may run first on the raw droplet matrix. Enforced by BRA lint S16. This overrides the pack order and any registry text that calls the order an open conflict.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Fleming et al. Nat Methods 2023 (doi:10.1038/s41592-023-01943-7); Meier et al. bioRxiv 2026.10.13.758369 (Posted Oct 17, 2026, doi:10.64898/2026.10.13.758369).

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
