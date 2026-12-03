# Seurat v5 WNN (Weighted Nearest Neighbors)

BRA pointer module (code in pack skill bio-single-cell-multimodal-integration)

Stage: S13 Single-Cell Multi-Omics (ATAC, CITE-seq, TCR/BCR, Long-Read). Ecosystem: R. Evidence level: peer_reviewed.

## What it answers

Builds one neighbour graph from two modalities measured in the same cells (CITE-seq or 10x Multiome), weighting
each modality per cell; use for joint clustering and UMAP in R.

Seurat weighted nearest neighbours (`FindMultiModalNeighbors`): a per-cell weight for each modality, then one
joint graph.

Question types: multiomic_regulation.

Natural next steps (extensions): `totalvi`, `azimuth_singler`, `leiden`.

## Input contract

- Two modalities measured in the same cells, each with its own reduction (for example PCA on RNA, PCA on ADT or
  LSI on ATAC).
- QC and normalization of each modality done first, in that order.

## Output contract

- Joint WNN graph, modality weights per cell, joint clusters and UMAP.

## When not to use

- Requires paired modalities measured in the same cells; does not natively integrate unpaired batches without
  upstream alignment.

## Author decisions (these win)

- Author decision (research-protocol.md; BRA lint S2): QC filtering runs before normalization.

## Evidence

- Method paper: Hao Y, et al. Integrated analysis of multimodal single-cell data. Cell 2021.
  doi:10.1016/j.cell.2021.04.048 (PMID 34062119). Crossref type journal-article, checked 2026-12-02 by
  `tools/verify_evidence.py`.
- Package: https://cran.r-project.org/package=Seurat (HTTP 200 on 2026-12-02). Install:
  `install.packages('Seurat')`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's own citation, kept as a lead
  only: Hao et al. Cell 2021; Heumos et al. 2023.
- Notes: WNN is FindMultiModalNeighbors in Seurat (Hao et al. 2021). Lead only: Liu et al., Nat Methods 2025,
  doi:10.1038/s41592-025-02856-3; its abstract names no ranking.

## How to run

The code lives in the pack skill `bio-single-cell-multimodal-integration`. Invoke that skill; this page adds
only the metadata BRA needs to suggest the method. Design records a reason for every setting (D9). CPU only.
`set.seed(42)` before clustering and UMAP.

## How to cite

Hao Y, Hao S, et al. Cell 2021. doi:10.1016/j.cell.2021.04.048
