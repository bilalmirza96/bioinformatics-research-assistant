# RCTD (spacexr)

BRA pointer module (code in pack skill bio-spatial-transcriptomics-spatial-deconvolution)

Stage: S14 Spatial Transcriptomics & Cross-Modal Tissue Architecture. Ecosystem: R. Evidence level: peer_reviewed.

## What it answers

Estimates the cell-type mix of each spot (Visium, Slide-seq) from a scRNA-seq reference, correcting for platform
effects; runs on CPU. Use when a GPU is not available or as a second deconvolution method.

RCTD (R package `spacexr`): fits each spot as a mixture of reference cell types with a platform-effect
correction; doublet, multi and full modes.

Question types: spatial_niche.

Natural next steps (extensions): `cell2location`, `squidpy`, `banksy_stagate_graphst`.

## Input contract

- Multi-cell spots (Visium, Slide-seq) with counts and coordinates.
- A scRNA-seq reference with counts and cell-type labels.
- Never raw 2 um Visium HD bins: aggregate (8 or 16 um) or segment into cells first (BRA lint S15).

## Output contract

- Cell-type weights per spot.

## When not to use

- Requires matched scRNA-seq reference.

## Author decisions (these win)

- BRA lint S15 (review 2026-11-29; restated in the 2026-12-02 build brief): spot deconvolution never runs on raw
  2 um Visium HD bins; aggregate bins (8 or 16 um) or segment them into cells first.
- Counts, not normalized values, in both the reference and the spatial data (the spacexr README works from
  counts matrices).

## Evidence

- Method paper: Cable DM, et al. Robust decomposition of cell type mixtures in spatial transcriptomics. Nature
  Biotechnology (published online 2021). doi:10.1038/s41587-021-00830-w (PMID 33603203). Crossref type
  journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://github.com/dmcable/spacexr (HTTP 200 on 2026-12-02). Install:
  `devtools::install_github("dmcable/spacexr", build_vignettes = FALSE)`.
- Independent benchmark: doi:10.1038/s41592-022-01480-9. Li et al., Nat Methods 2022: 16 integration methods on
  45 paired and 32 simulated datasets; Cell2location, SpatialDWLS and RCTD were the top performers for cell-type
  deconvolution of spots (abstract).
- Notes: Install command from the spacexr README. The Open Problems run time in the registry text was not
  checked.

## How to run

The code lives in the pack skill `bio-spatial-transcriptomics-spatial-deconvolution`. Invoke that skill; this
page adds only the metadata BRA needs to suggest the method. Design records a reason for every setting (D9). CPU
only.

## How to cite

Cable DM, et al. Nat Biotechnol 2021 (online). doi:10.1038/s41587-021-00830-w
