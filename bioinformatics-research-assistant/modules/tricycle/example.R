# BRA module (own; code from https://bioconductor.org/packages/release/bioc/vignettes/tricycle/inst/doc/tricycle.html)
#
# tricycle: continuous cell-cycle position (0 to 2pi) by projection onto a fixed reference embedding.
#
# Source URL:       https://bioconductor.org/packages/release/bioc/vignettes/tricycle/inst/doc/tricycle.html
#                   (vignette "tricycle: Transferable Representation and Inference of Cell Cycle", sections
#                   "Prerequisites", "Project a single cell data set to pre-learned cell cycle space", "Infer cell
#                   cycle position", "Assessing performance", "Alternative: Infer cell cycle stages"; source
#                   https://github.com/hansenlab/tricycle/blob/master/vignettes/tricycle.Rmd)
# Retrieved:        2026-12-02
# Upstream licence: GPL-3 (tricycle DESCRIPTION). Short documented usage only; no tricycle code is copied.
# Paper DOI:        10.1186/s13059-021-02581-y (Zheng et al., Genome Biology 2022)
#
# Only calls to the published package; no new algorithm.
# Adapted from the vignette: set.seed(42) is added (BRA rule; these calls are deterministic); the ggplot styling,
# the density plots, the cyclic-colour embedding plot and the "Make a new reference" sections are left out; the
# positions are written to a CSV file.
# scanpy.tl.score_genes_cell_cycle is the second tool of this module id; no code for it here.
#
# Input: a SingleCellExperiment with a library-size-normalized "logcounts" assay. The vignette says: normalize
# library size BEFORE the tricycle functions (for example scater::normalizeCounts or CPM). In BRA, QC filtering
# and doublet removal come before that normalization (author decision, lint S2). The lines below use the example
# data shipped with the package (mouse neurosphere cells, 2 samples, logcounts already present).

set.seed(42)

library(tricycle)
library(SingleCellExperiment)

data(neurosphere_example)
sce <- neurosphere_example

# ---- Step 1: project into the pre-learned cell-cycle space ---------------------------------------------------
# Reads the assay "logcounts"; the species default is mouse. For human data, other gene IDs or another gene ID
# type see ?project_cycle_space. The projection is stored in reducedDims as "tricycleEmbedding".
sce <- project_cycle_space(sce)

# ---- Step 2: infer the cell-cycle position -------------------------------------------------------------------
# Adds colData column "tricyclePosition", bound between 0 and 2pi. Rough guide from the vignette: 0.5pi start of
# S, pi start of G2M, 1.5pi middle of M, 1.75pi to 0.25pi G1/G0.
sce <- estimate_cycle_position(sce)
names(colData(sce))

# ---- Step 3: check that it worked (vignette "Assessing performance") -----------------------------------------
# Look at the projection, and at a marker gene along the position: Top2a should peak around pi.
top2a.idx <- which(rowData(sce)$Gene == 'Top2a')
fit.l <- fit_periodic_loess(sce$tricyclePosition,
                            assay(sce, 'logcounts')[top2a.idx,],
                            plot = TRUE,
                            x_lab = "Cell cycle position", y_lab = "log2(Top2a)",
                            fig.title = paste0("Expression of Top2a along the position (n=", ncol(sce), ")"))
names(fit.l)

# ---- Optional: discrete stages (Schwabe 2020 method, modified; a convenience, not part of tricycle) ----------
sce <- estimate_Schwabe_stage(sce, gname.type = 'ENSEMBL', species = 'mouse')

# ---- Keep the result; decide about regression only after inspection ------------------------------------------
# In tumour data proliferation is often biology. Do not regress the cell cycle out without a written reason.
out <- data.frame(cell = colnames(sce), tricyclePosition = sce$tricyclePosition, CCStage = sce$CCStage)
write.csv(out, "tricycle_positions.csv", row.names = FALSE)
