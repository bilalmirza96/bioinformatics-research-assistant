# BRA module (own; code from https://github.com/powellgenomicslab/DropletQC)
#
# Damaged-cell detection for one capture by two published routes:
#   A. DropletQC: nuclear fraction (intronic reads / all reads) per barcode, then empty droplets and damaged cells
#   B. miQC: mixture model on mitochondrial fraction against number of detected genes
#
# Source URL:       https://github.com/powellgenomicslab/DropletQC  (vignettes/dropletQC.Rmd, sections
#                   "Calculating the nuclear fraction", "Identifying empty droplets", "Identifying damaged cells")
#                   miQC: https://github.com/greenelab/miQC  (vignettes/miQC.Rmd, sections "Scater preprocessing"
#                   and "Basic usage"); https://bioconductor.org/packages/release/bioc/html/miQC.html
# Retrieved:        2026-12-02
# Upstream licence: DropletQC: MIT + file LICENSE (DESCRIPTION, version 0.0.0.9000).
#                   miQC: BSD_3_clause + file LICENSE (DESCRIPTION, version 1.7.1).
# Paper DOI:        10.1186/s13059-021-02547-0 (DropletQC; Muskovic & Powell, Genome Biology 2021)
#                   10.1371/journal.pcbi.1009290 (miQC; Hippen et al., PLOS Computational Biology 2021)
#
# Only calls to the published packages; no new algorithm. One capture per run. Both routes flag cells; they run
# on raw counts, before normalization. Keep the flags as metadata and record the reason for every removal.
# Adapted from the sources: the vignettes' packaged toy data are replaced by placeholders for one Cell Ranger
# "outs" folder; UMI counts per barcode come from the filtered matrix; the mitochondrial pattern is "^MT-"
# for human gene symbols (the miQC vignette uses "^mt-" for its mouse data); plots are left out.

set.seed(42)

outs <- "path/to/your/cellranger/outs/folder"   # needs possorted_genome_bam.bam (+ .bai) and the filtered matrix
counts <- Seurat::Read10X(file.path(outs, "filtered_feature_bc_matrix"))

# ---- Route A: DropletQC ---------------------------------------------------------------------------------------
library(DropletQC)

# Nuclear fraction from the BAM region tags written by Cell Ranger (vignette, "Using region tags").
# Without region tags the vignette uses nuclear_fraction_annotation() with a gene annotation file instead.
nf <- nuclear_fraction_tags(outs = outs)
# One-column data frame (nuclear_fraction); row names are the barcodes, in the order of the filtered matrix.

# Data frame with the nuclear fraction in the first column and UMI counts in the second (vignette)
nf.umi <- data.frame(nf = nf$nuclear_fraction, umi = Matrix::colSums(counts)[rownames(nf)])
ed <- identify_empty_drops(nf_umi = nf.umi)
table(ed$cell_status)

# Damaged cells: the vignette recommends running this AFTER cell types are annotated, because nuclear
# fraction and UMI count differ between cell types. Add a cell_type column, then:
#   ed$cell_type <- cell_type_labels
#   ed.dc <- identify_damaged_cells(ed, verbose = FALSE, output_plots = TRUE)
#   table(ed.dc[[1]]$cell_status)        # "cell", "empty_droplet" or "damaged_cell"

# ---- Route B: miQC --------------------------------------------------------------------------------------------
suppressPackageStartupMessages({
    library(SingleCellExperiment)
    library(scater)
    library(flexmix)
    library(miQC)
})

sce <- SingleCellExperiment(list(counts = counts))
mt_genes <- grepl("^MT-", rownames(sce))
feature_ctrls <- list(mito = rownames(sce)[mt_genes])
sce <- addPerCellQC(sce, subsets = feature_ctrls)

model <- mixtureModel(sce)          # linear mixture model (flexmix)
parameters(model)
head(posterior(model))
# Inspect before filtering (vignette): plotMetrics(sce); plotModel(sce, model); plotFiltering(sce, model)
sce_kept <- filterCells(sce, model)
sce_kept
