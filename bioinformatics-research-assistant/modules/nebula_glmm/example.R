# BRA module (own; code from https://github.com/lhe17/nebula)
#
# NEBULA: negative binomial mixed model on cells with a subject (donor) random effect.
#
# Source URL:       https://github.com/lhe17/nebula  (README.md, sections "Basic usage", "Specifying scaling factors",
#                   "Using Seurat/SingleCellExperiment Objects", "Filtering low-expression genes", "Checking
#                   convergence for the summary statistics and quality control", "Special attention paid to testing
#                   subject-level variables")
# Retrieved:        2026-12-02
# Upstream licence: MIT + file LICENSE (nebula DESCRIPTION, version 1.5.9). Short documented usage only.
# Paper DOI:        10.1038/s42003-021-02146-6 (He et al., Communications Biology 2021)
#
# Author decision (BRA lint S9, L029): differential expression between conditions is tested at the donor level.
# NEBULA meets it with the subject random effect: every model below is given the subject id of each cell.
# The README warns that a subject-level variable (condition per donor) needs more than 30 subjects, and that with
# few subjects DESeq2 or edgeR on pseudobulk should be used. With fewer subjects BRA runs pseudobulk instead.
#
# Only calls to the published package; no new algorithm.
# Adapted from the README:
#   1. set.seed(42) added (BRA rule).
#   2. cpc = 0.005 is written out (the README names this value in "Filtering low-expression genes").
#   3. The convergence filter and p.adjust(method = "BH") are added because the README says a code of -20 or
#      lower means poor convergence and that the returned p-values are raw.

set.seed(42)

library(nebula)

# ---- Basic usage (README): example data, 10 genes, 30 subjects ------------------------------------------------
data(sample_data)
# sample_data$count : genes x cells count matrix (integers; matrix or dgCMatrix)
# sample_data$sid   : subject id of each cell; cells of one subject must be consecutive (see group_cell below)
# sample_data$pred  : predictors (X1, X2, cc)

# The intercept term must be included in the design matrix.
df <- model.matrix(~ X1 + X2 + cc, data = sample_data$pred)

# ---- Subject-level variable (README, "Special attention paid to testing subject-level variables") ------------
# REML through model = 'NBLMM', reml = 1; the offset is the scaling factor of each cell (for example library size).
re <- nebula(sample_data$count, sample_data$sid, pred = df, offset = sample_data$offset,
             model = "NBLMM", reml = 1, cpc = 0.005, ncore = 1)

# ---- Quality control and multiplicity (README text; see "Adapted") --------------------------------------------
res <- re$summary
res$convergence <- re$convergence
res <- res[res$convergence > -20, ]
res$padj_cccontrol <- p.adjust(res$p_cccontrol, method = "BH")
write.csv(res, "nebula_cc_results.csv", row.names = FALSE)

# ---- From a Seurat or SingleCellExperiment object (README) ----------------------------------------------------
# sample_seurat <- load_sample_seurat()
# seuratdata <- scToNeb(obj = sample_seurat, assay = "RNA", id = "replicate", pred = c("celltype", "tech"),
#                       offset = "nCount_RNA")
# df <- model.matrix(~ celltype + tech, data = seuratdata$pred)   # the variables must not contain NA
# data_g <- group_cell(count = seuratdata$count, id = seuratdata$id, pred = df, offset = seuratdata$offset)
# re <- nebula(data_g$count, data_g$id, pred = data_g$pred, offset = data_g$offset)
