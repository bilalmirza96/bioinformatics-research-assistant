# BRA module (own; code from https://github.com/scverse/rapids_singlecell-notebooks)
#
# rapids-singlecell: the Scanpy preprocessing, PCA, neighbours, UMAP and Leiden steps on an NVIDIA GPU.
#
# Source URL:       https://github.com/scverse/rapids_singlecell-notebooks  (01_basic_workflow.ipynb, the "Basic
#                   Demo Workflow" tutorial of the documentation at https://rapids-singlecell.scverse.org)
# Retrieved:        2026-12-02
# Upstream licence: MIT (LICENSE files of scverse/rapids_singlecell and scverse/rapids_singlecell-notebooks)
# Paper DOI:        10.48550/arXiv.2603.02402 (Dicks et al., arXiv 2026; preprint)
#
# Only calls to the published packages; no new algorithm. NEEDS an NVIDIA GPU with CUDA; there is no CPU path.
# Adapted from the source: the tutorial's example download, timing cells and plots are left out; the input is
# a placeholder and must already be per-capture QC'd and doublet-called (stage S02); the tutorial's fixed
# filter values (fewer than 5000 genes, under 20% mitochondrial) are replaced by a pointer to the project's
# own per-sample QC; raw counts are kept in layers["counts"] before normalization (count models need them);
# rng=42 is passed to the stochastic steps (current argument name; older releases call it random_state);
# the tutorial's Harmony, t-SNE, marker ranking and diffusion-map steps are left out.
#
# Install (docs/installation.md): pip install rapids-singlecell-cu13   (or -cu12, to match the CUDA version)

import anndata as ad
import cupy as cp
import rapids_singlecell as rsc
import rmm
from anndata.acc import A
from rmm.allocators.cupy import rmm_cupy_allocator

rmm.reinitialize(
    managed_memory=False,  # Keep allocations in device memory
    pool_allocator=False,  # default is False
    devices=0,  # GPU device IDs to register. By default registers only GPU 0.
)
cp.cuda.set_allocator(rmm_cupy_allocator)

# ---- Load and move the count matrix to the GPU ---------------------------------------------------------------
adata = ad.read_h5ad("path/to/qc_filtered_singlets_counts.h5ad")   # raw counts in X
rsc.get.anndata_to_GPU(adata)

# ---- Quality-control metrics (per-sample filtering was done in stage S02) ------------------------------------
adata.var["MT"] = adata.var_names.str.startswith("MT")
adata.var["RIBO"] = adata.var_names.str.startswith("RPS")
rsc.pp.calculate_qc_metrics(adata, out=False, qc_vars=["MT", "RIBO"])
rsc.pp.filter_genes(adata, min_cells=3)

# ---- Normalize, select variable genes, scale -----------------------------------------------------------------
adata.layers["counts"] = adata.X.copy()
rsc.pp.normalize_total(adata, target_sum=1e4)
rsc.pp.log1p(adata)
rsc.pp.highly_variable_genes(adata, n_top_genes=5000, flavor="cell_ranger")
adata.raw = adata
adata = adata[:, adata.var["highly_variable"]].copy()
rsc.pp.regress_out(adata, covariates=[A.obs["total_counts"], A.obs["pct_counts_MT"]])
rsc.pp.scale(adata, max_value=10)

# ---- PCA, neighbours, UMAP, Leiden ---------------------------------------------------------------------------
rsc.tl.pca(adata, n_comps=100, rng=42)
rsc.get.anndata_to_CPU(adata)            # move X back to host memory; later steps use the PCA
rsc.pp.neighbors(adata, n_neighbors=15, n_pcs=40, rng=42)
rsc.tl.umap(adata, rng=42)               # for display only; never cluster or test on UMAP coordinates
rsc.tl.leiden(adata, resolution=0.6, rng=42)

adata.write_h5ad("rapids_singlecell_processed.h5ad")
# The tutorial notes that the GPU neighbour search is exact while Scanpy's CPU search is approximate, so
# small differences from a CPU run are expected.
