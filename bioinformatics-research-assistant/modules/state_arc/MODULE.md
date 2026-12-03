# STATE (Arc Institute Virtual Cell)

BRA module (own; code from not yet recorded)

Stage: S12 Perturbation Modeling, In-Silico Screening & Virtual Cells. Ecosystem: Python. Evidence level: unverified.

## What it answers

Arc Institute's first-generation virtual cell model (June 2025) predicting cellular perturbation responses across diverse contexts via state-transition modeling.

Question types: perturbation_response.

## Input contract

- raw_counts
- perturbation_labels
- cell_context

## Output contract

- predicted_perturbed_cells

## When not to use

- Virtual Cell Challenge 2026 (Nov 2026) showed zero-shot unseen-cell-line transfer remains hard (top models recover 44% of gap to replicate and struggle with cell-line-specific differences); benchmark vs linear + reference-transfer baselines.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Arc Institute Virtual Cell Challenge 2026 Wrap-Up (Nov 19, 2026).

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
