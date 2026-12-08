# BRA module (own; code from https://github.com/dpeerlab/Palantir)
#
# Part 1, Palantir: pseudotime, fate probabilities and entropy from a start cell.
# Part 2, CytoTRACE 2: developmental potency per cell (can support the choice of the start cell).
#
# Source URL:       https://github.com/dpeerlab/Palantir  (notebooks/Palantir_sample_notebook.ipynb, "Palantir Basic
#                   Tutorial": "Loading data", "Data processing", "Running Palantir")
#                   https://github.com/digitalcytometry/cytotrace2  (cytotrace2_python/README.md, "Running
#                   CytoTRACE 2" and "Extended usage details")
# Retrieved:        2026-12-02
# Upstream licence: Palantir: MIT (LICENSE). CytoTRACE 2: Stanford Non-Commercial Software License Agreement,
#                   non-commercial use only (LICENSE). Short documented usage only.
# Paper DOI:        10.1038/s41587-019-0068-4 (Setty et al., Nature Biotechnology 2019; Palantir)
#                   10.1038/s41592-025-02857-2 (Kang et al., Nature Methods 2025; CytoTRACE 2)
#
# Author decision (BRA lint S2): QC filtering runs before normalization. The tutorial data are pre-filtered;
# with your own data run QC and doublet removal first.
#
# Only calls to the published packages; no new algorithm.
# Adapted from the sources:
#   1. Seed 42 (BRA rule): random_state=42 in sc.pp.pca, seed=42 in run_diffusion_maps and run_palantir (their
#      defaults in the source are 0 and 20), seed=42 in cytotrace2 (README default 14).
#   2. Plots, MAGIC imputation, UMAP, branch selection and gene trends of the notebook are left out.
#   3. The start cell and terminal cells are the tutorial's cell names. They are a biological choice: with your own
#      data pick them from known markers and write the reason in the design (BRA D9).
#   4. The two parts are independent; they are in one file because the module holds both tools.

import os

import pandas as pd
import scanpy as sc

import palantir

# ================================ Part 1: Palantir (sample notebook) ===============================================
# Load sample data (~4k cells, pre-filtered)
data_dir = os.path.expanduser("./")
download_url = "https://dp-lab-data-public.s3.amazonaws.com/palantir/marrow_sample_scseq_counts.h5ad"
file_path = os.path.join(data_dir, "marrow_sample_scseq_counts.h5ad")
ad = sc.read(file_path, backup_url=download_url)

# Normalization and log transform (the notebook: skip if the data are already normalized)
sc.pp.normalize_per_cell(ad)
palantir.preprocess.log_transform(ad)

# Highly variable genes and PCA
sc.pp.highly_variable_genes(ad, n_top_genes=1500, flavor="cell_ranger")
sc.pp.pca(ad, random_state=42)

# Diffusion maps and the multiscale space
dm_res = palantir.utils.run_diffusion_maps(ad, n_components=5, seed=42)
ms_data = palantir.utils.determine_multiscale_space(ad)

# Terminal states (optional; Palantir can also find them) and the start cell
terminal_states = pd.Series(
    ["DC", "Mono", "Ery"],
    index=["Run5_131097901611291", "Run5_134936662236454", "Run4_200562869397916"],
)
start_cell = "Run5_164698952452459"
pr_res = palantir.core.run_palantir(
    ad, start_cell, num_waypoints=500, terminal_states=terminal_states, seed=42
)

# Results are stored in the AnnData: pseudotime and entropy in .obs, fate probabilities in .obsm
ad.obs[["palantir_pseudotime", "palantir_entropy"]].to_csv("palantir_pseudotime_entropy.csv")

# ================================ Part 2: CytoTRACE 2 (Python README) ==============================================
# Input: tab-delimited text, genes (rows) by cells (columns), raw or CPM/TPM counts, NOT log-transformed.
# The annotation file is optional and used for plots only. The default species is mouse.
from cytotrace2_py.cytotrace2_py import *  # noqa: E402,F403  (import form given in the README)

input_path = "/path/to/cell_expression.txt"
example_annotation_path = "/path/to/cell_annotations.txt"
example_species = "human"

results = cytotrace2(  # noqa: F405
    input_path,
    annotation_path=example_annotation_path,
    species=example_species,
    seed=42,
)
# results: data frame of potency score and potency category per cell; files are also written to cytotrace2_results/
