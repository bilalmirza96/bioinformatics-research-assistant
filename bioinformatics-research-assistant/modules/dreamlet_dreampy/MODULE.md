# dreamlet (R) / dreampy (Python)

BRA module (own; code from https://github.com/DiseaseNeuroGenomics/dreamlet)

Stage: S07 Differential Expression & Compositional/Differential Abundance. Ecosystem: Hybrid. Evidence level:
peer_reviewed.

## What it answers

Tests differential expression between conditions per cell type on donor-level pseudobulk with precision-weighted
linear mixed models; use for repeated measures, paired donors or many batches.

Two tools under one id: dreamlet (R, Bioconductor) and dreampy (a Python port of dreamlet). Both sum raw counts
per sample and cell type, apply voom precision weights, and fit a linear or linear mixed model per gene with
empirical Bayes moderation.

Question types: differential_expression.

Extensions a researcher would run next: `decoupler`, `sccoda_sccomp`, `milo`.

## Input contract

- raw_counts
- cell_type_labels
- hierarchical_donor_design

## Output contract

- mixed_model_de_table

## When not to use

- Unnecessary for simple 2-group unpaired designs without random effects; exclude cell types with <3
  donors/group.
- A random effect needs repeated samples per level (for example two or more pseudobulk samples per donor); with
  one sample per donor use a fixed-effects formula.
- processAssays() drops samples with too few cells per cell type; read details() to see which samples and
  formula each cell type kept (dreamlet vignette).

## Author decisions (these win)

- Author decision (module batch brief 2026-12-02; BRA lint S9, L029): differential expression between conditions
  is tested at the donor level, by pseudobulk or a donor-level mixed model, never by a cell-level test across
  conditions.

## Evidence

- Method paper: Efficient differential expression analysis of large-scale single-cell transcriptomics data using
  Dreamlet. Nature Communications 2026. doi:10.1038/s41467-026-75680-8 (PMID 42778542). Crossref type
  journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://bioconductor.org/packages/release/bioc/html/dreamlet.html (HTTP 200 on 2026-12-02). Install:
  `BiocManager::install("dreamlet")`.
- Second tool, dreampy: preprint doi:10.64898/2026.03.21.713408 (Crossref type posted-content, opened
  2026-12-02; evidence level preprint for that tool). Package https://github.com/sbwells22/dreampy, MIT,
  installed from a git clone, Python 3.12 or newer. Its agreement with R dreamlet is the preprint's own
  validation.
- Independent benchmark: none recorded (`benchmark.doi` is empty).

## How to run

`example.R` in this folder follows the dreamlet vignette on the Kang 2018 PBMC data (8 donors, control and
interferon-beta): QC, `aggregateToPseudoBulk`, `processAssays`, `dreamlet`, `topTable`. The formula `~
StimStatus + (1 | ind)` adds the donor random effect because each donor has both conditions; the vignette itself
fits `~ StimStatus`. CPU only; the data come from ExperimentHub (download). For Python, the dreampy README Quick
start runs the same steps. Parsed with R, not run (dreamlet is not installed on the build machine).

Code source: https://github.com/DiseaseNeuroGenomics/dreamlet, retrieved 2026-12-02. Upstream licence:
Artistic-2.0 (dreamlet DESCRIPTION, version 1.9.3 on the devel branch).

## How to cite

- Hoffman GE, et al. Efficient differential expression analysis of large-scale single-cell transcriptomics data
  using Dreamlet. Nat Commun 2026;17:9597. doi:10.1038/s41467-026-75680-8
- dreampy (if used): Wells SB, Shahnawaz H, Jones JL. dreampy: Pseudobulk mixed-model differential expression
  for single-cell RNA-seq in Python. bioRxiv 2026. doi:10.64898/2026.03.21.713408 (preprint)
