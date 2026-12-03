# Tricycle / Scanpy score_genes_cell_cycle

BRA module (own; code from https://bioconductor.org/packages/release/bioc/vignettes/tricycle/inst/doc/tricycle.html)

Stage: S03 Normalization, Variance Stabilization & Feature Selection. Ecosystem: R. Evidence level: peer_reviewed.

## What it answers

Estimates a continuous cell-cycle position (0 to 2pi) by projecting library-size-normalized log expression onto
a fixed reference embedding; inspect the result before any regression, because proliferation can be biological
signal.

Question types: any (supporting step).

Natural next steps (extensions, not answers): `pca`, `leiden`.

## Tools in this module

- **tricycle (R/Bioconductor)**: continuous cell-cycle position by projection onto a fixed reference. This is
  the tool in `example.R`.
- **scanpy `sc.tl.score_genes_cell_cycle`**: S and G2M scores and a discrete phase from gene lists the user
  supplies. Package: https://pypi.org/project/scanpy/ (scanpy paper doi:10.1186/s13059-017-1382-0). No code for
  it in this module; the `scanpy` pack skill owns scanpy code.

## Input contract

- log1p_matrix
- gene_ids_and_species

## Output contract

- cell_cycle_position
- cell_cycle_stage

## When not to use

- Blindly regressing out cell cycle in tumor cohorts destroys malignant cycling states.
- Input must be library-size normalized before the tricycle functions (vignette).
- The built-in reference covers human and mouse; other species need a new reference (vignette).
- estimate_Schwabe_stage is a convenience stage caller and not part of the tricycle method (vignette).

## Author decisions (these win)

- Author decision (research-protocol.md; restated in the module batch brief 2026-12-02; BRA lint S2): QC
  filtering runs before normalization.
- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.

## Evidence

- Method paper: Zheng SC, Stein-O’Brien G, Augustin JJ, et al. Universal prediction of cell-cycle position using
  transfer learning. Genome Biology 2022. doi:10.1186/s13059-021-02581-y (PMID 35101061). Crossref type
  journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://bioconductor.org/packages/release/bioc/html/tricycle.html (HTTP 200 on 2026-12-02). Install:
  `BiocManager::install("tricycle")`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's citation is a lead only:
  Heumos et al. Nat Rev Genet 2023.
- Notes: Combined id. Tool 1 (the example): tricycle, R/Bioconductor. Tool 2: scanpy.tl.score_genes_cell_cycle,
  a discrete S and G2M score from user-supplied gene lists; its own method reference was not looked up; the
  package paper is doi:10.1186/s13059-017-1382-0 (scanpy, Genome Biology 2018; Crossref journal-article, opened
  2026-12-02), package https://pypi.org/project/scanpy/ (HTTP 200 on 2026-12-02). No scanpy cell-cycle code is
  in this module. Vignette source: https://github.com/hansenlab/tricycle/blob/master/vignettes/tricycle.Rmd
  (DESCRIPTION there: version 1.3.6, GPL-3). Example parsed with R but not run: tricycle is not installed on the
  build machine (version_tested empty). No independent benchmark was opened; the registry's citation (Heumos
  2023) is a review and stays a lead.

## How to run

`example.R` in this folder: `project_cycle_space`, `estimate_cycle_position`, the Top2a check with
`fit_periodic_loess`, and the optional `estimate_Schwabe_stage`, on the example data shipped with the package.
Parsed with R and linted (0 hard, 0 warnings) but not run (tricycle is not installed on the build machine). CPU
only; the reference embedding ships with the package, no download.

Code source: https://bioconductor.org/packages/release/bioc/vignettes/tricycle/inst/doc/tricycle.html, retrieved
2026-12-02. Upstream licence: GPL-3 (tricycle DESCRIPTION). Design records a reason for every setting (D9).

## How to cite

Zheng SC, Stein-O’Brien G, Augustin JJ, et al. Genome Biology 2022;23(1):41. doi:10.1186/s13059-021-02581-y
