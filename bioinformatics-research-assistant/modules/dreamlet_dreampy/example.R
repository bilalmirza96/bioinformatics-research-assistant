# BRA module (own; code from https://github.com/DiseaseNeuroGenomics/dreamlet)
#
# dreamlet: differential expression between conditions on donor-level pseudobulk, with a donor random effect.
#
# Source URL:       https://github.com/DiseaseNeuroGenomics/dreamlet  (vignettes/dreamlet.Rmd, sections "Preprocess data",
#                   "Aggregate to pseudobulk", "Voom for pseudobulk", "Differential expression", "Extract results")
#                   Same vignette on Bioconductor: https://bioconductor.org/packages/release/bioc/html/dreamlet.html
# Retrieved:        2026-12-02
# Upstream licence: Artistic-2.0 (dreamlet DESCRIPTION, version 1.9.3). Short documented usage only.
# Paper DOI:        10.1038/s41467-026-75680-8 (Hoffman et al., Nature Communications 2026)
# Python port:      dreampy, https://github.com/sbwells22/dreampy (MIT), preprint doi:10.64898/2026.03.21.713408. Its README
#                   Quick start runs the same steps (aggregate_pseudobulk, filter_samples, compute_tmm_factors,
#                   filter_by_expr, log2cpm, estimate_weights, fit_models, ebayes, get_results); it is not copied here.
#
# Author decision (BRA lint S9, L029): differential expression between conditions is tested at the donor level.
# Here every test unit is one pseudobulk sample (one donor in one condition, per cell type). No cell-level test.
#
# Only calls to the published packages; no new algorithm.
# Adapted from the vignette:
#   1. set.seed(42) added (BRA rule).
#   2. The vignette fits ~ StimStatus. This dataset has each of 8 donors in both conditions, so the formula here adds
#      the donor random effect: ~ StimStatus + (1 | ind). The random-effect syntax is the one the dream vignette of
#      variancePartition shows (~ Disease + (1 | Individual)), which dreamlet uses for mixed models. With one
#      sample per donor, use the vignette's ~ StimStatus.
#   3. Plots, variance partitioning, gene set analysis and cluster comparison of the vignette are left out.

set.seed(42)

library(dreamlet)
library(muscat)
library(ExperimentHub)
library(scater)

# ---- Preprocess data (vignette) -------------------------------------------------------------------------------
# Download data, specifying EH2259 for the Kang, et al study (PBMCs, 8 individuals, control and interferon-beta)
eh <- ExperimentHub()
sce <- eh[["EH2259"]]

sce$ind <- as.character(sce$ind)

# only keep singlet cells with sufficient reads
sce <- sce[rowSums(counts(sce) > 0) > 0, ]
sce <- sce[, colData(sce)$multiplets == "singlet"]

# compute QC metrics
qc <- perCellQCMetrics(sce)

# remove cells with few or many detected genes
ol <- isOutlier(metric = qc$detected, nmads = 2, log = TRUE)
sce <- sce[, !ol]

# set variable indicating stimulated (stim) or control (ctrl)
sce$StimStatus <- sce$stim

# ---- Aggregate to pseudobulk (vignette): sum raw counts per sample and cell type ------------------------------
# Since 'ind' is the individual and 'StimStatus' is the stimulus status,
# create unique identifier for each sample
sce$id <- paste0(sce$StimStatus, sce$ind)

pb <- aggregateToPseudoBulk(sce,
  assay = "counts",
  cluster_id = "cell",
  sample_id = "id",
  verbose = FALSE
)

# one 'assay' per cell type
assayNames(pb)

# ---- Voom for pseudobulk, then differential expression (vignette; formula adapted, see header) ---------------
form <- ~ StimStatus + (1 | ind)

# Normalize and apply voom/voomWithDreamWeights
res.proc <- processAssays(pb, form, min.count = 5)

# view details of dropping samples: samples kept and formula used per cell type
details(res.proc)

# Differential expression analysis within each assay, evaluated on the voom normalized data
res.dl <- dreamlet(res.proc, form)

# names of estimated coefficients
coefNames(res.dl)

# ---- Extract results (vignette): logFC, t-statistic, p-value and FDR (adj.P.Val) per gene and cell type -------
tab <- topTable(res.dl, coef = "StimStatusstim", number = Inf)
write.csv(as.data.frame(tab), "dreamlet_StimStatusstim.csv", row.names = FALSE)

# only B cells
topTable(res.dl[["B cells"]], coef = "StimStatusstim")
