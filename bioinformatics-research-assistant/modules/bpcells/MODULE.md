# BPCells (Seurat v5 on-disk)

BRA module (own; code from https://github.com/bnprks/BPCells)

Stage: S00 Data Infrastructure, Storage & Out-of-Core Scaling. Ecosystem: R. Evidence level: preprint.

## What it answers

BPCells stores a counts matrix in bit-packed files on disk and streams it for computation, so R and Seurat v5
can work with matrices larger than memory. It is a storage and compute layer, not an analysis choice. CPU only;
no model download.

Question types: any (supporting step).

Natural next steps (extensions): `seurat_v3_hvg`, `seurat_rpca`.

## Input contract

- count_matrix

## Output contract

- bitpacked_disk_matrix

## When not to use

- Python-only scverse pipelines (the BPCells README calls its Python package experimental).
- Needs the HDF5 library on the system to install (BPCells README).
- Seurat on-disk layers need v5 assays (Seurat BPCells vignette).

## Author decisions (these win)

- None specific to this module. Author decisions still win over any pack skill or registry text.

## Evidence

- Method paper: Parks B, Greenleaf W. Scalable high-performance single cell data analysis with BPCells. bioRxiv
  2025. doi:10.1101/2025.03.27.645853 (PMID 40236161). Crossref type posted-content, checked 2026-12-02 by
  `tools/verify_evidence.py`.
- Package: https://github.com/bnprks/BPCells (HTTP 200 on 2026-12-02). Install:
  `remotes::install_github("bnprks/BPCells/r")`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's own citation, kept as a lead
  only: Hao et al. Nat Biotechnol 2024 (Seurat v5).
- Notes: Paper is a bioRxiv preprint (the README links it); no journal version is listed on its Crossref record.
  Example follows r/vignettes/pbmc3k.Rmd (Data Loading) and Seurat's vignettes/bpcells_interaction_vignette.Rmd.
  Parsed with R but not run: BPCells is not installed on the build machine. The registry benchmark citation (Hao
  et al. 2024, Seurat v5, doi:10.1038/s41587-023-01767-y, opened on Crossref) is the Seurat v5 paper, not an
  independent benchmark, so benchmark.doi stays empty.

## How to run

`example.R` in this folder: `open_matrix_10x_hdf5`, `write_matrix_dir`, `open_matrix_dir`, as the BPCells basic
tutorial shows, plus the Seurat v5 lines from Seurat's BPCells vignette (as comments). Storage only: nothing is
filtered or normalized. Parsed with R but not run (BPCells is not installed on the build machine).

Code source: https://github.com/bnprks/BPCells, retrieved 2026-12-02. Upstream licence: Apache-2.0 or MIT
(BPCells r/DESCRIPTION, version 0.3.1). The Seurat vignette used for the Seurat v5 lines is MIT + file LICENSE
(Seurat DESCRIPTION).

## How to cite

Parks B, Greenleaf W. Scalable high-performance single cell data analysis with BPCells. bioRxiv 2025.
doi:10.1101/2025.03.27.645853
