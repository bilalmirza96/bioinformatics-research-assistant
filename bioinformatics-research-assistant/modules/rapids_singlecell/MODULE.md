# rapids-singlecell

BRA module (own; code from https://github.com/scverse/rapids_singlecell-notebooks)

Stage: S00 Data Infrastructure, Storage & Out-of-Core Scaling. Ecosystem: Python. Evidence level: preprint.

## What it answers

rapids-singlecell runs the Scanpy preprocessing, PCA, neighbours, UMAP and Leiden steps on an NVIDIA GPU with an
AnnData-first API. Use it when a dataset is large enough that CPU runs are slow. **Needs an NVIDIA GPU with
CUDA**; no model download.

Question types: any (supporting step).

Natural next steps (extensions): `harmony`, `leiden`, `scvi`.

## Input contract

- h5ad_or_zarr
- nvidia_gpu

## Output contract

- gpu_anndata

## When not to use

- No NVIDIA GPU with CUDA available.
- Small datasets, where the CPU run is already fast.
- The GPU neighbour search is exact while Scanpy's CPU search is approximate, so results differ slightly from a
  CPU run (tutorial notebook).
- Argument names follow the current API (rng); older releases use random_state.

## Author decisions (these win)

- None specific to this module. Author decisions still win over any pack skill or registry text.

## Evidence

- Method paper: Dicks S, Heumos L, May L, et al. GPU-accelerated single-cell analysis at scale with
  rapids-singlecell. arXiv 2026. doi:10.48550/arXiv.2603.02402. Checked 2026-12-02 by the build agent: DataCite
  record of doi:10.48550/arXiv.2603.02402 opened (resourceTypeGeneral Preprint, publisher arXiv, 2026); Crossref
  returns 404 because arXiv DOIs are registered with DataCite; package.url HTTP 200.
- Package: https://pypi.org/project/rapids-singlecell/ (HTTP 200 on 2026-12-02). Install: `pip install
  rapids-singlecell-cu13  (or rapids-singlecell-cu12; match the CUDA version)`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's own citation, kept as a lead
  only: sc-best-practices 2026 GPU chapter.
- Notes: Paper is an arXiv preprint (the README asks users to cite it). arXiv DOIs are registered with DataCite,
  not Crossref, so tools/verify_evidence.py cannot resolve it; the DataCite record (api.datacite.org) was opened
  by hand: resourceTypeGeneral Preprint, publisher arXiv, 2026, first author Dicks. evidence_level preprint was
  therefore set by the build agent, not by the tool. Needs an NVIDIA GPU. Example follows the tutorial notebook
  01_basic_workflow.ipynb; compiled with Python but not run (no GPU or package on the build machine).

## How to run

`example.py` in this folder follows the tutorial notebook `01_basic_workflow.ipynb`: move the matrix to the GPU,
QC metrics, normalize, variable genes, scale, PCA, neighbours, UMAP, Leiden. The input must already be
per-capture QC'd and doublet-called (stage S02). Raw counts are kept in `layers["counts"]`. `rng=42` is passed
to the stochastic steps. Compiled with Python but not run (no GPU on the build machine).

Code source: https://github.com/scverse/rapids_singlecell-notebooks, retrieved 2026-12-02. Upstream licence: MIT
(LICENSE files of scverse/rapids_singlecell and scverse/rapids_singlecell-notebooks)

## How to cite

Dicks S, Heumos L, May L, et al. GPU-accelerated single-cell analysis at scale with rapids-singlecell. arXiv
2026. doi:10.48550/arXiv.2603.02402
