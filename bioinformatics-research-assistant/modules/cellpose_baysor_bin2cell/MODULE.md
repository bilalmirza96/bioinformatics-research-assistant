# Cellpose / Baysor / Bin2Cell

BRA pointer module (code in pack skill bio-spatial-transcriptomics-high-resolution-binning)

Stage: S14 Spatial Transcriptomics & Cross-Modal Tissue Architecture. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Turns images, transcripts or 2 um bins into cells: Cellpose segments nuclei or cells in images, Baysor segments
from transcript positions (Xenium, MERFISH, CosMx), Bin2cell groups Visium HD 2 um bins into cells. Run before
any cell-level spatial analysis.

Tools under this id:

- Cellpose: generalist deep-learning segmentation of nuclei or cells in H&E or fluorescence images.
- Baysor: segmentation from transcript positions (with or without a stain) for Xenium, MERFISH and CosMx.
- Bin2cell: joins Visium HD 2 um bins into cells from a nuclei segmentation and expands them.

Question types: spatial_niche.

Natural next steps (extensions): `squidpy`, `spatialdata`, `banksy_stagate_graphst`, `celltypist`.

## Input contract

- Tissue image (Cellpose), or transcript coordinates (Baysor), or the 2 um bin matrix with its image (Bin2cell).

## Output contract

- Cell masks or cell assignments, and a cell-by-gene matrix for downstream steps.

## When not to use

- Do not apply spot-deconvolution tools to raw 2um Visium HD bins before cell aggregation.

## Author decisions (these win)

- BRA lint S15 (review 2026-11-29; restated in the 2026-12-02 build brief): spot deconvolution never runs on raw
  2 um Visium HD bins; aggregate bins (8 or 16 um) or segment them into cells first.

## Evidence

- Method paper: Stringer C, et al. Cellpose: a generalist algorithm for cellular segmentation. Nature Methods
  (published online 2020). doi:10.1038/s41592-020-01018-x (PMID 33318659). Crossref type journal-article,
  checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/cellpose/ (HTTP 200 on 2026-12-02). Install: `python -m pip install
  cellpose`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's own citation, kept as a lead
  only: Petukhov et al. Nat Biotechnol 2022; Polanski et al. Bioinformatics 2024 (Bin2Cell).
- Notes: Combined id (three tools). paper is Cellpose. Baysor: doi:10.1038/s41587-021-01044-w (Petukhov et al.,
  Nat Biotechnol 2021, PMID 34650268), https://github.com/kharchenkolab/Baysor (Linux binary from releases, or
  Julia package). Bin2cell: doi:10.1093/bioinformatics/btae546 (Polanski et al., Bioinformatics 2024, PMID
  39250728), https://pypi.org/project/bin2cell/ (pip install bin2cell). All three DOIs are Crossref
  journal-article, opened 2026-12-02. The pack skill bio-spatial-transcriptomics-high-resolution-binning
  mentions Cellpose and bin2cell but not Baysor (grep 2026-12-02). Cellpose runs faster on a GPU and downloads
  model weights on first use.

## How to run

The code lives in the pack skill `bio-spatial-transcriptomics-high-resolution-binning`. Invoke that skill; this
page adds only the metadata BRA needs to suggest the method. Design records a reason for every setting (D9). The
pack skill covers Cellpose and bin2cell; it does not mention Baysor, which is run as its documentation shows
(report as a pack gap, R7). Cellpose is faster on a GPU and downloads model weights on first use.

## How to cite

Stringer C, et al. Nat Methods 2020 (online). doi:10.1038/s41592-020-01018-x (Cellpose). Petukhov V, et al. Nat
Biotechnol 2021 (online). doi:10.1038/s41587-021-01044-w (Baysor). Polanski K, et al. Bioinformatics 2024.
doi:10.1093/bioinformatics/btae546 (Bin2cell).
