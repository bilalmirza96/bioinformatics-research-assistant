# DecontX

BRA module (own; code from https://github.com/campbio/decontX)

Stage: S02 Quality Control, Ambient RNA Removal & Doublet Detection. Ecosystem: R. Evidence level:
peer_reviewed.

## What it answers

DecontX estimates the contamination fraction of each cell with a Bayesian model and returns decontaminated
counts. It works on a filtered count matrix and does not need empty droplets; the raw matrix can be passed as
background when it exists. CPU only. In BRA it runs after doublet detection.

Question types: any (supporting step).

Natural next steps (extensions): `mad_qc`.

## Input contract

- raw_counts

## Output contract

- decontaminated_counts

## When not to use

- Never run before doublet detection (author decision 2026-11-29).
- Estimates depend on the cell cluster labels; the default clustering finds broad cell types only (decontX
  vignette).
- Output counts are floating point; round them before a Seurat object or any count model (decontX vignette).
- When the raw droplet matrix exists, pass it as background; otherwise contamination is estimated from the other
  clusters in the filtered matrix (decontX vignette).
- Janssen et al. 2023: CellBender estimated background more precisely than DecontX and SoupX.

## Author decisions (these win)

- Author decision 2026-11-29 (restated 2026-12-02, A2): doublet detection runs before SoupX or DecontX;
  CellBender may run first on the raw droplet matrix. Enforced by BRA lint S16. This overrides the pack order
  and any registry text that calls the order an open conflict.

## Evidence

- Method paper: Yang S, Corbett SE, Koga Y, et al. Decontamination of ambient RNA in single-cell RNA-seq with
  DecontX. Genome Biology 2020. doi:10.1186/s13059-020-1950-6 (PMID 32138770). Crossref type journal-article,
  checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://bioconductor.org/packages/release/bioc/html/decontX.html (HTTP 200 on 2026-12-02). Install:
  `BiocManager::install("decontX")`.
- Independent benchmark: doi:10.1186/s13059-023-02978-x. Janssen et al., Genome Biology 2023 compared
  CellBender, DecontX and SoupX against genotype-based truth in mouse kidney: CellBender gave the most precise
  background estimates and the largest gain in marker gene detection; clustering and classification changed
  little.
- Notes: Paper is the DecontX paper the package DESCRIPTION names (Yang et al. 2020). The registry's
  contraindication text called the order an open conflict; the author decision settles it (doublets first) and
  the text was replaced. Example follows vignettes/decontX.Rmd with scDblFinder added first; parsed with R but
  not run (decontX is not installed on the build machine). The doublets-first lead (Meier et al., bioRxiv 2026,
  doi:10.64898/2026.10.13.758369) was not opened here.

## How to run

`example.R` in this folder: scDblFinder on the raw counts first, then `decontX(sce)` as the vignette shows (with
the `background` variant as comments), then the doublet calls are saved with the corrected matrix. Parsed with R
but not run (decontX is not installed on the build machine).

Code source: https://github.com/campbio/decontX, retrieved 2026-12-02. Upstream licence: MIT + file LICENSE
(decontX DESCRIPTION, version 1.10.0; same on the Bioconductor page)

## How to cite

Yang S, Corbett SE, Koga Y, et al. Decontamination of ambient RNA in single-cell RNA-seq with DecontX. Genome
Biology 2020. doi:10.1186/s13059-020-1950-6
