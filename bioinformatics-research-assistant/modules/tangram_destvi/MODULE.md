# Tangram / DestVI

BRA module (own; code from https://github.com/broadinstitute/Tangram)

Stage: S14 Spatial Transcriptomics & Cross-Modal Tissue Architecture. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Tangram maps single cells or cell clusters onto spatial spots to project genes and cell types into space; DestVI
estimates cell-type proportions per spot and continuous within-type states. Use with a matched scRNA-seq
reference.

Tools under this id:

- Tangram (`tangram-sc`): learns a cell-by-spot mapping by matching expression of shared training genes;
  projects cell types and unmeasured genes into space. Cell mode or faster cluster mode.
- DestVI (scvi-tools): a conditional VAE on the reference (CondSCVI) plus a spot model; returns cell-type
  proportions per spot and a continuous state (gamma) per cell type per spot.

Question types: spatial_niche.

Natural next steps (extensions): `cell2location`, `rctd`, `squidpy`.

## Input contract

- Multi-cell spots (Visium, Slide-seq) with raw counts and coordinates in `obsm["spatial"]`.
- A scRNA-seq reference from the same tissue type with raw counts and cell-type labels.
- Never raw 2 um Visium HD bins: aggregate (8 or 16 um) or segment into cells first (BRA lint S15). The example
  refuses any other unit.

## Output contract

- Tangram: mapping matrix, projected cell-type scores per spot (`obsm["tangram_ct_pred"]`), projected genes and
  a per-gene score against measured expression.
- DestVI: proportions per spot and gamma per cell type per spot.

## When not to use

- Never on raw 2 um Visium HD bins: aggregate to 8 or 16 um bins or segment into cells first (BRA lint S15).
- Needs a scRNA-seq reference from the same tissue type that shares genes with the spatial data.
- Tangram can overfit noisy training genes; choose marker genes (README: about 1,000 unique markers) and check
  held-out genes.
- DestVI assumes one state per cell type per spot and needs raw counts; it is compute-heavy and the tutorial
  warns against few epochs (stLVM max_epochs below 1000).
- Tangram returns mapping probabilities, not counts of cells; deconvolving to single cells needs segmentation
  (README FAQ).

## Author decisions (these win)

- BRA lint S15 (review 2026-11-29; restated in the 2026-12-02 build brief): spot deconvolution never runs on raw
  2 um Visium HD bins; aggregate bins (8 or 16 um) or segment them into cells first.
- Author decision 2026-12-02 (brief; scvi-tools docs): scVI-family models take raw counts (layer="counts").
  Enforced by BRA lint S8.
- Author decision (research-protocol.md; BRA lint S2): QC filtering runs before normalization.

## Evidence

- Method paper: Biancalani T, et al. Deep learning and alignment of spatially resolved single-cell
  transcriptomes with Tangram. Nature Methods 2021. doi:10.1038/s41592-021-01264-7 (PMID 34711971). Crossref
  type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/tangram-sc/ (HTTP 200 on 2026-12-02). Install: `pip install tangram-sc`.
- Independent benchmark: doi:10.1038/s41467-023-37168-7. Li H et al., Nat Commun 2023: 18 deconvolution methods
  on 50 real and simulated datasets; CARD, Cell2location and Tangram performed best (abstract). DestVI's rank
  was not read from the full text.
- Notes: Combined id (two tools). paper is Tangram. DestVI: doi:10.1038/s41587-022-01272-8 (Lopez et al., Nat
  Biotechnol 2022, PMID 35449415; Crossref journal-article, opened 2026-12-02); package
  https://pypi.org/project/scvi-tools/ (pip install -U scvi-tools); code source
  https://github.com/scverse/scvi-tutorials/blob/main/spatial/DestVI_tutorial.ipynb. Li B et al., Nat Methods
  2022 (doi:10.1038/s41592-022-01480-9) also found Tangram among the best for predicting spatial transcript
  distribution. Tangram cell mode and DestVI want a GPU; Tangram cluster mode runs on a laptop (README FAQ).
  Example parsed with Python but not run. The Open Problems run times in the registry text were not checked.

## How to run

`example.py` in this folder: Part A follows the Tangram README (cell-level and cluster-level mapping) and its
squidpy tutorial; Part B follows the scvi-tools DestVI tutorial. Seed 42. GPU: recommended for Tangram cell mode
and DestVI; Tangram cluster mode runs on a laptop (README FAQ). Model download: none. Second code source for
DestVI: https://github.com/scverse/scvi-tutorials/blob/main/spatial/DestVI_tutorial.ipynb (BSD-3-Clause). The
example was parsed with Python and passes `bra_gate.py lint`; it was not run. Code source:
https://github.com/broadinstitute/Tangram, retrieved 2026-12-02. Upstream licence: BSD-3-Clause (Tangram
LICENSE.md). DestVI part: scvi-tools tutorial, BSD-3-Clause (scverse/scvi-tutorials LICENSE).

## How to cite

Biancalani T, Scalia G, et al. Nat Methods 2021;18:1352-1362. doi:10.1038/s41592-021-01264-7 (Tangram). Lopez R,
et al. Nat Biotechnol 2022. doi:10.1038/s41587-022-01272-8 (DestVI).
