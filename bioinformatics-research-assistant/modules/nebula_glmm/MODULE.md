# NEBULA (Single-Cell Negative Binomial Mixed Model)

BRA module (own; code from not yet recorded)

Stage: S07 Differential Expression & Compositional/Differential Abundance. Ecosystem: R. Evidence level: unverified.

## What it answers

Fast single-cell negative-binomial mixed model when cell-level covariates (e.g., continuous pseudotime or spatial distance) must be modeled alongside donor random effects in large cohorts (>=10 donors/group).

Question types: differential_expression, composition_change.

## Input contract

- raw_counts
- donor_id_replicates>=10

## Output contract

- sc_mixed_model_de_table

## When not to use

- Avoid with <10 biological replicates per group (use pseudobulk DESeq2/edgeR/dreamlet instead); verify against pseudobulk.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: He et al. Commun Biol 2021;4(1):629 (doi:10.1038/s42003-021-02146-6); Heumos et al. PMC10066026 Section 'Differential gene expression analysis' (mixed models with donor random effects).

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
