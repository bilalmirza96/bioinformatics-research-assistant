# LDVAE (Linearly Decoded VAE)

BRA module (own; code from https://docs.scvi-tools.org/en/stable/tutorials/notebooks/scrna/linear_decoder.html)

Stage: S05 Batch Correction, Atlas Integration & Query-to-Reference Mapping. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

scVI with a linear decoder (LinearSCVI): each latent factor has gene loadings, so the latent space can be read
as gene programs; trades some accuracy for interpretability.

Question types: atlas_mapping, pathway_program.

Natural next steps (extensions, not answers): `scib_metrics`, `cnmf`, `spectra`.

## Input contract

- raw_counts
- batch_key

## Output contract

- integrated_latent_space
- interpretable_gene_loadings

## When not to use

- Less flexible than nonlinear scVI; the method paper describes interpretability without sacrificing much
  accuracy, not equal accuracy.
- Needs raw counts; never log-normalized values.
- Latent factors are not ordered by variance explained, unlike PCA (scvi-tools tutorial).

## Author decisions (these win)

- Author decision (module batch brief 2026-12-02; BRA lint S8): scVI-family models take raw counts, passed as
  layer="counts"; never log-normalized values.
- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.
- Author decision (research-protocol.md; restated in the module batch brief 2026-12-02; BRA lint S2): QC
  filtering runs before normalization.

## Evidence

- Method paper: Svensson V, Gayoso A, Yosef N, et al. Interpretable factor models of single-cell RNA-seq via
  variational autoencoders. Bioinformatics 2020. doi:10.1093/bioinformatics/btaa169 (PMID 32176273). Crossref
  type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/scvi-tools/ (HTTP 200 on 2026-12-02). Install: `pip install -U scvi-tools`.
- Benchmark (doi:10.64898/2026.02.10.705093, opened on Crossref 2026-12-02): Kassab et al. 2026 (preprint; scVI,
  MrVI, LDVAE on four datasets, 960 trainings): scVI performs best overall; LDVAE can better preserve biological
  structure in some datasets; HVG-only training generally beats full-gene training. One author is an scvi-tools
  co-author, so it is not fully independent.
- Notes: Notebook source: https://github.com/scverse/scvi-tutorials/blob/main/scrna/linear_decoder.ipynb. The
  registry's settings (n_latent=30, n_layers=2) were not found in the benchmark abstract and are not repeated;
  only the Crossref abstract of the benchmark was read. GPU recommended for training; runs on CPU more slowly.
  Example parsed with Python but not run (version_tested empty). scvi-tools asks users to cite the library paper
  as well, doi:10.1038/s41587-021-01206-w (opened).

## How to run

`example.py` in this folder: `seurat_v3` variable genes on the counts layer, `LinearSCVI.setup_anndata(adata,
layer="counts")`, training, the latent representation and `get_loadings()`. Seed: `scvi.settings.seed = 42`.
Parsed with Python and linted (0 hard, 0 warnings) but not run. A GPU is recommended for training; it also runs
on CPU, more slowly. No model download.

Code source: https://docs.scvi-tools.org/en/stable/tutorials/notebooks/scrna/linear_decoder.html, retrieved
2026-12-02. Upstream licence: BSD-3-Clause (scvi-tools LICENSE). Design records a reason for every setting (D9).

## How to cite

Svensson V, Gayoso A, Yosef N, et al. Bioinformatics 2020;36(11):3418-3421. doi:10.1093/bioinformatics/btaa169
