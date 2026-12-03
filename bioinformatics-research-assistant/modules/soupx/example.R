# BRA module (own; code from https://github.com/constantAmateur/SoupX)
#
# SoupX: ambient RNA removal for one 10x channel, run AFTER doublet detection.
#
# Source URL:       https://github.com/constantAmateur/SoupX  (README.md "Quickstart"; vignettes/pbmcTutorial.Rmd,
#                   sections "Quickstart", "Loading the data", "Loading into Seurat")
#                   Same vignette on CRAN: https://cran.r-project.org/web/packages/SoupX/vignettes/pbmcTutorial.html
# Retrieved:        2026-12-02
# Upstream licence: GPL-2 (SoupX DESCRIPTION, version 1.6.2). Short documented usage only; no SoupX code is copied.
# Paper DOI:        10.1093/gigascience/giaa151 (Young & Behjati, GigaScience 2020)
# Doublet step:     scDblFinder, called as its vignette shows (https://plger.github.io/scDblFinder/); code owned by
#                   the pack skill bio-single-cell-doublet-detection. Paper DOI 10.12688/f1000research.73600.2
#
# Author decision 2026-11-29 (BRA lint S16): BRA runs doublet detection (scDblFinder) BEFORE SoupX. SoupX and
# DecontX change the counts that doublet detection relies on, so doublets are called first on the raw,
# uncorrected counts. CellBender is the one ambient tool that may run before doublet detection.
#
# Only calls to the published packages; no new algorithm. One capture (one Cell Ranger "outs" folder) per run.
# Adapted from the sources: the folder names below are those of Cell Ranger 3 and later; the vignette's PBMC
# example uses the older "filtered_gene_bc_matrices/GRCh38" layout.

set.seed(42)

outs <- "path/to/your/cellranger/outs/folder"

# ---- Step 1: doublets first, on the raw (uncorrected) counts of the called cells ------------------------------
library(SingleCellExperiment)
library(scDblFinder)

toc <- Seurat::Read10X(file.path(outs, "filtered_feature_bc_matrix"))   # table of counts (cells)
sce <- SingleCellExperiment(list(counts = toc))
# One capture here. For several captures pass samples="<capture column>" and a seeded BPPARAM, as the
# scDblFinder vignette says (set.seed alone is not enough then). Settings need a written reason (BRA D9).
sce <- scDblFinder(sce)
table(sce$scDblFinder.class)
doublets <- data.frame(barcode = colnames(sce), score = sce$scDblFinder.score, class = sce$scDblFinder.class)

# ---- Step 2: ambient RNA removal, SoupX README Quickstart ----------------------------------------------------
library(SoupX)

# Load data and estimate soup profile (reads the raw and filtered matrices and the Cell Ranger clusters)
sc <- load10X(outs)
# Estimate rho
sc <- autoEstCont(sc)
# Clean the data
out <- adjustCounts(sc)
# For data not mapped with Cell Ranger the README gives the manual route instead:
#   sc <- SoupChannel(table_of_droplets, table_of_counts)
#   sc <- setClusters(sc, cluster_labels)
#   sc <- autoEstCont(sc)
#   out <- adjustCounts(sc)
# adjustCounts returns non-integer counts by default; pass roundToInt=TRUE when a later step needs integers.

# ---- Step 3: keep the doublet calls with the corrected matrix ------------------------------------------------
stopifnot(identical(colnames(out), doublets$barcode))
write.csv(doublets, "doublet_calls.csv", row.names = FALSE)
out_singlets <- out[, doublets$class == "singlet"]
# The corrected matrix replaces the original table of counts downstream (vignette, "Loading into Seurat"):
#   srat <- Seurat::CreateSeuratObject(out_singlets)
