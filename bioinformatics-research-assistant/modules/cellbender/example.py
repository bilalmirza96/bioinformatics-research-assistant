# BRA module (own; code from https://github.com/broadinstitute/CellBender)
#
# CellBender remove-background: cell calling and ambient RNA removal on the RAW droplet matrix of one capture,
# followed by doublet detection.
#
# Source URL:       https://github.com/broadinstitute/CellBender  (docs/source/usage/index.rst, "Example";
#                   docs/source/tutorial/index.rst, "Use output count matrix in downstream analyses";
#                   rendered at https://cellbender.readthedocs.io)
# Retrieved:        2026-12-02
# Upstream licence: BSD 3-Clause (CellBender LICENSE file; copyright Broad Institute, Inc. 2019)
# Paper DOI:        10.1038/s41592-023-01943-7 (Fleming et al., Nature Methods 2023)
# Doublet step:     scanpy.pp.scrublet (Scrublet, paper DOI 10.1016/j.cels.2018.11.005); code owned by the pack
#                   skill bio-single-cell-doublet-detection.
#
# Author decision 2026-11-29 (BRA lint S16): doublet detection runs before SoupX or DecontX. CellBender is the
# one ambient tool that may run first, on the raw droplet matrix; doublet detection then runs on its output.
#
# Only calls to the published packages; no new algorithm. One capture per run.
# Adapted from the sources: the documented console command is called through subprocess with the same
# arguments; file names are placeholders; the doublet step is added after CellBender as the author decision
# requires (it is not part of the CellBender tutorial).
# GPU: the documentation says a CUDA GPU is highly recommended for real data (about 30 minutes for the
# tutorial's full dataset on one GPU); leave out --cuda only for a small test.
# Seed: CellBender's own seed option was not checked in the opened pages, so none is passed here; the
# doublet step uses seed 42.
#
# Install (README): pip install cellbender   (in its own conda environment)

import subprocess

import scanpy as sc
from cellbender.remove_background.downstream import anndata_from_h5

raw_h5 = "path/to/outs/raw_feature_bc_matrix.h5"   # unfiltered Cell Ranger matrix; do NOT pre-filter it
out_h5 = "cellbender_output.h5"

# ---- Step 1: CellBender on the raw droplet matrix (usage page, "Example") ------------------------------------
# The documentation says: do no preprocessing, feature selection or barcode selection first.
subprocess.run(
    ["cellbender", "remove-background",
     "--cuda",
     "--input", raw_h5,
     "--output", out_h5],
    check=True)
# Outputs include cellbender_output.h5 (all analysed droplets), cellbender_output_filtered.h5 (droplets with
# posterior cell probability above 0.5), cellbender_output_cell_barcodes.csv and cellbender_output_report.html.
# Read the HTML report: it warns when a run looks anomalous.

# ---- Step 2: load the output (tutorial, "Use output count matrix in downstream analyses") --------------------
# Filtered matrix with the CellBender counts in adata.X:
adata = sc.read_10x_h5("cellbender_output_filtered.h5")
adata.var_names_make_unique()
# With the CellBender metadata (cell_probability, background_fraction, ambient_expression):
adata_meta = anndata_from_h5(out_h5)
called = adata_meta[adata_meta.obs["cell_probability"] > 0.5]
print(called)

# ---- Step 3: doublet detection after CellBender, before any other QC filter or normalization -----------------
# One capture here; for several captures pass batch_key="<capture column>". Settings need a written reason (D9).
sc.pp.scrublet(adata, random_state=42)
print(adata.obs["predicted_doublet"].value_counts())
adata.write_h5ad("cellbender_counts_with_doublet_calls.h5ad")
