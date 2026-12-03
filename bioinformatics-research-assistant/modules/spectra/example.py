# BRA module (own; code from https://github.com/dpeerlab/spectra)
#
# Spectra: factor analysis that starts from known gene sets, per cell type and global, and adapts them to the data.
#
# Source URL:       https://github.com/dpeerlab/spectra  (README.md, section "Quickstart"; "Advanced" for the model
#                   parameters and "Estimating the number of factors")
# Retrieved:        2026-12-02
# Upstream licence: MIT (LICENSE.md in the repository). Short documented usage only.
# Paper DOI:        10.1038/s41587-023-01940-3 (Kunes et al., Nature Biotechnology 2023)
#
# Input (README): an AnnData with log-transformed, library-size normalized data in .X, a cell type column in .obs,
# and a gene set dictionary that maps "global" and every cell type to named gene sets (Cytopus builds one).
# Author decision (BRA lint S2): QC filtering runs before normalization. Both are done before this script; the
# README example loads data that are already processed.
# The README says the example needs 12 GB of memory or more.
#
# Only calls to the published package; no new algorithm.
# Adapted from the README:
#   1. Seed 42 (BRA rule): torch.manual_seed(42) and np.random.seed(42) added. est_spectra has no seed argument in
#      the README, so check that repeated runs agree before reporting a program.
#   2. The outputs are read back as the README shows and the cell scores are saved.

import numpy as np
import torch

import Spectra

torch.manual_seed(42)
np.random.seed(42)

annotations = Spectra.default_gene_sets.load()
adata = Spectra.sample_data.load()

# run the model with default values
model = Spectra.est_spectra(
    adata=adata,
    gene_set_dictionary=annotations,
    use_highly_variable=True,
    cell_type_key="cell_type_annotations",
    use_weights=True,
    lam=0.1,  # varies depending on data and gene sets, try between 0.5 and 0.001
    delta=0.001,
    kappa=None,
    rho=0.001,
    use_cell_types=True,
    n_top_vals=50,
    label_factors=True,
    overlap_threshold=0.2,
    clean_gs=True,
    min_gs_num=3,
    num_epochs=10000,
)

factors = adata.uns["SPECTRA_factors"]  # factors x genes matrix: how important each gene is to each factor
markers = adata.uns["SPECTRA_markers"]  # factors x n_top_vals list of top markers per factor
cell_scores = adata.obsm["SPECTRA_cell_scores"]  # cells x factors matrix of cell scores
vocab = adata.var["spectra_vocab"]  # boolean: the genes used to fit the model
overlap = adata.uns["SPECTRA_overlap"]  # overlap coefficient of each factor with each input gene set

np.save("spectra_cell_scores.npy", cell_scores)
