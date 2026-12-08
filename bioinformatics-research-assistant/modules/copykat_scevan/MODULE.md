# CopyKAT / SCEVAN

BRA pointer module (code in pack skill bio-single-cell-cnv-inference)

Stage: S11 Cancer Genomics: CNV, Somatic Mutations & Clonal Lineage. Ecosystem: R. Evidence level: peer_reviewed.

## What it answers

Calls aneuploid (tumour) versus diploid (normal) cells and subclones from a count matrix when no normal
reference cells and no BAM files are at hand (CopyKAT; SCEVAN does the same with a variational segmentation).

Question types: clonal_cnv.

Natural next steps (extensions, not answers): `numbat`, `infercnv`, `scomatic`.

## Tools in this module

- **CopyKAT** (primary): Bayesian segmentation of expression along the genome; finds diploid cells in the data
  itself and calls aneuploid cells and subclones. R, GPL-2, https://github.com/navinlabcode/copykat.
- **SCEVAN**: variational segmentation that classifies malignant and normal cells and finds subclones. R, GPL-2,
  https://github.com/AntonioDeFalco/SCEVAN. Paper: De Falco et al., Nature Communications 2023,
  doi:10.1038/s41467-023-36790-9 (Crossref journal-article, opened 2026-12-02).

## Input contract

- raw_counts

## Output contract

- aneuploid_diploid_calls
- subclonal_cnv

## When not to use

- Misses copy-neutral or near-diploid tumours (for example some haematologic or MSI-high tumours); always check
  calls against lineage markers.
- Expression-only CNV calls are inferred, not measured; confirm key events with DNA data when it exists.
- Results depend on dataset size, the CNV load and the reference chosen (Schmid 2025).

## Author decisions (these win)

- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.
- Author decision (module batch brief 2026-12-02; BRA lint S2): QC filtering runs before normalization.

## Evidence

- Method paper (CopyKAT): Gao R, et al. Delineating copy number and clonal substructure in human tumors from
  single-cell transcriptomes. Nature Biotechnology 2021. doi:10.1038/s41587-020-00795-2 (PMID 33462507).
  Crossref type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Packages: both repository pages returned HTTP 200 on 2026-12-02. Install:
  `devtools::install_github("navinlabcode/copykat")`; for SCEVAN `devtools::install_github("miccec/yaGST")` then
  `devtools::install_github("AntonioDeFalco/SCEVAN")`.
- Independent benchmark: Schmid KT, et al. Benchmarking scRNA-seq copy number variation callers. Nature
  Communications 2025;16:8777. doi:10.1038/s41467-025-62359-9. Six callers (InferCNV, copyKat, SCEVAN,
  CONICSmat, CaSpER, Numbat) on 21 datasets with ground-truth CNVs: performance depended on dataset size, the
  number and type of CNVs and the reference chosen; callers that use allelic information were more robust on
  large droplet datasets but slower.

## How to run

The code lives in the pack skill `bio-single-cell-cnv-inference` (inferCNV, copyKAT, Numbat, SCEVAN). Invoke
that skill; this page adds only the metadata BRA needs to suggest the methods. CPU only. Input is the raw count
matrix of QC-passed cells. A malignant call is checked against lineage markers before it is used to split the
data.

## How to cite

Gao R, et al. Nature Biotechnology 2021. doi:10.1038/s41587-020-00795-2. For SCEVAN: De Falco A, et al. Nature
Communications 2023. doi:10.1038/s41467-023-36790-9
