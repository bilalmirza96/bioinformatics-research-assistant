# Analytic Pearson Residuals (Scanpy / SCTransform v2)

BRA module (own; code from https://scanpy.readthedocs.io/en/stable/tutorials/experimental/pearson_residuals.html)

Stage: S03 Normalization, Variance Stabilization & Feature Selection. Ecosystem: Hybrid. Evidence level: peer_reviewed.

## What it answers

Normalizes UMI counts as analytic Pearson residuals from a null model with no biological variation, and selects
variable genes by residual variance; an alternative to the shifted logarithm before PCA and clustering.

Question types: any (supporting step).

Natural next steps (extensions, not answers): `pca`, `leiden`.

## Tools in this module

- **Analytic Pearson residuals (scanpy)**:
  `sc.experimental.pp.highly_variable_genes(flavor="pearson_residuals")` and
  `sc.experimental.pp.normalize_pearson_residuals`. This is the tool in `example.py`.
- **SCTransform v2 (R, sctransform through Seurat)**: residuals from a regularized negative binomial regression.
  Paper: Choudhary & Satija, Genome Biology 2022, doi:10.1186/s13059-021-02584-9. Package:
  https://cran.r-project.org/package=sctransform. No code for it in this module; use the Seurat documentation.

## Input contract

- raw_counts

## Output contract

- pearson_residuals

## When not to use

- Do not pass Pearson residuals to count models (scVI family, DESeq2, edgeR); keep raw counts in a layer.
- normalize_pearson_residuals returns a dense matrix; select variable genes first (scanpy tutorial).
- Needs UMI counts; the null model is written for UMI data (Lause 2021).

## Author decisions (these win)

- Author decision (research-protocol.md; restated in the module batch brief 2026-12-02; BRA lint S2): QC
  filtering runs before normalization.
- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.

## Evidence

- Method paper: Lause J, Berens P, Kobak D. Analytic Pearson residuals for normalization of single-cell RNA-seq
  UMI data. Genome Biology 2021. doi:10.1186/s13059-021-02451-7 (PMID 34488842). Crossref type journal-article,
  checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/scanpy/ (HTTP 200 on 2026-12-02). Install: `pip install 'scanpy[leiden]'`.
- Benchmark (doi:10.1038/s41592-023-01814-1, opened on Crossref 2026-12-02): Ahlmann-Eltze & Huber 2023 compared
  transformation families (delta method, model residuals, latent expression, factor analysis): the logarithm
  with a pseudo-count followed by PCA performed as well as or better than the more sophisticated alternatives.
- Notes: Combined id. Tool 1 (the example): scanpy.experimental.pp analytic Pearson residuals (Lause, Berens,
  Kobak 2021). Tool 2: SCTransform v2 in R, regularized negative binomial regression residuals; paper
  doi:10.1186/s13059-021-02584-9 (Choudhary & Satija, Genome Biology 2022, PMID 35042561; Crossref
  journal-article, opened 2026-12-02); package https://cran.r-project.org/package=sctransform (HTTP 200 on
  2026-12-02), called from Seurat as SCTransform(vst.flavor = "v2"). No SCTransform code is in this module. The
  tutorial notebook source is
  https://github.com/scverse/scanpy/blob/main/docs/tutorials/experimental/pearson_residuals.ipynb. Example
  parsed with Python but not run (version_tested empty).

## How to run

`example.py` in this folder: QC filtering, variable genes by Pearson residual variance, raw counts kept in
`layers["counts"]`, `normalize_pearson_residuals`, then PCA, neighbours and Leiden with seed 42. Parsed with
Python and linted (`bra_gate.py lint`, 0 hard, 0 warnings) but not run. CPU only; no model download.

Code source: https://scanpy.readthedocs.io/en/stable/tutorials/experimental/pearson_residuals.html, retrieved
2026-12-02. Upstream licence: BSD-3-Clause (scanpy LICENSE). Design records a reason for every setting (D9).

## How to cite

Lause J, Berens P, Kobak D. Genome Biology 2021;22(1):258. doi:10.1186/s13059-021-02451-7
