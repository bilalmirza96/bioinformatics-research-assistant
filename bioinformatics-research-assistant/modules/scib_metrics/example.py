# BRA module (own; code from https://scib-metrics.readthedocs.io/en/stable/notebooks/lung_example.html)
#
# scib-metrics: score integration embeddings for batch removal and biological conservation.
#
# Source URL:       https://scib-metrics.readthedocs.io/en/stable/notebooks/lung_example.html
#                   ("Benchmarking lung integration"; notebook source
#                   https://github.com/YosefLab/scib-metrics/blob/main/docs/notebooks/lung_example.ipynb)
# Retrieved:        2026-12-02
# Upstream licence: BSD-3-Clause (scib-metrics LICENSE). Short documented usage only.
# Paper DOI:        10.1038/s41592-021-01336-8 (Luecken et al., Nature Methods; the scIB benchmark whose metrics
#                   the package ports; the package README asks users to cite it and the software release)
#
# Only calls to the published packages; no new algorithm.
# Adapted from the tutorial:
#   - the input is your own QC-filtered AnnData (the tutorial downloads the scIB lung atlas): normalized
#     log expression in adata.X, raw counts in layers["counts"], obs columns "batch" and "cell_type";
#   - of the tutorial's five integration methods only scVI is run here (Scanorama, LIGER, Harmony and scANVI are
#     left out); add any other embedding to adata.obsm and list its key in embedding_obsm_keys;
#   - scvi.settings.seed = 42 and random_state=42 on the PCA call (BRA lint S1); the tutorial sets no seed;
#   - the result table is saved to CSV; the plots are left out.
#
# Author decisions: scVI takes RAW counts, passed as layer="counts" (BRA lint S8). QC and doublet removal run
# before this script. GPU is optional: the metrics use JAX, and a GPU build of JAX is installed separately.

import scanpy as sc
import scvi
from scib_metrics.benchmark import BatchCorrection, Benchmarker, BioConservation

scvi.settings.seed = 42

adata = sc.read_h5ad("path/to/qc_filtered.h5ad")  # log-normalized X, layers["counts"], obs: batch, cell_type

# ---- Same input for every method: batch-aware variable genes, then the unintegrated PCA baseline -------------
sc.pp.highly_variable_genes(adata, n_top_genes=2000, flavor="cell_ranger", batch_key="batch")
sc.tl.pca(adata, n_comps=30, use_highly_variable=True, random_state=42)
adata = adata[:, adata.var.highly_variable].copy()
adata.obsm["Unintegrated"] = adata.obsm["X_pca"]

# ---- One integration to score (tutorial section "scVI") ------------------------------------------------------
scvi.model.SCVI.setup_anndata(adata, layer="counts", batch_key="batch")
vae = scvi.model.SCVI(adata, gene_likelihood="nb", n_layers=2, n_latent=30)
vae.train()
adata.obsm["scVI"] = vae.get_latent_representation()

# ---- Perform the benchmark -----------------------------------------------------------------------------------
bm = Benchmarker(
    adata,
    batch_key="batch",
    label_key="cell_type",
    bio_conservation_metrics=BioConservation(),
    batch_correction_metrics=BatchCorrection(),
    embedding_obsm_keys=["Unintegrated", "scVI"],
    n_jobs=6,
)
bm.benchmark()

# Unscaled scores, one row per embedding. Report them next to the Unintegrated row.
df = bm.get_results(min_max_scale=False)
df.to_csv("scib_metrics_results.csv")
print(df)
