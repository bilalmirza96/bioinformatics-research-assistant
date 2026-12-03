# BRA module (own; code from https://github.com/scverse/scvi-tools)
#
# Solo (scvi-tools): doublet detection with a classifier trained on the latent space of an scVI model.
# This IS the doublet step: it runs on raw, uncorrected counts, before SoupX or DecontX.
#
# Source URL:       https://github.com/scverse/scvi-tools  (class docstring "Examples" and "Notes" of
#                   scvi.external.SOLO in src/scvi/external/solo/_model.py; user guide
#                   docs/user_guide/models/solo.md; rendered at https://docs.scvi-tools.org)
# Retrieved:        2026-12-02
# Upstream licence: BSD 3-Clause (scvi-tools LICENSE file)
# Paper DOI:        10.1016/j.cels.2020.05.010 (Bernstein et al., Cell Systems 2020)
#
# Author decision 2026-11-29 (BRA lint S16): doublet detection runs before SoupX or DecontX. No ambient
# removal runs in this script; an ambient step (SoupX, DecontX) comes after these calls.
# Author decision: scVI-family models get raw counts (layer="counts").
#
# Only calls to the published package; no new algorithm.
# Adapted from the source: the docstring example is kept; scvi.settings.seed = 42 is added; raw counts are
# registered as layer="counts"; the capture column name is a placeholder; Solo is run once per capture with
# restrict_to_batch, as the docstring "Notes" require; the calls are written to a CSV file.
# GPU: training uses a GPU when one is available and is slow without one. The user guide says Solo is slower
# than other methods when doublet detection is the only goal.
#
# Install (README): pip install scvi-tools

import anndata
import pandas as pd
import scvi

scvi.settings.seed = 42

adata = anndata.read_h5ad("path/to/raw_counts_called_cells.h5ad")   # raw counts in X; obs["capture"] = lane
adata.layers["counts"] = adata.X.copy()

# ---- Step 1: scVI on raw counts, capture as batch (docstring example, multiple batches) ----------------------
# Only count data and, optionally, a batch key: extra covariates are not supported by Solo (docstring).
scvi.model.SCVI.setup_anndata(adata, layer="counts", batch_key="capture")
vae = scvi.model.SCVI(adata)
vae.train()

# ---- Step 2: Solo, one capture (lane) at a time (docstring "Notes") ------------------------------------------
calls = []
for capture in adata.obs["capture"].astype(str).unique():
    solo = scvi.external.SOLO.from_scvi_model(vae, restrict_to_batch=capture)
    solo.train()
    scores = solo.predict()                 # probabilities, columns "doublet" and "singlet"
    scores["solo_call"] = solo.predict(soft=False)
    scores["capture"] = capture
    calls.append(scores)

doublet_calls = pd.concat(calls)
print(doublet_calls["solo_call"].value_counts())
doublet_calls.to_csv("solo_doublet_calls.csv")
# Keep the calls as metadata. Ambient removal (SoupX, DecontX), if planned, runs after this step.
