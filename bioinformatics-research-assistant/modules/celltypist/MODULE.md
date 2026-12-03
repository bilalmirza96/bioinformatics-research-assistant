# CellTypist

BRA pointer module (code in pack skill bio-single-cell-cell-annotation)

Stage: S06 Cell Type Annotation & Foundation Model Representations. Ecosystem: Python. Evidence level:
peer_reviewed.

## What it answers

Assigns cell-type labels with pretrained logistic-regression models (immune and tissue models), with optional
majority voting over clusters. It is fast, runs on a CPU, and serves as a first-pass annotation and as a baseline
for heavier methods.

Question types: cell_state_discovery, atlas_mapping.

Natural next steps (extensions): `popv`, `azimuth_singler`, `infercnv`, `milo`, `sccoda_sccomp`,
`pseudobulk_deseq2_edger`.

## Input contract

- Log-normalized expression (log1p of counts normalized to 10,000 per cell, as the CellTypist README asks).
- A CellTypist model that matches the tissue.
- QC and doublet removal already done.

## Output contract

- Predicted label per cell, with a probability; majority-voted label per cluster when asked.

## When not to use

- Malignant tumor cells lacking a matching reference model (annotate malignant cells via CNV + epithelial markers,
  not CellTypist alone).

## Author decisions (these win)

- BRA rule S2 (research protocol minimum): QC filtering and doublet calls come before any normalization.
- Between-condition differential expression on the resulting labels or embeddings uses pseudobulk or donor-level
  mixed models (L029, BRA lint S9), never cells as replicates.

## Evidence

- Method paper: Dominguez Conde C, Xu C, Jarvis LB, et al. Cross-tissue immune cell analysis reveals tissue-specific
  features in humans. Science 2022;376(6594):eabl5197. doi:10.1126/science.abl5197 (PMID 35549406). Crossref type
  journal-article, checked 2026-12-02 by `tools/verify_evidence.py`. This is the paper the CellTypist README cites.
- Package: https://pypi.org/project/celltypist/ (`pip install celltypist`; HTTP 200 on 2026-12-02).
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's lead (Open Problems label
  projection) was not opened.

## How to run

The code lives in the pack skill `bio-single-cell-cell-annotation`. Invoke that skill; this page adds only the
metadata BRA needs to suggest the method. Design records a reason for the model chosen and for majority voting (D9).

## How to cite

Dominguez Conde C, et al. Science 2022;376(6594):eabl5197. doi:10.1126/science.abl5197
