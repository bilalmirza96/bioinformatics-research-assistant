# MrVI (Multi-Resolution Variational Inference)

BRA module (own; code from https://docs.scvi-tools.org/en/stable/tutorials/notebooks/scrna/MrVI_tutorial.html)

Stage: S05 Batch Correction, Atlas Integration & Query-to-Reference Mapping. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Multi-sample deep generative model: a sample-invariant cell-state space (u), a sample-aware space (z), and
per-cell sample-to-sample distances, for cohorts with comparable cells across many samples.

Question types: atlas_mapping, composition_change.

Natural next steps (extensions, not answers): `milo`, `dreamlet_dreampy`, `scib_metrics`.

## Input contract

- raw_counts
- sample_key
- batch_key

## Output contract

- sample_invariant_u
- sample_aware_z
- sample_distance_matrices

## When not to use

- Needs comparable observations across many samples (same tissue or cell line); not for a handful of samples
  (scvi-tools tutorial).
- More resource-intensive than scVI and LDVAE (Kassab 2026 preprint).
- Its per-cell differential expression is exploratory in BRA; between-condition DE claims use pseudobulk or
  donor-level mixed models.

## Author decisions (these win)

- Author decision (module batch brief 2026-12-02; BRA lint S8): scVI-family models take raw counts, passed as
  layer="counts"; never log-normalized values.
- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.
- Author decision (L029; restated in the module batch brief 2026-12-02): between-condition differential
  expression uses pseudobulk or donor-level mixed models, not cell-level tests.

## Evidence

- Method paper: Boyeau P, Hong J, Gayoso A, et al. Deep generative modeling of sample-level heterogeneity in
  single-cell genomics. Nature Methods 2025. doi:10.1038/s41592-025-02808-x (PMID 41083897). Crossref type
  journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/scvi-tools/ (HTTP 200 on 2026-12-02). Install: `pip install -U scvi-tools`.
- Benchmark (doi:10.64898/2026.02.10.705093, opened on Crossref 2026-12-02): Kassab et al. 2026 (preprint; scVI,
  MrVI, LDVAE on four datasets, 960 trainings): MrVI is stable and excels at batch correction in multi-protocol
  settings but is more resource-intensive; scVI performs best overall. One author is an scvi-tools co-author, so
  it is not fully independent.
- Notes: Notebook source: https://github.com/scverse/scvi-tutorials/blob/main/scrna/MrVI_tutorial.ipynb. The
  registry's settings (n_latent 20 to 40, u=20, n_layers=1, n_hidden=128, avoid n_layers=3) were not found in
  the benchmark abstract and are not repeated; only the Crossref abstract of the benchmark was read. GPU
  strongly recommended (the tutorial trains 400 epochs on 30,000 cells). Example parsed with Python but not run
  (version_tested empty).

## How to run

`example.py` in this folder: `MRVI.setup_anndata(adata, layer="counts", sample_key=...)`, training, the `u`
embedding and `get_local_sample_distances`. Seed: `scvi.settings.seed = 42`. The tutorial's differential
expression and abundance calls are shown as comments only. Parsed with Python and linted (0 hard, 0 warnings)
but not run. A GPU is strongly recommended (the tutorial trains 400 epochs on 30,000 cells). No model download.

Code source: https://docs.scvi-tools.org/en/stable/tutorials/notebooks/scrna/MrVI_tutorial.html, retrieved
2026-12-02. Upstream licence: BSD-3-Clause (scvi-tools LICENSE). Design records a reason for every setting (D9).

## How to cite

Boyeau P, Hong J, Gayoso A, et al. Nature Methods 2025;22(11):2264-2274. doi:10.1038/s41592-025-02808-x
