# cell2location

BRA pointer module (code in pack skill bio-spatial-transcriptomics-spatial-deconvolution)

Stage: S14 Spatial Transcriptomics & Cross-Modal Tissue Architecture. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Estimates how many cells of each reference cell type sit in each multi-cell spot (Visium, Slide-seq) with a
Bayesian model; use to map fine cell types into tissue when a matched scRNA-seq reference exists.

cell2location: Bayesian model that estimates the abundance of each reference cell type in each spot.

Question types: spatial_niche.

Natural next steps (extensions): `squidpy`, `banksy_stagate_graphst`, `liana_plus`, `commot`.

## Input contract

- Multi-cell spots (Visium, Slide-seq) with unnormalized counts.
- A scRNA-seq reference from the same tissue type with unnormalized counts and cell-type labels.
- Never raw 2 um Visium HD bins: aggregate (8 or 16 um) or segment into cells first (BRA lint S15).

## Output contract

- Cell-type abundance per spot with posterior uncertainty.

## When not to use

- Slow (~4.8h GPU on large benchmarks per Open Problems); unnecessary for single-cell-resolution imaging
  platforms (Xenium/MERFISH/CosMx) or bin-segmented Visium HD.

## Author decisions (these win)

- BRA lint S15 (review 2026-11-29; restated in the 2026-12-02 build brief): spot deconvolution never runs on raw
  2 um Visium HD bins; aggregate bins (8 or 16 um) or segment them into cells first.
- Count model: give it unnormalized counts in both the reference and the spatial data (the README describes
  decomposing multi-cell RNA count matrices; same rule as scVI-family models).

## Evidence

- Method paper: Kleshchevnikov V, et al. Cell2location maps fine-grained cell types in spatial transcriptomics.
  Nature Biotechnology 2022. doi:10.1038/s41587-021-01139-4 (PMID 35027729). Crossref type journal-article,
  checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/cell2location/ (HTTP 200 on 2026-12-02). Install: `pip install
  cell2location[tutorials]`.
- Independent benchmark: doi:10.1038/s41592-022-01480-9. Li et al., Nat Methods 2022: 16 integration methods on
  45 paired and 32 simulated datasets; Cell2location, SpatialDWLS and RCTD were the top performers for cell-type
  deconvolution of spots (abstract).
- Notes: Install command from the cell2location README (conda environment, python 3.10). GPU needed for
  practical run times. Second benchmark opened: Li H et al., Nat Commun 2023, doi:10.1038/s41467-023-37168-7 (18
  methods, 50 datasets; CARD, Cell2location and Tangram best). The registry gave a tutorial notebook as
  package.url; replaced by the PyPI page. The Open Problems figures in the registry text were not checked.

## How to run

The code lives in the pack skill `bio-spatial-transcriptomics-spatial-deconvolution`. Invoke that skill; this
page adds only the metadata BRA needs to suggest the method. Design records a reason for every setting (D9). GPU
needed for practical run times.

## How to cite

Kleshchevnikov V, et al. Nat Biotechnol 2022. doi:10.1038/s41587-021-01139-4
