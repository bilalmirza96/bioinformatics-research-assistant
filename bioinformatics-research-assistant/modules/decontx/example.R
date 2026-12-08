# BRA module (own; code from https://github.com/campbio/decontX)
#
# DecontX: ambient RNA decontamination on a filtered count matrix, run AFTER doublet detection.
#
# Source URL:       https://github.com/campbio/decontX  (vignettes/decontX.Rmd, sections "Importing data",
#                   "Running decontX" and "Working with Seurat"); same vignette on Bioconductor:
#                   https://bioconductor.org/packages/release/bioc/html/decontX.html
# Retrieved:        2026-12-02
# Upstream licence: MIT + file LICENSE (decontX DESCRIPTION, version 1.10.0)
# Paper DOI:        10.1186/s13059-020-1950-6 (Yang et al., Genome Biology 2020)
# Doublet step:     scDblFinder, called as its vignette shows (https://plger.github.io/scDblFinder/); code owned by
#                   the pack skill bio-single-cell-doublet-detection. Paper DOI 10.12688/f1000research.73600.2
#
# Author decision 2026-11-29 (BRA lint S16): BRA runs doublet detection BEFORE SoupX or DecontX. Doublets are
# called first on the raw, uncorrected counts; DecontX then runs on the same cells. CellBender is the one
# ambient tool that may run before doublet detection.
#
# Only calls to the published packages; no new algorithm. One capture per run.
# Adapted from the source: the doublet step is added before decontX (not part of the vignette); folder names
# are placeholders; the vignette's plots and its PBMC example data are left out.

set.seed(42)

library(SingleCellExperiment)
library(scDblFinder)

outs <- "path/to/your/cellranger/outs/folder"

# ---- Step 1: doublets first, on the raw (uncorrected) counts of the called cells ------------------------------
counts <- Seurat::Read10X(file.path(outs, "filtered_feature_bc_matrix"))
sce <- SingleCellExperiment(list(counts = counts))
# One capture here. For several captures pass samples="<capture column>" and a seeded BPPARAM, as the
# scDblFinder vignette says (set.seed alone is not enough then). Settings need a written reason (BRA D9).
sce <- scDblFinder(sce)
table(sce$scDblFinder.class)

# ---- Step 2: ambient RNA decontamination (vignette, "Running decontX" and "Working with Seurat") -------------
library(decontX)

# Filtered cells only: contamination is estimated from the other cell clusters in the same matrix
sce <- decontX(sce)
# When the raw droplet matrix exists, the vignette passes it as the background (empty droplets):
#   counts.raw <- Seurat::Read10X(file.path(outs, "raw_feature_bc_matrix"))
#   sce.raw <- SingleCellExperiment(list(counts = counts.raw))
#   sce <- decontX(sce, background = sce.raw)
# Run one capture at a time; settings such as the delta prior need a written reason in design (D9).

summary(sce$decontX_contamination)      # estimated contamination fraction per cell
# The corrected matrix is in the assay "decontXcounts"; the original counts stay in "counts".

# ---- Step 3: keep the doublet calls with the corrected matrix ------------------------------------------------
doublets <- data.frame(barcode = colnames(sce), score = sce$scDblFinder.score, class = sce$scDblFinder.class)
write.csv(doublets, "doublet_calls.csv", row.names = FALSE)
sce_singlets <- sce[, sce$scDblFinder.class == "singlet"]
# decontX counts are floating point; the vignette rounds them before a Seurat object is made:
#   seuratObject <- Seurat::CreateSeuratObject(round(decontXcounts(sce_singlets)))
