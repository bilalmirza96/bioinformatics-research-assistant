# dreamlet (R) / dreampy (Python)

BRA module (own; code from not yet recorded)

Stage: S07 Differential Expression & Compositional/Differential Abundance. Ecosystem: Hybrid. Evidence level: unverified.

## What it answers

Pseudobulk voom precision-weighted linear mixed models with empirical Bayes moderation for paired/repeated-measures, nested donor-batch, or longitudinal designs (e.g., ~ condition + (1|donor_id) + (1|batch)).

Question types: differential_expression, composition_change.

## Input contract

- raw_counts
- cell_type_labels
- hierarchical_donor_design

## Output contract

- mixed_model_de_table

## When not to use

- Unnecessary for simple 2-group unpaired designs without random effects; exclude cell types with <3 donors/group.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Hoffman et al. bioRxiv 2023.03.17.533005 (dreamlet); Wells, Shahnawaz & Jones bioRxiv 2026.03.21.713408 (Posted Mar 24, 2026, doi:10.64898/2026.03.21.713408; CD4 Treg adjusted p-value Pearson r=0.9999997 vs R dreamlet).

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
