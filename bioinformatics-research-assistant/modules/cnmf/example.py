# BRA module (own; code from https://github.com/dylkot/cNMF)
#
# cNMF: consensus non-negative matrix factorization for gene expression programs and their usage per cell.
#
# Source URL:       https://github.com/dylkot/cNMF  (README.md, section "Running cNMF", Python block; "Some usage
#                   notes" for parallel workers and input formats)
# Retrieved:        2026-12-02
# Upstream licence: MIT (LICENSE file in the repository). Short documented usage only.
# Paper DOI:        10.7554/eLife.43803 (Kotliar et al., eLife 2019)
#
# Input is a raw count matrix (cells x genes) of cells that already passed QC and doublet removal: an .h5ad file
# with counts in X, a tab-delimited text file, or a 10x mtx folder (README, "Input data").
#
# Only calls to the published package; no new algorithm.
# Adapted from the README:
#   1. seed=42 (BRA rule); the README uses seed=14.
#   2. "import numpy as np" added (the README block uses np.arange without the import).
#   3. k is not chosen in advance: the README example uses k=10 for its example data. Read the k selection plot
#      (stability against error) first, then set K and write the reason in the design (BRA D9).

import numpy as np
from cnmf import cNMF

cnmf_obj = cNMF(output_dir="./example_data", name="example_cNMF")

# Normalize the highly variable genes and set up the replicate runs for each k
cnmf_obj.prepare(counts_fn="./example_data/counts_prefiltered.txt", components=np.arange(5, 14), n_iter=100, seed=42)

# Run the factorizations. One worker here; the README shows how to split the work over several workers.
cnmf_obj.factorize(worker_i=0, total_workers=1)
cnmf_obj.combine()

# Stability and error for each k: example_data/example_cNMF/example_cNMF.k_selection.png
cnmf_obj.k_selection_plot()

# Consensus programs for the chosen k. density_threshold removes outlier replicate spectra; inspect the
# clustergram that consensus() writes before trusting the result.
K = 10
cnmf_obj.consensus(k=K, density_threshold=0.01)

# usage: cells x programs, each cell normalized to sum to 1. spectra_scores: Z-score unit program matrix.
# spectra_tpm: programs in TPM units. top_genes: top 100 genes per program, ordered.
# cNMF also writes these tables to ./example_data/example_cNMF/ (README, list of output files).
usage, spectra_scores, spectra_tpm, top_genes = cnmf_obj.load_results(K=K, density_threshold=0.01)
