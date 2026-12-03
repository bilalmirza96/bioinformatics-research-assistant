# BRA module (own; code from https://github.com/bowang-lab/scGPT)
#
# scGPT: zero-shot cell embeddings (embed_data), scored against an HVG+PCA baseline.
#
# Source URL:       https://github.com/bowang-lab/scGPT  (tutorials/zero-shot/Tutorial_ZeroShot_Integration.ipynb,
#                   sections "Prepare the datasets" and "Generate the cell embeddings"; README "Pretrained scGPT Model Zoo")
# Retrieved:        2026-12-02
# Upstream licence: MIT (scGPT LICENSE). Short documented usage only.
# Paper DOI:        10.1038/s41592-024-02201-0 (Cui et al., Nat Methods 2024)
# Baseline source:  scanpy tutorial "Preprocessing and clustering"
#                   (https://scanpy.readthedocs.io/en/stable/tutorials/basics/clustering.html; BSD-3-Clause):
#                   normalize_total, log1p, highly_variable_genes, pca.
#                   Classifier: scikit-learn user guide "Cross-validation" and the API pages of
#                   KNeighborsClassifier and StratifiedGroupKFold (https://scikit-learn.org/stable/; BSD-3-Clause).
#
# BRA lint S13: a foundation-model embedding is never reported alone. This file scores the model embedding and an
# HVG+PCA baseline on the SAME cells with the SAME classifier (k-nearest neighbours, folds split by donor).
# Report both numbers. If the model does not beat the baseline, say so and use the baseline.
#
# Only calls to the published packages; no new algorithm.
# Adapted from the sources: file paths and column names are placeholders; the tutorial's scib
# integration metrics are replaced by the BRA classifier comparison; the baseline uses the scanpy tutorial's
# normalization before PCA (the scGPT tutorial runs PCA on the HVG counts); random_state=42 added.
#
# Input: one .h5ad AFTER QC and doublet removal, raw counts in .X, with obs columns for the reference label, the
# donor and the sample (names below).
# var must hold gene symbols in GENE_COL.
# bra-lint: allow S2 QC filtering and doublet calls ran in the project's QC script; this file starts from its output
# Needs: pip install scgpt; the scGPT_human checkpoint folder from the README model zoo; a GPU is advised.

from pathlib import Path

import scgpt as scg
import scanpy as sc
from sklearn.model_selection import StratifiedGroupKFold, cross_val_score
from sklearn.neighbors import KNeighborsClassifier

H5AD = "path/to/qc_filtered_raw_counts.h5ad"
LABEL_KEY = "cell_type"      # reference labels used only to score the embeddings
DONOR_KEY = "donor_id"       # folds are split by donor so one donor is never in train and test
SAMPLE_KEY = "sample"        # batch key for highly variable genes
GENE_COL = "gene_name"       # var column with gene symbols (tutorial: gene_col)
MODEL_DIR = Path("path/to/save/scGPT_human")   # checkpoint folder from the README model zoo
N_HVG = 3000                 # tutorial value


def knn_macro_f1(X, labels, donors):
    """Same classifier for every embedding: 5-fold k-nearest neighbours, folds grouped by donor."""
    cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    return cross_val_score(KNeighborsClassifier(), X, labels, groups=donors, cv=cv, scoring="f1_macro")


# ---- Baseline: HVG + PCA (scanpy tutorial "Preprocessing and clustering") ------------------------------------
base = sc.read_h5ad(H5AD)
# Saving count data
base.layers["counts"] = base.X.copy()
# Normalizing to median total counts
sc.pp.normalize_total(base)
# Logarithmize the data
sc.pp.log1p(base)
sc.pp.highly_variable_genes(base, n_top_genes=2000, batch_key=SAMPLE_KEY)
sc.tl.pca(base, random_state=42)
f1_baseline = knn_macro_f1(base.obsm["X_pca"], base.obs[LABEL_KEY].to_numpy(), base.obs[DONOR_KEY].to_numpy())

# ---- scGPT zero-shot embedding (Tutorial_ZeroShot_Integration) ------------------------------------------------
adata = sc.read_h5ad(H5AD)
# highly variable genes
sc.pp.highly_variable_genes(adata, n_top_genes=N_HVG, flavor="seurat_v3")
adata = adata[:, adata.var["highly_variable"]]
embed_adata = scg.tasks.embed_data(
    adata,
    MODEL_DIR,
    gene_col=GENE_COL,
    batch_size=64,
)
# the extracted embedding is stored in the X_scGPT field of obsm
f1_model = knn_macro_f1(
    embed_adata.obsm["X_scGPT"], embed_adata.obs[LABEL_KEY].to_numpy(), embed_adata.obs[DONOR_KEY].to_numpy()
)

# ---- Report both, side by side --------------------------------------------------------------------------------
print("macro-F1, 5 folds by donor (mean, sd)")
print("  HVG+PCA baseline: %0.3f (%0.3f)" % (f1_baseline.mean(), f1_baseline.std()))
print("  scGPT zero-shot: %0.3f (%0.3f)" % (f1_model.mean(), f1_model.std()))
