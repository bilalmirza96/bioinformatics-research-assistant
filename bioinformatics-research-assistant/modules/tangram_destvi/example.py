# BRA module (own; code from https://github.com/broadinstitute/Tangram)
#
# Tangram and DestVI: map a scRNA-seq reference onto multi-cell spatial spots.
#   Part A  Tangram: map cells (or clusters) to space, project cell types and genes.
#   Part B  DestVI:  cell-type proportions per spot and continuous within-type states.
#
# Source URL:       Tangram: https://github.com/broadinstitute/Tangram  (README.md "How to run Tangram at cell
#                   level", "How to run Tangram at cluster level", FAQ; tutorial_tangram_with_squidpy.ipynb for
#                   project_cell_annotations and compare_spatial_geneexp)
#                   DestVI: https://github.com/scverse/scvi-tutorials/blob/main/spatial/DestVI_tutorial.ipynb
#                   ("Multi-resolution deconvolution of spatial transcriptomics"; rendered at
#                   https://docs.scvi-tools.org/en/stable/tutorials/notebooks/spatial/DestVI_tutorial.html)
# Retrieved:        2026-12-02
# Upstream licence: Tangram BSD-3-Clause (LICENSE.md). scvi-tutorials BSD-3-Clause (LICENSE).
# Paper DOI:        Tangram 10.1038/s41592-021-01264-7 (Biancalani et al., Nature Methods 2021)
#                   DestVI  10.1038/s41587-022-01272-8 (Lopez et al., Nature Biotechnology 2022)
#
# Only calls to the published packages (tangram-sc, scvi-tools, scanpy); no new algorithm.
# Adapted from the sources:
#   - seed 42: random_state=42 in tg.map_cells_to_space (documented argument) and scvi.settings.seed = 42
#     (the DestVI tutorial sets 0); random_state=42 on sc.pp.neighbors (BRA lint S1).
#   - the tutorial's example-data download, Colab install cell, plots and the destvi_utils steps are left out.
#   - paths, obs keys and the marker list are placeholders for your own data.
#   - a spatial-unit check is added at the top (BRA lint S15): these methods never run on raw 2 um Visium HD
#     bins. Aggregate to 8 or 16 um bins, or segment bins into cells (bin2cell, Cellpose), first.
#   - Part A and Part B each reload the inputs, because DestVI needs the raw counts and its own gene filter.
# Order kept from the DestVI tutorial: gene filter (QC) before normalization; raw counts kept in
# layers["counts"] and passed to CondSCVI and DestVI (count models).
# GPU: recommended for Tangram cell mode and for DestVI. Tangram cluster mode runs on a laptop (README FAQ).

import numpy as np
import scanpy as sc
import scvi
import tangram as tg
import torch
from scvi.model import CondSCVI, DestVI

scvi.settings.seed = 42
np.random.seed(42)
torch.manual_seed(42)

sc_path = "path/to/your/scrna_reference.h5ad"     # raw counts in .X, cell-type labels in .obs
sp_path = "path/to/your/spatial_spots.h5ad"       # raw counts in .X, coordinates in .obsm["spatial"]
cluster_label = "cell_type"                       # .obs field with cell types (README: 'subclass_label')
device = "cuda:0" if torch.cuda.is_available() else "cpu"

# ---- Spatial-unit check (added; BRA lint S15) ----------------------------------------------------------------
# State what one observation of the spatial data is. Raw 2 um bins (Space Ranger square_002um) are refused.
SPATIAL_UNIT = "visium_spot"   # "visium_spot" | "slide_seq_bead" | "square_008um" | "square_016um" | "segmented_cells"
ALLOWED_UNITS = ("visium_spot", "slide_seq_bead", "square_008um", "square_016um", "segmented_cells")
if SPATIAL_UNIT not in ALLOWED_UNITS:
    raise SystemExit("Spot deconvolution does not run on raw 2 um bins: aggregate (square_008um / square_016um) "
                     "or segment into cells (bin2cell, Cellpose) first.")

# =============================== Part A: Tangram ==============================================================
ad_sc = sc.read_h5ad(sc_path)
ad_sp = sc.read_h5ad(sp_path)

# Training genes. README FAQ: "A good way to start is to use the top 1k unique marker genes, stratified across
# cell types, as training genes. Alternatively, you can map using the whole transcriptome." (genes=None)
markers = None   # or a list of marker genes chosen in an earlier, QC'd script
tg.pp_adatas(ad_sc, ad_sp, genes=markers)

# Cell-level mapping (README). ad_map.X[i, j] is the probability for cell i to be in voxel j.
ad_map = tg.map_cells_to_space(ad_sc, ad_sp, device=device, random_state=42)
# Cluster-level mapping (README; faster, less memory):
#   ad_map = tg.map_cells_to_space(ad_sc, ad_sp, mode='clusters', cluster_label=cluster_label,
#                                  device=device, random_state=42)

# Transfer cell-type annotations onto space (tutorial)
tg.project_cell_annotations(ad_map, ad_sp, annotation=cluster_label)

# Project gene expression from the single cells to space (README); a voxel-by-gene AnnData
ad_ge = tg.project_genes(ad_map, ad_sc)
# For cluster-level mapping pass the same label: tg.project_genes(ad_map, ad_sc, cluster_label=cluster_label)

# Compare projected with measured expression, gene by gene (tutorial); check the genes not used for training
df_all_genes = tg.compare_spatial_geneexp(ad_ge, ad_sp, ad_sc)
df_all_genes.to_csv("tangram_gene_scores.csv")
ad_sp.obsm["tangram_ct_pred"].to_csv("tangram_celltype_projection.csv")
ad_map.write_h5ad("tangram_map.h5ad")

# =============================== Part B: DestVI ===============================================================
sc_adata = sc.read_h5ad(sc_path)
st_adata = sc.read_h5ad(sp_path)

# let us filter some genes
G = 2000
sc.pp.filter_genes(sc_adata, min_counts=10)

sc_adata.layers["counts"] = sc_adata.X.copy()

sc.pp.highly_variable_genes(
    sc_adata, n_top_genes=G, subset=True, layer="counts", flavor="seurat_v3"
)

sc.pp.normalize_total(sc_adata, target_sum=10e4)
sc.pp.log1p(sc_adata)
sc_adata.raw = sc_adata

st_adata.layers["counts"] = st_adata.X.copy()

sc.pp.normalize_total(st_adata, target_sum=10e4)
sc.pp.log1p(st_adata)
st_adata.raw = st_adata

# filter genes to be the same on the spatial data
intersect = np.intersect1d(sc_adata.var_names, st_adata.var_names)
st_adata = st_adata[:, intersect].copy()
sc_adata = sc_adata[:, intersect].copy()
G = len(intersect)

# ---- Fit the scLVM (cell-type conditional VAE on the reference, raw counts) ----------------------------------
# The tutorial also passes fine_labels_key and batch_key; add them when your reference has those columns.
CondSCVI.setup_anndata(
    sc_adata,
    layer="counts",
    labels_key=cluster_label,
)
sc_model = CondSCVI(sc_adata, weight_obs=False, prior="mog", num_classes_mog=10)
sc_model.train()
# Tutorial note: performance deteriorates when max_epochs < 200.

# ---- Deconvolution with the stLVM ----------------------------------------------------------------------------
st_adata = st_adata[st_adata.layers["counts"].sum(1) > 10].copy()
st_adata.obs["batch"] = "spatial"


def spatial_nn_gex_smth(stadata, n_neighs):
    sc.pp.neighbors(stadata, n_neighs, use_rep="spatial", key_added="Xspatial", random_state=42)
    stadata.obsp["Xspatial_connectivities"] = stadata.obsp["Xspatial_connectivities"].ceil()
    stadata.obsp["Xspatial_connectivities"].setdiag(1)
    return stadata.obsp["Xspatial_connectivities"].dot(stadata.layers["counts"])


st_adata.layers["smoothed"] = spatial_nn_gex_smth(st_adata, n_neighs=5)

st_model = DestVI.from_rna_model(
    st_adata,
    sc_model,
    add_celltypes=2,
    n_latent_amortization=None,
    anndata_setup_kwargs={"smoothed_layer": "smoothed"},
)
st_model.train(max_epochs=2500)
# Tutorial note: the authors advise against max_epochs < 1000.

# ---- Cell type proportions -----------------------------------------------------------------------------------
st_adata.obsm["proportions"] = st_model.get_proportions()
st_adata.obsm["proportions"].to_csv("destvi_proportions.csv")

# ---- Intra cell type information (gamma: latent state per cell type per spot) --------------------------------
for ct, g in st_model.get_gamma().items():
    st_adata.obsm[f"{ct}_gamma"] = g

sc_model.save("destvi_sc_model", overwrite=True)
st_model.save("destvi_st_model", overwrite=True)
