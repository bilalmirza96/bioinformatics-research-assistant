# BRA module (own; code from https://github.com/czi-ai/transcriptformer)
#
# TranscriptFormer: cell embeddings from the documented command line, scored against an HVG+PCA baseline.
#
# Source URL:       https://github.com/czi-ai/transcriptformer  (README "Downloading Model Weights", "Running Inference",
#                   "Input Data Format and Preprocessing", "Output Format")
# Retrieved:        2026-12-02
# Upstream licence: MIT (repository LICENSE.md). Short documented usage only.
# Paper DOI:        10.1126/science.aec8514 (Pearce et al., Science 2026); preprint 10.1101/2025.04.25.650731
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
# Adapted from the sources: the documented shell commands are run with subprocess; file names are
# placeholders; --use-raw False makes the model read the raw counts in .X.
#
# Input: one .h5ad AFTER QC and doublet removal, raw counts in .X, with obs columns for the reference label, the
# donor and the sample (names below).
# var must hold Ensembl IDs in 'ensembl_id'. The model wants unnormalized counts (README).
# bra-lint: allow S2 QC filtering and doublet calls ran in the project's QC script; this file starts from its output
# Needs: Python 3.11 or later; uv pip install transcriptformer; PyTorch 2.5.1 or earlier; a GPU (A100 40 GB
# recommended, 16 GB with batch size 1 to 4). Weights are downloaded from AWS S3 by the first command.

import subprocess

import scanpy as sc
from sklearn.model_selection import StratifiedGroupKFold, cross_val_score
from sklearn.neighbors import KNeighborsClassifier

H5AD = "path/to/qc_filtered_raw_counts.h5ad"
LABEL_KEY = "cell_type"      # reference labels used only to score the embeddings
DONOR_KEY = "donor_id"       # folds are split by donor so one donor is never in train and test
SAMPLE_KEY = "sample"        # batch key for highly variable genes
CKPT_DIR = "./checkpoints/tf_sapiens"
OUT_DIR = "./inference_results"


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

# ---- TranscriptFormer: download weights, then inference (README) ----------------------------------------------
subprocess.run(["transcriptformer", "download", "tf-sapiens"], check=True)
subprocess.run(
    [
        "transcriptformer", "inference",
        "--checkpoint-path", CKPT_DIR,
        "--data-file", H5AD,
        "--output-path", OUT_DIR,
        "--batch-size", "8",
        "--use-raw", "False",
    ],
    check=True,
)
# Cell embeddings are stored in obsm['embeddings']; the original cell metadata is preserved in obs (README)
emb = sc.read_h5ad(OUT_DIR + "/embeddings.h5ad")
f1_model = knn_macro_f1(emb.obsm["embeddings"], emb.obs[LABEL_KEY].to_numpy(), emb.obs[DONOR_KEY].to_numpy())

# ---- Report both, side by side --------------------------------------------------------------------------------
print("macro-F1, 5 folds by donor (mean, sd)")
print("  HVG+PCA baseline: %0.3f (%0.3f)" % (f1_baseline.mean(), f1_baseline.std()))
print("  TranscriptFormer (TF-Sapiens): %0.3f (%0.3f)" % (f1_model.mean(), f1_model.std()))
