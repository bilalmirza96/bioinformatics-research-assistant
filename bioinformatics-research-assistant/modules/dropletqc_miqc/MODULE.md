# DropletQC / miQC

BRA module (own; code from https://github.com/powellgenomicslab/DropletQC)

Stage: S02 Quality Control, Ambient RNA Removal & Doublet Detection. Ecosystem: R. Evidence level:
peer_reviewed.

## What it answers

Two tools that flag low-quality barcodes. DropletQC computes the nuclear fraction (intronic share of reads) per
barcode from the BAM file and uses it with UMI counts to mark empty droplets and damaged cells. miQC fits a
mixture model of mitochondrial fraction against detected genes and gives each cell a probability of being
compromised. CPU only.

Question types: any (supporting step).

Natural next steps (extensions): `mad_qc`, `scdblfinder`.

## Input contract

- raw_counts
- aligned_bam

## Output contract

- damaged_cell_flags

## When not to use

- DropletQC needs the BAM file (region tags or a gene annotation) or spliced and unspliced counts.
- DropletQC: run identify_damaged_cells after cell types are annotated; nuclear fraction and UMI count differ
  between cell types (vignette).
- DropletQC: identify_empty_drops can fail when the empty-droplet population is very small or absent (vignette).
- miQC can misclassify metabolically active cells with high mitochondrial content (registry: hepatocytes,
  cardiomyocytes).
- Populations with low nuclear fraction or flagged as damaged may be real biology; keep the flags as metadata
  (DropletQC vignette).

## Author decisions (these win)

- Author decision: QC filtering runs before normalization (BRA lint S2).

## Evidence

- Method paper: Muskovic W, Powell JE. DropletQC: improved identification of empty droplets and damaged cells in
  single-cell RNA-seq data. Genome Biology 2021. doi:10.1186/s13059-021-02547-0 (PMID 34857027). Crossref type
  journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://github.com/powellgenomicslab/DropletQC (HTTP 200 on 2026-12-02). Install:
  `devtools::install_github("powellgenomicslab/DropletQC", build_vignettes = TRUE)`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's own citation, kept as a lead
  only: Heumos et al. Nat Rev Genet 2023.
- Notes: Combined id: DropletQC and miQC. Second tool, miQC: paper doi:10.1371/journal.pcbi.1009290 (Hippen et
  al., PLOS Computational Biology 2021, PMID 34428202; the Bioconductor citation page names it); package URL
  https://bioconductor.org/packages/release/bioc/html/miQC.html (HTTP 200), install:
  BiocManager::install("miQC"); vignette at https://github.com/greenelab/miQC (vignettes/miQC.Rmd). No
  independent benchmark of either tool was opened, so benchmark.doi stays empty. Example parsed with R but not
  run (neither package is installed on the build machine).

## How to run

`example.R` in this folder: route A, `nuclear_fraction_tags`, `identify_empty_drops` and (as comments, after
annotation) `identify_damaged_cells`; route B, `addPerCellQC`, `mixtureModel`, `filterCells`. Both as their
vignettes show, on raw counts before normalization. Parsed with R but not run.

Code source: https://github.com/powellgenomicslab/DropletQC, retrieved 2026-12-02. Upstream licence: DropletQC:
MIT + file LICENSE (DESCRIPTION, version 0.0.0.9000). miQC: BSD_3_clause + file LICENSE (DESCRIPTION, version
1.7.1).

## How to cite

Muskovic W, Powell JE. DropletQC: improved identification of empty droplets and damaged cells in single-cell
RNA-seq data. Genome Biology 2021. doi:10.1186/s13059-021-02547-0
