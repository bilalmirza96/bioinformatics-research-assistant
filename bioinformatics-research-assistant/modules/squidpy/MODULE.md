# Squidpy

BRA pointer module (code in pack skill bio-spatial-transcriptomics-spatial-statistics)

Stage: S14 Spatial Transcriptomics & Cross-Modal Tissue Architecture. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Builds spatial neighbour graphs and computes spatial statistics: spatially variable genes (Moran's I, Geary's
C), neighbourhood enrichment, co-occurrence, ligand-receptor permutation tests. Use for the first spatial
description of any dataset.

Squidpy: spatial graphs and statistics on AnnData or SpatialData, plus image features.

Question types: spatial_niche.

Natural next steps (extensions): `banksy_stagate_graphst`, `liana_plus`, `commot`, `spatialdata`.

## Input contract

- AnnData or SpatialData with coordinates in `obsm["spatial"]`; cell-type labels for neighbourhood statistics.

## Output contract

- Spatial neighbour graph, Moran's I or Geary's C per gene, neighbourhood enrichment, co-occurrence,
  ligand-receptor scores.

## When not to use

- Neighborhood enrichment p-values inflate if cell-type abundance gradients are not controlled.

## Author decisions (these win)

- Author decision (L032; BRA lint S3): every batch of p-values from spatial tests is BH-adjusted.
- Unit of analysis (L029, D3): statistics computed on cells of one slide describe that slide; comparisons
  between conditions are made across patients or slides.

## Evidence

- Method paper: Palla G, et al. Squidpy: a scalable framework for spatial omics analysis. Nature Methods 2022.
  doi:10.1038/s41592-021-01358-2 (PMID 35102346). Crossref type journal-article, checked 2026-12-02 by
  `tools/verify_evidence.py`.
- Package: https://pypi.org/project/squidpy/ (HTTP 200 on 2026-12-02). Install: `pip install squidpy`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's own citation, kept as a lead
  only: Palla et al. Nat Methods 2022; sc-best-practices 2026.
- Notes: Install command from the Squidpy README. No independent benchmark recorded.

## How to run

The code lives in the pack skill `bio-spatial-transcriptomics-spatial-statistics`. Invoke that skill; this page
adds only the metadata BRA needs to suggest the method. Design records a reason for every setting (D9). CPU
only. Permutation-based functions take a seed; set it to 42.

## How to cite

Palla G, Spitzer H, et al. Nat Methods 2022. doi:10.1038/s41592-021-01358-2
