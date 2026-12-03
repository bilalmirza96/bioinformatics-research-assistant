# BRA module (own; code from https://github.com/vandijklab/cell2sentence)
#
# Cell2Sentence (C2S / C2S-Scale): cell sentences and cell embeddings, scored against an HVG+PCA baseline.
#
# Source URL:       https://github.com/vandijklab/cell2sentence  (tutorials/c2s_tutorial_0_data_preparation.ipynb,
#                   section "Normalization"; tutorials/c2s_tutorial_2_cell_embedding.ipynb; README "Model Zoo")
# Retrieved:        2026-12-02
# Upstream licence: Apache-2.0 (repository LICENSE; setup.cfg says 'BY-NC-ND', see module.json). Weights: CC-BY-4.0
#                   (Hugging Face model cards). Short documented usage only.
# Paper DOI:        10.1101/2025.04.14.648850 (Rizvi et al., bioRxiv 2025; preprint)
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
# Adapted from the sources: paths and column names are placeholders; the tutorials' seed 1234 is 42
# here; the tutorial's model path is a local folder, here a placeholder for the C2S-Pythia-410M cell type
# prediction model of the README model zoo; plots are left out.
#
# Input: one .h5ad AFTER QC and doublet removal, raw counts in .X, with obs columns for the reference label, the
# donor and the sample (names below).
# var_names must be gene names (they make up the cell sentences).
# bra-lint: allow S2 QC filtering and doublet calls ran in the project's QC script; this file starts from its output
# Needs: pip install cell2sentence; the model vandijklab/C2S-Pythia-410m-cell-type-prediction from Hugging Face;
# a GPU. The C2S-Scale Gemma-2 2B and 27B checkpoints are loaded as their model cards show and need far more memory.

import random

import numpy as np

import cell2sentence as cs
from cell2sentence.tasks import embed_cells
import scanpy as sc
from sklearn.model_selection import StratifiedGroupKFold, cross_val_score
from sklearn.neighbors import KNeighborsClassifier

H5AD = "path/to/qc_filtered_raw_counts.h5ad"
LABEL_KEY = "cell_type"      # reference labels used only to score the embeddings
DONOR_KEY = "donor_id"       # folds are split by donor so one donor is never in train and test
SAMPLE_KEY = "sample"        # batch key for highly variable genes
SEED = 42
random.seed(SEED)
np.random.seed(SEED)
C2S_MODEL = "path/to/C2S-Pythia-410m-cell-type-prediction"   # model_name_or_path of cs.CSModel
C2S_DIR = "path/to/c2s_work"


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

# ---- C2S normalization (tutorial 0): base-10 log1p is what C2S expects ----------------------------------------
adata = sc.read_h5ad(H5AD)
# Count normalization
sc.pp.normalize_total(adata)
# Lop1p transformation with base 10 - base 10 is important for C2S transformation!
sc.pp.log1p(adata, base=10)

# ---- Cell sentences and CSData (tutorial 2) -------------------------------------------------------------------
adata_obs_cols_to_keep = [LABEL_KEY, DONOR_KEY, SAMPLE_KEY]
# Create CSData object
arrow_ds, vocabulary = cs.CSData.adata_to_arrow(
    adata=adata,
    random_state=42,
    sentence_delimiter=" ",
    label_col_names=adata_obs_cols_to_keep,
)
csdata = cs.CSData.csdata_from_arrow(
    arrow_dataset=arrow_ds,
    vocabulary=vocabulary,
    save_dir=C2S_DIR,
    save_name="bra_c2s_dataset",
    dataset_backend="arrow",
)

# ---- Cell embedding (tutorial 2) ------------------------------------------------------------------------------
# Define CSModel object
csmodel = cs.CSModel(
    model_name_or_path=C2S_MODEL,
    save_dir=C2S_DIR,
    save_name="bra_c2s_embedding",
)
# Embed cells
embedded_cells = embed_cells(
    csdata=csdata,
    csmodel=csmodel,
    n_genes=200,
)
adata.obsm["c2s_cell_embeddings"] = embedded_cells
f1_model = knn_macro_f1(
    adata.obsm["c2s_cell_embeddings"], adata.obs[LABEL_KEY].to_numpy(), adata.obs[DONOR_KEY].to_numpy()
)

# ---- Report both, side by side --------------------------------------------------------------------------------
print("macro-F1, 5 folds by donor (mean, sd)")
print("  HVG+PCA baseline: %0.3f (%0.3f)" % (f1_baseline.mean(), f1_baseline.std()))
print("  C2S embedding: %0.3f (%0.3f)" % (f1_model.mean(), f1_model.std()))
