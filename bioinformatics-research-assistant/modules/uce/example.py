# BRA module (own; code from https://github.com/snap-stanford/UCE)
#
# UCE (Universal Cell Embeddings): zero-shot embeddings from the official script, scored against HVG+PCA.
#
# Source URL:       https://github.com/snap-stanford/UCE  (README "Embedding a new dataset" and "Output"; output file name
#                   in evaluate.py)
# Retrieved:        2026-12-02
# Upstream licence: MIT (repository LICENSE). The script is called, not copied.
# Paper DOI:        10.1038/s41586-026-10689-z (Rosen et al., Nature 2026)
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
# Adapted from the sources: the documented command is run with subprocess from the cloned repository;
# paths are placeholders; model arguments are left at the script defaults (4-layer model, downloaded automatically).
# The README names the output dir/{dataset_name}.h5ad; evaluate.py writes {dir}{name}_uce_adata.h5ad, read here.
#
# Input: one .h5ad AFTER QC and doublet removal, raw counts in .X, with obs columns for the reference label, the
# donor and the sample (names below).
# var_names must be gene names, not Ensembl IDs, and .X must be counts (README).
# bra-lint: allow S2 QC filtering and doublet calls ran in the project's QC script; this file starts from its output
# Needs: git clone https://github.com/snap-stanford/UCE; pip install -r requirements.txt; a GPU. Model files are
# downloaded automatically for the 4-layer model; the 33-layer model of the paper is a Figshare download.

import subprocess

import scanpy as sc
from sklearn.model_selection import StratifiedGroupKFold, cross_val_score
from sklearn.neighbors import KNeighborsClassifier

H5AD = "path/to/qc_filtered_raw_counts.h5ad"
LABEL_KEY = "cell_type"      # reference labels used only to score the embeddings
DONOR_KEY = "donor_id"       # folds are split by donor so one donor is never in train and test
SAMPLE_KEY = "sample"        # batch key for highly variable genes
UCE_REPO = "path/to/UCE"                 # cloned repository; holds eval_single_anndata.py
OUT_DIR = "path/to/uce_out/"             # keep the trailing slash: the script joins names by string
NAME = "qc_filtered_raw_counts"          # file name of H5AD without .h5ad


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

# ---- UCE embedding (README, "Embedding a new dataset") --------------------------------------------------------
subprocess.run(
    [
        "python", "eval_single_anndata.py",
        "--adata_path", H5AD,
        "--dir", OUT_DIR,
        "--species", "human",
    ],
    cwd=UCE_REPO,
    check=True,
)
# The output AnnData has the UCE embeddings in .obsm["X_uce"]. The script filters genes and cells again, so the
# labels are read from the output object, not from the input.
emb = sc.read_h5ad(OUT_DIR + NAME + "_uce_adata.h5ad")
f1_model = knn_macro_f1(emb.obsm["X_uce"], emb.obs[LABEL_KEY].to_numpy(), emb.obs[DONOR_KEY].to_numpy())

# ---- Report both, side by side --------------------------------------------------------------------------------
print("macro-F1, 5 folds by donor (mean, sd)")
print("  HVG+PCA baseline: %0.3f (%0.3f)" % (f1_baseline.mean(), f1_baseline.std()))
print("  UCE zero-shot: %0.3f (%0.3f)" % (f1_model.mean(), f1_model.std()))
