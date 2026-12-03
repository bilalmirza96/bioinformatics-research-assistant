# BRA module (own; code from https://github.com/theislab/moscot_notebooks)
#
# moscot: optimal transport between measured time points; ancestors, descendants and cell-type transitions.
#
# Source URL:       https://github.com/theislab/moscot_notebooks  (tutorials/200_temporal_problem.ipynb, sections
#                   "Preliminaries", "Prepare the TemporalProblem", "Solve the TemporalProblem", "Identifying
#                   ancestors and descendants of cells"; rendered at https://moscot.readthedocs.io)
# Retrieved:        2026-12-02
# Upstream licence: BSD-3-Clause (LICENSE of theislab/moscot). Short documented usage only.
# Paper DOI:        10.1038/s41586-024-08453-2 (Klein et al., Nature 2025)
#
# Needs real time points in .obs and one latent space shared by all time points in .obsm. Built on JAX (OTT);
# a GPU is optional. The tutorial dataset is downloaded on first use.
#
# Only calls to the published package; no new algorithm.
# Adapted from the tutorial:
#   1. The tutorial also builds a kNN graph per pair of time points and passes it with set_graph_xy to use a
#      geodesic cost. That optional step is left out here, so the cost is the default the tutorial names: squared
#      Euclidean distance in the latent space. No random step remains, so no seed argument is needed; the BRA seed
#      is recorded below. If the graph step is added, give sc.pp.neighbors the argument random_state=42.
#   2. The numeric time column is made with a mapping instead of the tutorial's helper function.
#   3. Plots are left out; the transition tables are saved.

import moscot as mt
from moscot.problems.time import TemporalProblem

SEED = 42  # BRA seed; no call below draws random numbers

adata = mt.datasets.pancreas_multiome(rna_only=True, force_download=False)

# Filtering to the relevant cell types often helps to get a more accurate mapping (tutorial)
endocrine_celltypes = [
    "Ngn3 low",
    "Ngn3 high",
    "Ngn3 high cycling",
    "Fev+",
    "Fev+ Alpha",
    "Fev+ Beta",
    "Fev+ Delta",
    "Eps. progenitors",
    "Alpha",
    "Beta",
    "Delta",
    "Epsilon",
]
adata = adata[adata.obs["cell_type"].isin(endocrine_celltypes)].copy()

# The TemporalProblem needs numeric time
stage_to_time = {"E14.5": 14.5, "E15.5": 15.5, "E16.5": 16.5}
adata.obs["time"] = adata.obs["stage"].astype(str).map(stage_to_time).astype("category")

# ---- Prepare: time_key is the time column, joint_attr the latent space used for the cost ----------------------
tp0 = TemporalProblem(adata)
tp0 = tp0.prepare(time_key="time", joint_attr="X_MultiVI")

# ---- Solve: small epsilon for a sparse mapping; scale_cost="mean" normalizes the cost matrix ------------------
tp0 = tp0.solve(epsilon=1e-3, scale_cost="mean", max_iterations=1e7)

# ---- Ancestors (forward=False) and descendants (forward=True) aggregated by cell type -------------------------
order_celltypes = [
    "Ngn3 low",
    "Ngn3 high cycling",
    "Ngn3 high",
    "Eps. progenitors",
    "Fev+",
    "Fev+ Alpha",
    "Fev+ Beta",
    "Fev+ Delta",
    "Alpha",
    "Beta",
    "Delta",
    "Epsilon",
]
ct_anc = tp0.cell_transition(
    14.5,
    15.5,
    {"cell_type": order_celltypes},
    {"cell_type": order_celltypes},
    forward=False,
    key_added="transitions_14.5_15.5_large",
)
ct_desc = tp0.cell_transition(
    14.5,
    15.5,
    {"cell_type": order_celltypes},
    {"cell_type": order_celltypes},
    forward=True,
    key_added="transitions_14.5_15.5",
)
ct_anc.to_csv("moscot_ancestors_14.5_15.5.csv")
ct_desc.to_csv("moscot_descendants_14.5_15.5.csv")
