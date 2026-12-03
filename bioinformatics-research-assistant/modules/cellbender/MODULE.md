# CellBender

BRA module (own; code from https://github.com/broadinstitute/CellBender)

Stage: S02 Quality Control, Ambient RNA Removal & Doublet Detection. Ecosystem: Python. Evidence level:
peer_reviewed.

## What it answers

CellBender `remove-background` fits a deep generative model to the raw droplet matrix of one capture. It calls
cells and removes counts from ambient RNA and barcode swapping. **A CUDA GPU is highly recommended** (the
documentation gives about 30 minutes for its tutorial dataset on one GPU); no pretrained model is downloaded. In
BRA it is the one ambient tool that may run before doublet detection.

Question types: any (supporting step).

Natural next steps (extensions): `scdblfinder`, `mad_qc`.

## Input contract

- unfiltered_droplets

## Output contract

- decontaminated_counts
- called_cells

## When not to use

- Needs the raw droplet matrix: it cannot run on a filtered matrix or an h5ad without empty droplets.
- Do no preprocessing, feature selection or barcode selection first (CellBender tutorial).
- A CUDA GPU is highly recommended; a full dataset is slow on CPU (CellBender documentation).
- Seurat's Read10X_h5 cannot read the output file directly; the tutorial gives a ptrepack step.
- Janssen et al. 2023: background removal changes clustering little and can distort fine structure.

## Author decisions (these win)

- Author decision 2026-11-29 (restated 2026-12-02, A2): doublet detection runs before SoupX or DecontX;
  CellBender may run first on the raw droplet matrix. Enforced by BRA lint S16. This overrides the pack order
  and any registry text that calls the order an open conflict.

## Evidence

- Method paper: Fleming SJ, Chaffin MD, Arduini A, et al. Unsupervised removal of systematic background noise
  from droplet-based single-cell experiments using CellBender. Nature Methods 2023.
  doi:10.1038/s41592-023-01943-7 (PMID 37550580). Crossref type journal-article, checked 2026-12-02 by
  `tools/verify_evidence.py`.
- Package: https://github.com/broadinstitute/CellBender (HTTP 200 on 2026-12-02). Install: `pip install
  cellbender`.
- Independent benchmark: doi:10.1186/s13059-023-02978-x. Janssen et al., Genome Biology 2023 compared
  CellBender, DecontX and SoupX against genotype-based truth in mouse kidney: CellBender gave the most precise
  background estimates and the largest gain in marker gene detection; clustering and classification changed
  little.
- Notes: Paper is the one the CellBender documentation asks users to cite. Needs a GPU for practical speed.
  Example follows docs/source/usage/index.rst and docs/source/tutorial/index.rst, with scanpy's Scrublet call
  added after CellBender as the author decision requires; compiled with Python but not run. CellBender's own
  seed option was not checked. The registry's claim that CellBender is the only ambient tool shown to preserve
  doublet detection rests on Meier et al., bioRxiv 2026, doi:10.64898/2026.10.13.758369, which was not opened
  here.

## How to run

`example.py` in this folder: `cellbender remove-background --cuda` on the raw matrix (called through
`subprocess`), load the output with scanpy and `anndata_from_h5`, then doublet detection with
`scanpy.pp.scrublet` (seed 42). Compiled with Python but not run.

Code source: https://github.com/broadinstitute/CellBender, retrieved 2026-12-02. Upstream licence: BSD 3-Clause
(CellBender LICENSE file; copyright Broad Institute, Inc. 2019)

## How to cite

Fleming SJ, Chaffin MD, Arduini A, et al. Unsupervised removal of systematic background noise from droplet-based
single-cell experiments using CellBender. Nature Methods 2023. doi:10.1038/s41592-023-01943-7
