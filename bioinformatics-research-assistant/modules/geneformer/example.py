# BRA module (own; code from https://huggingface.co/ctheodoris/Geneformer)
#
# Geneformer: tokenize raw counts, extract zero-shot cell embeddings, score against an HVG+PCA baseline.
#
# Source URL:       https://huggingface.co/ctheodoris/Geneformer  (examples/tokenizing_scRNAseq_data.ipynb;
#                   examples/extract_and_plot_cell_embeddings.ipynb; EmbExtractor docstring in geneformer/emb_extractor.py)
# Retrieved:        2026-12-02
# Upstream licence: Apache-2.0 (Hugging Face model card). Short documented usage only.
# Paper DOI:        10.1038/s41586-023-06139-9 (Theodoris et al., Nature 2023)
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
# Adapted from the sources: paths and column names are placeholders; file_format is "h5ad"; the
# examples embed with a fine-tuned CellClassifier, here model_type is "Pretrained" with num_classes=0 as the
# EmbExtractor docstring describes for the pretrained model; max_ncells=None embeds all cells; the labels are
# carried through the tokenizer so no cell order is assumed (Geneformer sorts cells by length); emb_layer=-1
# (second to last layer) is the class default, the notebook uses 0.
#
# Input: one .h5ad AFTER QC and doublet removal, raw counts in .X, with obs columns for the reference label, the
# donor and the sample (names below).
# var must hold Ensembl IDs in 'ensembl_id' and obs the total counts in 'n_counts' (tokenizer notebook). Human only.
# bra-lint: allow S2 QC filtering and doublet calls ran in the project's QC script; this file starts from its output
# Needs: git lfs install; git clone https://huggingface.co/ctheodoris/Geneformer; pip install . ; a GPU (README).

from geneformer import EmbExtractor, TranscriptomeTokenizer

import scanpy as sc
from sklearn.model_selection import StratifiedGroupKFold, cross_val_score
from sklearn.neighbors import KNeighborsClassifier

H5AD = "path/to/qc_filtered_raw_counts.h5ad"
LABEL_KEY = "cell_type"      # reference labels used only to score the embeddings
DONOR_KEY = "donor_id"       # folds are split by donor so one donor is never in train and test
SAMPLE_KEY = "sample"        # batch key for highly variable genes
H5AD_DIR = "path/to/folder_with_that_h5ad"       # the tokenizer reads every .h5ad in a directory
TOKEN_DIR = "path/to/tokenized"
EMB_DIR = "path/to/embeddings"
MODEL_DIR = "path/to/Geneformer/Geneformer-V2-104M"   # a pretrained model folder of the cloned repository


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

# ---- Geneformer: tokenize (examples/tokenizing_scRNAseq_data.ipynb) -------------------------------------------
# Current defaults are for the V2 model series. For a V1 model set model_version="V1" in both calls.
tk = TranscriptomeTokenizer({LABEL_KEY: LABEL_KEY, DONOR_KEY: DONOR_KEY}, nproc=16)
tk.tokenize_data(H5AD_DIR, TOKEN_DIR, "bra_geneformer", file_format="h5ad")

# ---- Geneformer: zero-shot cell embeddings (examples/extract_and_plot_cell_embeddings.ipynb) ------------------
embex = EmbExtractor(
    model_type="Pretrained",
    num_classes=0,
    max_ncells=None,
    emb_layer=-1,
    emb_label=[LABEL_KEY, DONOR_KEY],
    forward_batch_size=200,
    nproc=16,
)
embs = embex.extract_embs(MODEL_DIR, TOKEN_DIR + "/bra_geneformer.dataset", EMB_DIR, "bra_geneformer")
# embs is a data frame: one column per embedding dimension, then the emb_label columns
f1_model = knn_macro_f1(
    embs.drop(columns=[LABEL_KEY, DONOR_KEY]).to_numpy(), embs[LABEL_KEY].to_numpy(), embs[DONOR_KEY].to_numpy()
)

# ---- Report both, side by side --------------------------------------------------------------------------------
print("macro-F1, 5 folds by donor (mean, sd)")
print("  HVG+PCA baseline: %0.3f (%0.3f)" % (f1_baseline.mean(), f1_baseline.std()))
print("  Geneformer zero-shot: %0.3f (%0.3f)" % (f1_model.mean(), f1_model.std()))
