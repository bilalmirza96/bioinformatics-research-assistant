# BRA module (own; code from https://github.com/biomap-research/scFoundation)
#
# scFoundation: cell embeddings from the official get_embedding.py script, scored against an HVG+PCA baseline.
#
# Source URL:       https://github.com/biomap-research/scFoundation  (model/README.md "Inference"; model/demo.sh;
#                   argument list and output file name in model/get_embedding.py)
# Retrieved:        2026-12-02
# Upstream licence: Apache-2.0 for the code (repository LICENSE); model weights under a separate Model License
#                   (README). The script is called, not copied.
# Paper DOI:        10.1038/s41592-024-02305-7 (Hao et al., Nat Methods 2024)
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
# Adapted from the sources: the documented command is run with subprocess from the repository's model
# folder; input is the project's .h5ad (the script reads .h5ad, .csv, .npy or .npz); --tgthighres t4, --version ce
# and --pre_normalized F are the script defaults for single-cell raw counts; the output name is the one
# get_embedding.py builds. The script sets its own seeds (0) internally.
#
# Input: one .h5ad AFTER QC and doublet removal, raw counts in .X, with obs columns for the reference label, the
# donor and the sample (names below).
# var_names (or var['gene_name']) must be human gene symbols; the script aligns them to its 19,264-gene list.
# bra-lint: allow S2 QC filtering and doublet calls ran in the project's QC script; this file starts from its output
# Needs: git clone https://github.com/biomap-research/scFoundation; the weights from the link in model/README.md
# placed in model/models/; the packages listed in model/README.md; a GPU is strongly advised.

import os
import subprocess

import numpy as np
import scanpy as sc
from sklearn.model_selection import StratifiedGroupKFold, cross_val_score
from sklearn.neighbors import KNeighborsClassifier

H5AD = "path/to/qc_filtered_raw_counts.h5ad"
LABEL_KEY = "cell_type"      # reference labels used only to score the embeddings
DONOR_KEY = "donor_id"       # folds are split by donor so one donor is never in train and test
SAMPLE_KEY = "sample"        # batch key for highly variable genes
SCF_MODEL_DIR = "path/to/scFoundation/model"    # folder that holds get_embedding.py
OUT_DIR = "path/to/scfoundation_out"
TASK = "bra_scfoundation"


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

# ---- scFoundation cell embedding (model/README.md, "Inference") -----------------------------------------------
subprocess.run(
    [
        "python", "get_embedding.py",
        "--task_name", TASK,
        "--input_type", "singlecell",
        "--output_type", "cell",
        "--pool_type", "all",
        "--tgthighres", "t4",
        "--data_path", H5AD,
        "--save_path", OUT_DIR,
        "--pre_normalized", "F",
        "--version", "ce",
    ],
    cwd=SCF_MODEL_DIR,
    check=True,
)
# get_embedding.py saves <task_name>_<ckpt_name>_<input_type>_<output_type>_embedding_<tgthighres>_resolution.npy,
# one row per cell in the order of the input file (default ckpt_name is 01B-resolution)
X_model = np.load(os.path.join(OUT_DIR, TASK + "_01B-resolution_singlecell_cell_embedding_t4_resolution.npy"))
adata = sc.read_h5ad(H5AD)
assert X_model.shape[0] == adata.n_obs
f1_model = knn_macro_f1(X_model, adata.obs[LABEL_KEY].to_numpy(), adata.obs[DONOR_KEY].to_numpy())

# ---- Report both, side by side --------------------------------------------------------------------------------
print("macro-F1, 5 folds by donor (mean, sd)")
print("  HVG+PCA baseline: %0.3f (%0.3f)" % (f1_baseline.mean(), f1_baseline.std()))
print("  scFoundation embedding: %0.3f (%0.3f)" % (f1_model.mean(), f1_model.std()))
