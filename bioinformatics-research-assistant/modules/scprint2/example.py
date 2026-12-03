# BRA module (own; code from https://github.com/cantinilab/scPRINT-2)
#
# scPRINT-2: zero-shot cell embeddings from the documented command line, scored against an HVG+PCA baseline.
#
# Source URL:       https://github.com/cantinilab/scPRINT-2  (README "install", "scPRINT-2's basic command line" and FAQ
#                   "What does my anndata need to contain"; output name in scprint2/cli.py; obsm key in
#                   scprint2/tasks/cell_emb.py)
# Retrieved:        2026-12-02
# Upstream licence: GPL-3.0-or-later (repository LICENSE and pyproject.toml; PyPI says MIT, see module.json).
#                   The command is called; no scPRINT-2 code is copied.
# Paper DOI:        10.64898/2025.12.11.693702 (Kalfon et al., bioRxiv 2025; preprint)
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
# Adapted from the sources: the documented shell command is run with subprocess; file names are
# placeholders. cli.py appends "_embedded.h5ad" to --output_filename, so a prefix is passed.
#
# Input: one .h5ad AFTER QC and doublet removal, raw counts in .X, with obs columns for the reference label, the
# donor and the sample (names below).
# var_names must be Ensembl IDs or HUGO symbols; the species is passed with --species (README FAQ).
# bra-lint: allow S2 QC filtering and doublet calls ran in the project's QC script; this file starts from its output
# Needs (README "install"): uv pip install scprint2; lamin init --storage ./testdb --name testdb --modules bionty;
# scprint2 easy_setup; hf download jkobject/scPRINT small-v2.ckpt --local-dir . ; a GPU is highly recommended.

import subprocess

import scanpy as sc
from sklearn.model_selection import StratifiedGroupKFold, cross_val_score
from sklearn.neighbors import KNeighborsClassifier

H5AD = "path/to/qc_filtered_raw_counts.h5ad"
LABEL_KEY = "cell_type"      # reference labels used only to score the embeddings
DONOR_KEY = "donor_id"       # folds are split by donor so one donor is never in train and test
SAMPLE_KEY = "sample"        # batch key for highly variable genes
CKPT = "small-v2.ckpt"       # checkpoint named in the README
OUT_PREFIX = "bra_scprint2"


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

# ---- scPRINT-2 embedding and label prediction (README, "basic command line") ----------------------------------
subprocess.run(
    [
        "scprint2", "embed",
        "--adata", H5AD,
        "--ckpt_path", CKPT,
        "--species", "NCBITaxon:9606",
        "--output_filename", OUT_PREFIX,
    ],
    check=True,
)
emb = sc.read_h5ad(OUT_PREFIX + "_embedded.h5ad")
f1_model = knn_macro_f1(emb.obsm["scprint_emb"], emb.obs[LABEL_KEY].to_numpy(), emb.obs[DONOR_KEY].to_numpy())

# ---- Report both, side by side --------------------------------------------------------------------------------
print("macro-F1, 5 folds by donor (mean, sd)")
print("  HVG+PCA baseline: %0.3f (%0.3f)" % (f1_baseline.mean(), f1_baseline.std()))
print("  scPRINT-2 zero-shot: %0.3f (%0.3f)" % (f1_model.mean(), f1_model.std()))
