# BRA module (own; code from https://github.com/bnprks/BPCells)
#
# BPCells: write a counts matrix to bit-packed files on disk and open it without loading it into memory,
# optionally as the counts layer of a Seurat v5 object.
#
# Source URL:       https://github.com/bnprks/BPCells  (r/vignettes/pbmc3k.Rmd, section "Data Loading";
#                   rendered at https://bnprks.github.io/BPCells/articles/pbmc3k.html)
#                   Seurat v5 use: https://github.com/satijalab/seurat  (vignettes/bpcells_interaction_vignette.Rmd,
#                   section "Load Data from one h5 file")
# Retrieved:        2026-12-02
# Upstream licence: Apache-2.0 or MIT (BPCells r/DESCRIPTION, version 0.3.1). Seurat: MIT + file LICENSE.
# Paper DOI:        10.1101/2025.03.27.645853 (Parks et al., bioRxiv 2025; preprint)
#
# Only calls to the published packages; no new algorithm. Storage step only: nothing is filtered or normalized.
# Adapted from the sources: file names are placeholders; the vignettes' downloads are left out; the Seurat
# vignette's gene-identifier conversion (an Azimuth internal function) is left out.
# No random step here; the seed is set for the steps that follow in the same session.
#
# Install (BPCells README): remotes::install_github("bnprks/BPCells/r")   (needs the HDF5 library)

set.seed(42)

library(BPCells)

h5_file <- "path/to/raw_feature_bc_matrix.h5"   # 10x HDF5 counts of one capture
mat_dir <- "path/to/bpcells/sample_rna_raw"     # folder that will hold the bit-packed matrix

# Convert the 10x matrix to the bit-packed format on disk (BPCells basic tutorial, "Data Loading")
if (!file.exists(mat_dir)) {
  mat_raw <- write_matrix_dir(
    mat = open_matrix_10x_hdf5(h5_file, feature_type = "Gene Expression"),
    dir = mat_dir
  )
} else {
  mat_raw <- open_matrix_dir(mat_dir)
}
mat_raw

# Counts stay on disk; column sums stream through the file (tutorial, "RNA-seq filtering")
reads_per_cell <- Matrix::colSums(mat_raw)

# Seurat v5 with on-disk counts (Seurat BPCells vignette, "Load Data from one h5 file"):
#   library(Seurat)
#   obj <- CreateSeuratObject(counts = open_matrix_dir(dir = mat_dir))
# An existing Seurat v5 object can be moved to disk the same way (same vignette):
#   write_matrix_dir(mat = obj[["RNA"]]$counts, dir = mat_dir)
#   obj[["RNA"]]$counts <- open_matrix_dir(dir = mat_dir)
