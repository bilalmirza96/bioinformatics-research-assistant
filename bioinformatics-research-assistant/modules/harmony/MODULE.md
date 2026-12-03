# Harmony

BRA pointer module (code in pack skill bio-single-cell-batch-integration)

Stage: S05 Batch Correction, Atlas Integration & Query-to-Reference Mapping. Ecosystem: Hybrid. Evidence level: peer_reviewed.

## What it answers

Fast CPU batch correction of a PCA embedding; the first method to try for simple to moderate batch effects, and
the simple baseline before deep models. Returns an embedding, not corrected counts.

Question types: atlas_mapping.

Natural next steps (extensions, not answers): `scib_metrics`, `symphony`, `leiden`.

## Input contract

- pca_embedding
- batch_key

## Output contract

- integrated_latent_space

## When not to use

- Returns a corrected embedding only; it does not output corrected counts.
- On complex atlas-level tasks the scIB benchmark names scANVI, Scanorama, scVI and scGen as the methods that
  perform well (Luecken 2022).

## Author decisions (these win)

- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.

## Evidence

- Method paper: Korsunsky I, Millard N, Fan J, et al. Fast, sensitive and accurate integration of single-cell
  data with Harmony. Nature Methods 2019. doi:10.1038/s41592-019-0619-0 (PMID 31740819). Crossref type
  journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://cran.r-project.org/package=harmony (HTTP 200 on 2026-12-02). Install:
  `install.packages("harmony")`.
- Benchmark (doi:10.1186/s13059-019-1850-9, opened on Crossref 2026-12-02): Tran et al. 2020 (14 methods, five
  scenarios): Harmony, LIGER and Seurat 3 are the recommended methods; Harmony is recommended as the first to
  try because of its much shorter runtime.
- Notes: Python port: harmonypy, https://pypi.org/project/harmonypy/ (pip install harmonypy; HTTP 200 on
  2026-12-02); its README asks users to cite Korsunsky et al. 2019 and also names a Harmony2 preprint,
  doi:10.64898/2026.03.16.711825 (not opened). A second benchmark, Luecken et al. 2022
  (doi:10.1038/s41592-021-01336-8, opened), does not name Harmony among its top methods on complex tasks.

## How to run

The code lives in the pack skill `bio-single-cell-batch-integration`. Invoke that skill; this page adds only the
metadata BRA needs to suggest the method. It covers Harmony on a PCA embedding. Score the result with the
`scib_metrics` module against the unintegrated baseline. Design records a reason for every setting (D9).

## How to cite

Korsunsky I, Millard N, Fan J, et al. Nature Methods 2019;16(12):1289-1296. doi:10.1038/s41592-019-0619-0
