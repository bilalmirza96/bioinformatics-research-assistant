# scRatio (Flow-Based Density Ratio DA)

BRA module (own; code from not yet recorded)

Stage: S07 Differential Expression & Compositional/Differential Abundance. Ecosystem: Python. Evidence level: unverified.

## What it answers

Condition-aware flow matching for exact-likelihood cell-level density ratio estimation across experimental conditions (Feb 2026).

Question types: differential_expression, composition_change.

## Input contract

- integrated_latent_space
- condition_labels

## Output contract

- cell_level_log_density_ratios

## When not to use

- Emerging method (arXiv Feb 2026); validate findings against Milo / scCODA.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Antipov, Palma, Consoli, Gunnemann, Dittadi & Theis, arXiv:2602.24201v1 (Feb 27, 2026).

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
