# SoupX

BRA module (own; code from https://github.com/constantAmateur/SoupX)

Stage: S02 Quality Control, Ambient RNA Removal & Doublet Detection. Ecosystem: R. Evidence level: peer_reviewed.

## What it answers

Estimates and removes ambient RNA counts ("the soup") from one droplet channel when the unfiltered droplet
matrix is available. CPU only. In BRA it runs after doublet detection.

Question types: any (supporting step).

## Input contract

- Unfiltered droplet matrix and filtered cell matrix of one capture (a Cell Ranger `outs` folder for `load10X`).
- Cluster labels for the cells (`load10X` reads the Cell Ranger clusters; otherwise `setClusters`).
- Doublet calls already made on the uncorrected counts (see Author decisions).

## Output contract

- Corrected count matrix that replaces the original table of counts downstream.
- The estimated contamination fraction (rho), reported with the result.

## When not to use

- No unfiltered droplet matrix: the soup profile cannot be estimated.
- Very homogeneous data (one cell type, a cell line) or a few hundred cells or fewer: `autoEstCont` can fail or
  give unrealistic estimates (SoupX README, FAQ).
- A later step needs integer counts: `adjustCounts` returns non-integer counts by default; use `roundToInt=TRUE`
  (SoupX vignette).
- Never before doublet detection.

## Author decisions (these win)

- Author decision 2026-11-29 (restated 2026-12-02, A2): doublet detection runs before SoupX or DecontX;
  CellBender may run first on the raw droplet matrix. Enforced by BRA lint S16. This overrides the pack order
  and any registry text that calls the order an open conflict.

## Evidence

- Method paper: Young MD, Behjati S. SoupX removes ambient RNA contamination from droplet-based single-cell RNA
  sequencing data. GigaScience 2020. doi:10.1093/gigascience/giaa151 (PMID 33367645). Crossref type
  journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://cran.r-project.org/package=SoupX (version 1.6.2 on CRAN, HTTP 200 on 2026-12-02).
- Independent benchmark: none recorded yet (`benchmark.doi` is empty). The registry cites Meier et al., bioRxiv
  2026, doi:10.64898/2026.10.13.758369 for the doublets-first order; that DOI has not been checked here.

## How to run

`example.R` in this folder: scDblFinder on the raw counts first, then `load10X`, `autoEstCont`, `adjustCounts`
as the SoupX README Quickstart and vignette show. Code source: https://github.com/constantAmateur/SoupX
(README.md and `vignettes/pbmcTutorial.Rmd`), retrieved 2026-12-02. Upstream licence: GPL-2 (package
DESCRIPTION); the README licence section says GPL version 3. The example was parsed with R but not run (SoupX is
not installed on the build machine).

## How to cite

Young MD, Behjati S. GigaScience 2020;9(12):giaa151. doi:10.1093/gigascience/giaa151
