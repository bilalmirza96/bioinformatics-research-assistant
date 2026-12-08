# NEBULA (Single-Cell Negative Binomial Mixed Model)

BRA module (own; code from https://github.com/lhe17/nebula)

Stage: S07 Differential Expression & Compositional/Differential Abundance. Ecosystem: R. Evidence level:
peer_reviewed.

## What it answers

Fits a cell-level negative binomial mixed model with a donor random effect; use when cell-level covariates must
be modelled and the cohort has many donors.

Question types: differential_expression.

Extensions a researcher would run next: `pseudobulk_deseq2_edger`, `dreamlet_dreampy`, `decoupler`.

## Input contract

- raw_counts
- donor_id_replicates>=10

## Output contract

- sc_mixed_model_de_table

## When not to use

- Avoid with <10 biological replicates per group (use pseudobulk DESeq2/edgeR/dreamlet instead); verify against
  pseudobulk.
- Testing a subject-level variable (for example condition per donor) needs more than 30 subjects; with fewer,
  use DESeq2 or edgeR on pseudobulk (NEBULA README, 'Special attention paid to testing subject-level
  variables'). This is stricter than the registry's 10 donors per group.
- p-values returned by nebula are raw; adjust them (NEBULA README). Filter genes with convergence code -20 or
  lower.
- Model raw counts with an offset; do not pass normalized counts together with an offset (NEBULA README).

## Author decisions (these win)

- Author decision (module batch brief 2026-12-02; BRA lint S9, L029): differential expression between conditions
  is tested at the donor level, by pseudobulk or a donor-level mixed model, never by a cell-level test across
  conditions.

## Evidence

- Method paper: NEBULA is a fast negative binomial mixed model for differential or co-expression analysis of
  large-scale multi-subject single-cell data. Communications Biology 2021. doi:10.1038/s42003-021-02146-6 (PMID
  34040149). Crossref type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://cran.r-project.org/package=nebula (HTTP 200 on 2026-12-02). Install:
  `install.packages('nebula')`.
- Independent benchmark: none recorded (`benchmark.doi` is empty).

## How to run

`example.R` in this folder follows the NEBULA README on the package's own example data (30 subjects): design
matrix with an intercept, `nebula()` with the subject id of each cell, an offset, and `model = 'NBLMM', reml =
1` as the README advises for subject-level variables; then the convergence filter and BH adjustment (the README
says the p-values are raw). CPU only, no download. Parsed with R, not run (nebula is not installed on the build
machine). Always compare the result with pseudobulk (`pseudobulk_deseq2_edger`).

Code source: https://github.com/lhe17/nebula, retrieved 2026-12-02. Upstream licence: MIT + file LICENSE (nebula
DESCRIPTION, version 1.5.9).

## How to cite

- He L, Davila-Velderrain J, Sumida TS, Hafler DA, Kellis M, Kulminski AM. NEBULA is a fast negative binomial
  mixed model for differential or co-expression analysis of large-scale multi-subject single-cell data. Commun
  Biol 2021;4:629. doi:10.1038/s42003-021-02146-6
