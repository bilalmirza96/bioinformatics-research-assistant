# BRA module (own; code from https://github.com/Lotfollahi-lab/nichecompass)
#
# NicheCompass: niche identification on ONE spatial sample, with gene-program (GP) characterization.
#
# Source URL:       https://github.com/Lotfollahi-lab/nichecompass
#                   docs/tutorials/notebooks/mouse_cns_single_sample.ipynb ("Mouse CNS Single Sample Tutorial"),
#                   sections 1.2, 1.4, 2.1-2.3, 3.1, 4.2, 4.3.2. Rendered: https://nichecompass.readthedocs.io/
# Retrieved:        2026-12-02
# Upstream licence: BSD-3-Clause (repository LICENSE). Short documented usage only.
# Paper DOI:        10.1038/s41588-025-02120-6 (Birk et al., Nature Genetics 2025)
#
# Only calls to the published packages (nichecompass, squidpy, scanpy); no new algorithm.
# Adapted from the tutorial:
#   - seed 42: NicheCompass(seed=42), run_differential_gp_tests(seed=42) (both are documented arguments; the
#     package default is 0) and random_state=42 on the scanpy calls (BRA lint S1).
#   - the tutorial's Google Drive download, timestamped folders, colour dictionaries and all plots are left out.
#   - paths and obs keys are placeholders for your own data; the tutorial values are kept as defaults.
#   - a pointer to the load step for a model trained earlier is left out.
# Input: one AnnData at cell resolution with raw counts in adata.layers["counts"] and coordinates in
# adata.obsm["spatial"]. For Visium HD, segment or aggregate the 2 um bins into cells first (BRA lint S15 rule).
# GPU recommended by the authors; Apple silicon and multi-GPU training are not supported (installation guide).
# The MEBOCOST enzyme-sensor files ship with the repository (data/gene_programs); OmniPath and NicheNet
# networks are downloaded by the package on first use.
# One sample describes one tissue section. Niches compared between conditions need several patients and a
# sample-integration run (tutorial mouse_cns_sample_integration.ipynb), tested at patient level.

import os
import random

import numpy as np
import scanpy as sc
import squidpy as sq

from nichecompass.models import NicheCompass
from nichecompass.utils import (add_gps_from_gp_dict_to_adata,
                                extract_gp_dict_from_mebocost_ms_interactions,
                                extract_gp_dict_from_nichenet_lrt_interactions,
                                extract_gp_dict_from_omnipath_lr_interactions,
                                filter_and_combine_gp_dict_gps_v2)

random.seed(42)
np.random.seed(42)

# ---- 1.2 Define parameters (tutorial values) -----------------------------------------------------------------
species = "mouse"                      # "human" or "mouse"
spatial_key = "spatial"
n_neighbors = 4

# AnnData keys
counts_key = "counts"
adj_key = "spatial_connectivities"
gp_names_key = "nichecompass_gp_names"
active_gp_names_key = "nichecompass_active_gp_names"
gp_targets_mask_key = "nichecompass_gp_targets"
gp_targets_categories_mask_key = "nichecompass_gp_targets_categories"
gp_sources_mask_key = "nichecompass_gp_sources"
gp_sources_categories_mask_key = "nichecompass_gp_sources_categories"
latent_key = "nichecompass_latent"

# Architecture
conv_layer_encoder = "gcnconv"         # change to "gatv2conv" if enough compute and memory
active_gp_thresh_ratio = 0.01

# Trainer
n_epochs = 400
n_epochs_all_gps = 25
lr = 0.001
lambda_edge_recon = 500000.
lambda_gene_expr_recon = 300.
lambda_l1_masked = 0.                  # prior GP regularization
edge_batch_size = 1024                 # increase if more memory available or decrease to save memory
n_sampled_neighbors = 4
use_cuda_if_available = True

# Analysis
latent_leiden_resolution = 0.4
latent_cluster_key = f"latent_leiden_{str(latent_leiden_resolution)}"
differential_gp_test_results_key = "nichecompass_differential_gp_test_results"

# ---- 1.4 Configure paths --------------------------------------------------------------------------------------
adata_path = "path/to/your/spatial_sample.h5ad"
ga_data_folder_path = "data/gene_annotations"       # folders of the nichecompass repository
gp_data_folder_path = "data/gene_programs"
omnipath_lr_network_file_path = f"{gp_data_folder_path}/omnipath_lr_network.csv"
nichenet_lr_network_file_path = f"{gp_data_folder_path}/nichenet_lr_network_v2_{species}.csv"
nichenet_ligand_target_matrix_file_path = f"{gp_data_folder_path}/nichenet_ligand_target_matrix_v2_{species}.csv"
mebocost_enzyme_sensor_interactions_folder_path = f"{gp_data_folder_path}/metabolite_enzyme_sensor_gps"
gene_orthologs_mapping_file_path = f"{ga_data_folder_path}/human_mouse_gene_orthologs.csv"
model_folder_path = "artifacts/single_sample/model"
os.makedirs(model_folder_path, exist_ok=True)

# ---- 2.1 Create the prior-knowledge gene program (GP) mask ---------------------------------------------------
# Retrieve OmniPath GPs (source: ligand genes; target: receptor genes)
omnipath_gp_dict = extract_gp_dict_from_omnipath_lr_interactions(
    species=species,
    load_from_disk=False,
    save_to_disk=True,
    lr_network_file_path=omnipath_lr_network_file_path,
    gene_orthologs_mapping_file_path=gene_orthologs_mapping_file_path,
    plot_gp_gene_count_distributions=False)

# Retrieve NicheNet GPs (source: ligand genes; target: receptor genes, target genes)
nichenet_gp_dict = extract_gp_dict_from_nichenet_lrt_interactions(
    species=species,
    version="v2",
    keep_target_genes_ratio=1.,
    max_n_target_genes_per_gp=250,
    load_from_disk=False,
    save_to_disk=True,
    lr_network_file_path=nichenet_lr_network_file_path,
    ligand_target_matrix_file_path=nichenet_ligand_target_matrix_file_path,
    gene_orthologs_mapping_file_path=gene_orthologs_mapping_file_path,
    plot_gp_gene_count_distributions=False)

# Retrieve MEBOCOST GPs (source: enzyme genes; target: sensor genes)
mebocost_gp_dict = extract_gp_dict_from_mebocost_ms_interactions(
    dir_path=mebocost_enzyme_sensor_interactions_folder_path,
    species=species,
    plot_gp_gene_count_distributions=False)

# Filter and combine GPs
gp_dicts = [omnipath_gp_dict, nichenet_gp_dict, mebocost_gp_dict]
combined_gp_dict = filter_and_combine_gp_dict_gps_v2(
    gp_dicts,
    verbose=True)
print(f"Number of gene programs after filtering and combining: {len(combined_gp_dict)}.")

# ---- 2.2 Load data and compute the spatial neighbour graph ---------------------------------------------------
adata = sc.read_h5ad(adata_path)
assert counts_key in adata.layers, "NicheCompass needs raw counts in adata.layers['counts']"

sq.gr.spatial_neighbors(adata,
                        coord_type="generic",
                        spatial_key=spatial_key,
                        n_neighs=n_neighbors)

# Make adjacency matrix symmetric
adata.obsp[adj_key] = (
    adata.obsp[adj_key].maximum(
        adata.obsp[adj_key].T))

# ---- 2.3 Add the GP mask to the data -------------------------------------------------------------------------
add_gps_from_gp_dict_to_adata(
    gp_dict=combined_gp_dict,
    adata=adata,
    gp_targets_mask_key=gp_targets_mask_key,
    gp_targets_categories_mask_key=gp_targets_categories_mask_key,
    gp_sources_mask_key=gp_sources_mask_key,
    gp_sources_categories_mask_key=gp_sources_categories_mask_key,
    gp_names_key=gp_names_key,
    min_genes_per_gp=2,
    min_source_genes_per_gp=1,
    min_target_genes_per_gp=1,
    max_genes_per_gp=None,
    max_source_genes_per_gp=None,
    max_target_genes_per_gp=None)

# ---- 3.1 Initialize, train and save the model ----------------------------------------------------------------
model = NicheCompass(adata,
                     counts_key=counts_key,
                     adj_key=adj_key,
                     gp_names_key=gp_names_key,
                     active_gp_names_key=active_gp_names_key,
                     gp_targets_mask_key=gp_targets_mask_key,
                     gp_targets_categories_mask_key=gp_targets_categories_mask_key,
                     gp_sources_mask_key=gp_sources_mask_key,
                     gp_sources_categories_mask_key=gp_sources_categories_mask_key,
                     latent_key=latent_key,
                     conv_layer_encoder=conv_layer_encoder,
                     active_gp_thresh_ratio=active_gp_thresh_ratio,
                     seed=42)

model.train(n_epochs=n_epochs,
            n_epochs_all_gps=n_epochs_all_gps,
            lr=lr,
            lambda_edge_recon=lambda_edge_recon,
            lambda_gene_expr_recon=lambda_gene_expr_recon,
            lambda_l1_masked=lambda_l1_masked,
            edge_batch_size=edge_batch_size,
            n_sampled_neighbors=n_sampled_neighbors,
            use_cuda_if_available=use_cuda_if_available,
            verbose=False)

# Compute latent neighbor graph
sc.pp.neighbors(model.adata,
                use_rep=latent_key,
                key_added=latent_key,
                random_state=42)

# Compute UMAP embedding (display only; no clustering or testing on UMAP coordinates)
sc.tl.umap(model.adata,
           neighbors_key=latent_key,
           random_state=42)

# Save trained model
model.save(dir_path=model_folder_path,
           overwrite=True,
           save_adata=True,
           adata_file_name="adata.h5ad")

# ---- 4.2 Identify niches: Leiden clustering of the latent GP space -------------------------------------------
sc.tl.leiden(adata=model.adata,
             resolution=latent_leiden_resolution,
             key_added=latent_cluster_key,
             neighbors_key=latent_key,
             random_state=42)

# ---- 4.3.2 Differential GPs: which gene programs mark each niche ---------------------------------------------
active_gps = model.get_active_gps()
print(f"Number of total gene programs: {len(model.adata.uns[gp_names_key])}.")
print(f"Number of active gene programs: {len(active_gps)}.")

selected_cats = None          # all niches
comparison_cats = "rest"      # one-vs-rest
log_bayes_factor_thresh = 2.3

enriched_gps = model.run_differential_gp_tests(
    cat_key=latent_cluster_key,
    selected_cats=selected_cats,
    comparison_cats=comparison_cats,
    log_bayes_factor_thresh=log_bayes_factor_thresh,
    seed=42)

# Results are stored in a data frame in the adata object
results = model.adata.uns[differential_gp_test_results_key]
results.to_csv("nichecompass_differential_gp_test_results.csv", index=False)
model.adata.obs[[latent_cluster_key]].to_csv("nichecompass_niches.csv")
