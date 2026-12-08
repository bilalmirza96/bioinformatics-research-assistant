# BRA module (own; code from https://docs.scvi-tools.org/en/stable/tutorials/notebooks/scrna/MrVI_tutorial.html)
#
# MrVI (multi-resolution variational inference, scvi.external.MRVI): sample-level heterogeneity in a cohort.
#
# Source URL:       https://docs.scvi-tools.org/en/stable/tutorials/notebooks/scrna/MrVI_tutorial.html
#                   ("MrVI Quick Start Tutorial"; notebook source
#                   https://github.com/scverse/scvi-tutorials/blob/main/scrna/MrVI_tutorial.ipynb)
# Retrieved:        2026-12-02
# Upstream licence: BSD-3-Clause (scvi-tools LICENSE). Short documented usage only.
# Paper DOI:        10.1038/s41592-025-02808-x (Boyeau et al., Nature Methods 2025)
#
# Only calls to the published package; no new algorithm.
# Adapted from the tutorial:
#   - scvi.settings.seed = 42 (the tutorial sets 0);
#   - the input is your own QC-filtered AnnData with raw counts in adata.X (the tutorial downloads a 30,000-cell
#     subset of a COVID-19 PBMC dataset with sample column "patient_id");
#   - the raw counts are copied to layers["counts"] and passed as layer="counts" (the tutorial leaves the layer
#     unset, which reads adata.X; MRVI.setup_anndata has a layer argument);
#   - random_state=42 on the neighbours and UMAP calls (BRA lint S1); the plots are left out;
#   - the tutorial's differential expression and differential abundance calls are shown as comments only (see the
#     note at the end).
#
# Author decisions: the model takes RAW counts, passed as layer="counts" (BRA lint S8). QC and doublet removal
# run before this script. MrVI suits data with comparable cells across many samples (same tissue or cell line).
# A GPU is strongly recommended: the tutorial trains 400 epochs.

import scanpy as sc
import scvi
from scvi.external import MRVI

scvi.settings.seed = 42

adata = sc.read_h5ad("path/to/qc_filtered_raw_counts.h5ad")  # raw counts in adata.X, QC already done
adata.layers["counts"] = adata.X.copy()
sc.pp.highly_variable_genes(adata, n_top_genes=10000, inplace=True, subset=True, flavor="seurat_v3")

# ---- Set up and train ----------------------------------------------------------------------------------------
sample_key = "patient_id"  # target covariate: the sample (donor) column of your data
# batch_key = "Site"       # nuisance variable; add batch_key=batch_key below when the data has one
MRVI.setup_anndata(adata, layer="counts", sample_key=sample_key)

model = MRVI(adata)
model.train(max_epochs=400)

# Check convergence before using the result (tutorial: plot the validation and training ELBO).
elbo_validation = model.history["elbo_validation"].iloc[5:]
elbo_train = model.history["elbo_train"]

# ---- Cell embedding u: cell states, invariant to sample and nuisance covariates ------------------------------
# MrVI learns two latent spaces. u holds broad cell states; z adds the sample-specific effects to u.
u = model.get_latent_representation()
adata.obsm["u"] = u
sc.pp.neighbors(adata, use_rep="u", random_state=42)
sc.tl.umap(adata, min_dist=0.3, random_state=42)  # display only (BRA lint S12)

# ---- Sample-to-sample distances, averaged within groups of cells ---------------------------------------------
# groupby is a column of adata.obs, for example a coarse cell-type annotation ("initial_clustering" in the tutorial).
dists = model.get_local_sample_distances(groupby="initial_clustering")
# One distance matrix per group, as in the tutorial:
#   d1 = dists.loc[{"initial_clustering_name": "CD16"}].initial_clustering

adata.write_h5ad("mrvi_latent.h5ad")

# ---- Not run here: covariate-linked DE and DA (tutorial section "Differential expression and differential
# abundance analysis") -------------------------------------------------------------------------------------------
#   sample_cov_keys = ["Status"]  # a sample-level covariate
#   de_res = model.differential_expression(sample_cov_keys=sample_cov_keys, store_lfc=True, use_vmap=False)
#   da_res = model.differential_abundance(sample_cov_keys=sample_cov_keys)
# Author decision (L029): a between-condition DE claim in BRA rests on pseudobulk or a donor-level mixed model.
# Treat MrVI effect sizes as exploratory and confirm them with a pseudobulk module before reporting.
