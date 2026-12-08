# Seurat v5 RPCA / Bridge Integration

BRA pointer module (code in pack skill bio-single-cell-batch-integration)

Stage: S05 Batch Correction, Atlas Integration & Query-to-Reference Mapping. Ecosystem: R. Evidence level: peer_reviewed.

## What it answers

Seurat v5 integration in R; the registry gives reciprocal PCA (RPCA) anchors as the scalable default that
over-corrects less than CCA, and bridge integration maps across modalities through a multi-omic bridge dataset.

Question types: atlas_mapping.

Natural next steps (extensions, not answers): `scib_metrics`, `azimuth_singler`.

## Input contract

- log1p_matrix
- batch_key

## Output contract

- integrated_latent_space

## When not to use

- The registry advises against Seurat CCA on large or heterogeneous cancer cohorts (slow, can over-mix distinct
  tumour states); that advice was not checked against a source.

## Author decisions (these win)

- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.
- Author decision (research-protocol.md; restated in the module batch brief 2026-12-02; BRA lint S2): QC
  filtering runs before normalization.

## Evidence

- Method paper: Hao Y, Stuart T, Kowalski MH, et al. Dictionary learning for integrative, multimodal and
  scalable single-cell analysis. Nature Biotechnology 2024 (online 2023). doi:10.1038/s41587-023-01767-y (PMID
  37231261). Crossref type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://cran.r-project.org/package=Seurat (HTTP 200 on 2026-12-02). Install:
  `install.packages("Seurat")`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's citation is a lead only: Hao
  et al. Nat Biotechnol 2024; scIB.
- Notes: The abstract of the paper (PubMed 37231261, read 2026-12-02) describes bridge integration, sketching
  and Seurat version 5; it does not name RPCA, so the RPCA-versus-CCA statement is the registry's and was not
  checked against a source. Crossref dates the paper 2023-05-25 (online); the issue is Nat Biotechnol
  42(2):293-304, 2024. No independent benchmark of RPCA was opened: Tran et al. 2020
  (doi:10.1186/s13059-019-1850-9, opened) recommends Seurat 3, which is the CCA anchor method, not RPCA, so
  benchmark is left empty.

## How to run

The code lives in the pack skill `bio-single-cell-batch-integration`. Invoke that skill; this page adds only the
metadata BRA needs to suggest the method. It covers Seurat v5 integration, including RPCA. Use `set.seed(42)`.
Design records a reason for every setting (D9).

## How to cite

Hao Y, Stuart T, Kowalski MH, et al. Nature Biotechnology 2024;42(2):293-304. doi:10.1038/s41587-023-01767-y
