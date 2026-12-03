# BRA module (own; code from https://scanpy.readthedocs.io/en/stable/tutorials/experimental/pearson_residuals.html)
#
# Analytic Pearson residuals with scanpy: variable-gene selection, normalization, then PCA and clustering.
#
# Source URL:       https://scanpy.readthedocs.io/en/stable/tutorials/experimental/pearson_residuals.html
#                   ("How to preprocess UMI count data with analytic Pearson residuals"; notebook source
#                   https://github.com/scverse/scanpy/blob/main/docs/tutorials/experimental/pearson_residuals.ipynb)
# Retrieved:        2026-12-02
# Upstream licence: BSD-3-Clause (scanpy LICENSE). Short documented usage only.
# Paper DOI:        10.1186/s13059-021-02451-7 (Lause, Berens & Kobak, Genome Biology 2021)
#
# Only calls to the published package; no new algorithm.
# Adapted from the tutorial:
#   - one dataset instead of the tutorial's two PBMC datasets processed in a loop; the download cell is left out;
#   - the QC thresholds are placeholders to be set from the QC plots of your own data (the tutorial's values for
#     PBMC 3k are 5 % mitochondrial counts, 5000 total counts and 2500 genes);
#   - the raw counts are kept in layers["counts"] (the tutorial names the layer "raw"); the tutorial's extra
#     "sqrt_norm" plotting layer, t-SNE and the plots are left out;
#   - random_state=42 is written on every stochastic call (BRA lint S1); the tutorial uses the defaults.
# SCTransform v2 (R, doi:10.1186/s13059-021-02584-9) is the second tool of this module id; no code for it here.
#
# Order (author decision, BRA lint S2): QC filtering first, then normalization.

import scanpy as sc

adata = sc.read_10x_mtx("path/to/filtered_feature_bc_matrix", cache=True)  # raw UMI counts
adata.var_names_make_unique()

# ---- Step 1: quality control (tutorial sections "Basic filtering" to "Plot quality control metrics") ---------
sc.pp.filter_cells(adata, min_genes=200)
sc.pp.filter_genes(adata, min_cells=3)
adata.var["mt"] = adata.var_names.str.startswith("MT-")
sc.pp.calculate_qc_metrics(adata, qc_vars=["mt"], percent_top=None, log1p=False, inplace=True)

MAX_PCT_MT = 5  # placeholder: set from your data and record the reason (BRA D9)
MAX_TOTAL_COUNTS = 5000  # placeholder
MAX_N_GENES = 2500  # placeholder
adata.obs["outlier_mt"] = adata.obs.pct_counts_mt > MAX_PCT_MT
adata.obs["outlier_total"] = adata.obs.total_counts > MAX_TOTAL_COUNTS
adata.obs["outlier_ngenes"] = adata.obs.n_genes_by_counts > MAX_N_GENES
adata = adata[~adata.obs["outlier_mt"], :]
adata = adata[~adata.obs["outlier_total"], :]
adata = adata[~adata.obs["outlier_ngenes"], :]
sc.pp.filter_genes(adata, min_cells=1)

# ---- Step 2: variable genes by Pearson residual variance (on raw counts) -------------------------------------
sc.experimental.pp.highly_variable_genes(adata, flavor="pearson_residuals", n_top_genes=2000)
adata = adata[:, adata.var["highly_variable"]]

# ---- Step 3: raw counts to Pearson residuals -----------------------------------------------------------------
# The next call turns the sparse raw counts in adata.X into a dense matrix of residuals, so keep the counts.
adata.layers["counts"] = adata.X.copy()
sc.experimental.pp.normalize_pearson_residuals(adata)

# ---- Step 4: PCA, neighbourhood graph and Leiden clustering on the residuals ---------------------------------
sc.pp.pca(adata, n_comps=50, random_state=42)
sc.pp.neighbors(adata, n_neighbors=10, n_pcs=50, random_state=42)
sc.tl.leiden(adata, flavor="igraph", n_iterations=2, directed=False, random_state=42)

# Count models (scVI family, DESeq2, edgeR) take adata.layers["counts"], never the residuals in adata.X.
adata.write_h5ad("pearson_residuals.h5ad")
