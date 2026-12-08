# GSVA and ssGSEA sample-level signature scores

BRA module (own; code from https://bioconductor.org/packages/release/bioc/vignettes/GSVA/inst/doc/GSVA.html)

Stage: S08 Gene Programs, Pathway Activity & Gene Regulatory Networks. Ecosystem: R. Evidence level: peer_reviewed.

## What it answers

Scores a fixed gene signature in each bulk or pseudobulk sample with GSVA or ssGSEA. The result is one value per
signature and patient: the patient-level feature that the survival stage freezes and hands to a survival or
response model, in this cohort or in a validation cohort.

Question types: pathway_program, signature_validation.

## Input contract

- bulk_expression_matrix
- gene_sets
- one_sample_per_patient
- The feature is frozen in `bra/feature_freeze.json` before any outcome column is read (`bra_gate.py freeze`).

## Output contract

- signature_scores_per_sample

## When not to use

- GSVA scores depend on the other samples in the matrix (kernel CDF across samples): scoring discovery and
  validation cohorts together leaks information; score each cohort alone, or use ssGSEA with normalize=FALSE for
  single-sample scores.
- A bulk signature score can support a signature association; it does not show which cell type expresses the
  signature.
- Use kcdf="Poisson" only for integer counts; keep the default for log-CPM, log-TPM or microarray values (GSVA
  vignette).
- Very small gene sets give unstable scores; set minSize and report how many signature genes were found.
- Do not score single cells with it as a default; this module is for bulk or pseudobulk samples.

## Author decisions (these win)

- Author directive A1 of 2026-12-02: BRA fits survival and response models on omics-derived patient features;
  CRA keeps registry and clinical-cohort survival and writes the prose. The feature is frozen in
  bra/feature_freeze.json before any outcome column is read (gate F1-F6, `bra_gate.py freeze`).

## Evidence

- Method paper: Hanzelmann S, Castelo R, Guinney J. GSVA: gene set variation analysis for microarray and RNA-Seq
  data. BMC Bioinformatics 2013;14:7. doi:10.1186/1471-2105-14-7 (the package's CITATION).
- ssGSEA: Barbie DA, et al. Nature 2009;462:108-112 (not checked on Crossref).
- Package: https://bioconductor.org/packages/release/bioc/html/GSVA.html.
- Independent benchmark: none recorded.

## How to run

`example.R`: `gsvaParam(X, gs)` then `gsva()`, as the vignette's Quick start shows, and the same call with
`ssgseaParam(X, gs)` (retrieved 2026-12-02). Run on 2026-12-02 with GSVA 2.6.15. Upstream licence: Artistic-2.0.

Process rules (time origin, events per variable, proportional hazards, cohorts kept apart): `skills/internal/survival/SKILL.md`.

## How to cite

Hanzelmann S, Castelo R, Guinney J. BMC Bioinformatics 2013;14:7. doi:10.1186/1471-2105-14-7
