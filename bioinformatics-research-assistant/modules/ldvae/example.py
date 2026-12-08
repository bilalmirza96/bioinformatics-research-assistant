# BRA module (own; code from https://docs.scvi-tools.org/en/stable/tutorials/notebooks/scrna/linear_decoder.html)
#
# LDVAE (linearly decoded VAE, scvi.model.LinearSCVI): a latent space whose factors have gene loadings.
#
# Source URL:       https://docs.scvi-tools.org/en/stable/tutorials/notebooks/scrna/linear_decoder.html
#                   ("Linearly decoded VAE"; notebook source
#                   https://github.com/scverse/scvi-tutorials/blob/main/scrna/linear_decoder.ipynb)
# Retrieved:        2026-12-02
# Upstream licence: BSD-3-Clause (scvi-tools LICENSE). Short documented usage only.
# Paper DOI:        10.1093/bioinformatics/btaa169 (Svensson, Gayoso, Yosef & Pachter, Bioinformatics 2020)
#
# Only calls to the published package; no new algorithm.
# Adapted from the tutorial:
#   - scvi.settings.seed = 42 (the tutorial sets 0);
#   - the input is your own QC-filtered AnnData with raw counts in adata.X (the tutorial downloads a 10k PBMC set);
#   - the tutorial's normalize_total / log1p / adata.raw lines are left out: they only fill adata.raw for plots,
#     and neither the seurat_v3 gene selection nor the model reads them (both read layer "counts");
#   - the convergence plot, the scatter plots, and the UMAP and Leiden cells are left out; the latent space and the
#     loadings are saved instead.
#
# Author decisions: the model takes RAW counts, passed as layer="counts" (BRA lint S8). QC and doublet removal
# run before this script. A GPU is recommended for training; it also runs on CPU, more slowly.

import scanpy as sc
import scvi

scvi.settings.seed = 42

adata = sc.read_h5ad("path/to/qc_filtered_raw_counts.h5ad")  # raw counts in adata.X, QC already done
adata.layers["counts"] = adata.X.copy()  # preserve counts

sc.pp.highly_variable_genes(adata, flavor="seurat_v3", layer="counts", n_top_genes=1000, subset=True)

# ---- Create and fit the LDVAE model (tutorial: 10 latent dimensions) -----------------------------------------
# For several batches pass batch_key="<batch column>" to setup_anndata. Settings need a written reason (BRA D9).
scvi.model.LinearSCVI.setup_anndata(adata, layer="counts")
model = scvi.model.LinearSCVI(adata, n_latent=10)
model.train(max_epochs=250, plan_kwargs={"lr": 5e-3}, check_val_every_n_epoch=10)

# Inspect convergence before using the result (tutorial: "Inspecting the convergence").
train_elbo = model.history["elbo_train"][1:]
test_elbo = model.history["elbo_validation"]

# ---- Latent dimensions for cells -----------------------------------------------------------------------------
Z_hat = model.get_latent_representation()
for i, z in enumerate(Z_hat.T):
    adata.obs[f"Z_{i}"] = z
adata.obsm["X_scVI"] = Z_hat

# ---- Gene loadings: how each latent dimension links to genes -------------------------------------------------
# Unlike PCA, the latent variables are not ordered: Z_0 does not necessarily explain more variance than Z_1.
loadings = model.get_loadings()
loadings.to_csv("ldvae_loadings.csv")
for clmn_ in loadings:
    loading_ = loadings[clmn_].sort_values()
    print(clmn_, "negative:", list(loading_.head(5).index), "positive:", list(loading_.tail(5).index))

adata.write_h5ad("ldvae_latent.h5ad")
