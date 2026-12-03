# DoubletFinder

BRA pointer module (code in pack skill bio-single-cell-doublet-detection)

Stage: S02 Quality Control, Ambient RNA Removal & Doublet Detection. Ecosystem: R. Evidence level:
peer_reviewed.

## What it answers

DoubletFinder works on a Seurat object. It adds artificial doublets, and scores each cell by the share of
artificial doublets among its neighbours (pANN). It needs a pK sweep and an expected doublet rate per capture.
In BRA it runs before SoupX or DecontX.

Question types: any (supporting step).

Natural next steps (extensions): `soupx`, `decontx`.

## Input contract

- raw_counts

## Output contract

- doublet_calls

## When not to use

- Needs a pK parameter sweep and an expected doublet rate for each capture.
- Run per capture, on raw uncorrected counts, before SoupX or DecontX.
- The registry says scDblFinder is faster and more accurate (lead from the scDblFinder paper, not an independent
  benchmark).

## Author decisions (these win)

- Author decision 2026-11-29 (restated 2026-12-02, A2): doublet detection runs before SoupX or DecontX;
  CellBender may run first on the raw droplet matrix. Enforced by BRA lint S16. This overrides the pack order
  and any registry text that calls the order an open conflict.

## Evidence

- Method paper: McGinnis CS, Murrow LM, Gartner ZJ. DoubletFinder: Doublet Detection in Single-Cell RNA
  Sequencing Data Using Artificial Nearest Neighbors. Cell Systems 2019. doi:10.1016/j.cels.2019.03.003 (PMID
  30954475). Crossref type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://github.com/chris-mcginnis-ucsf/DoubletFinder (HTTP 200 on 2026-12-02). Install:
  `remotes::install_github('chris-mcginnis-ucsf/DoubletFinder', force = TRUE)`.
- Independent benchmark: doi:10.1016/j.cels.2020.11.008. Xi and Li, Cell Systems 2021 benchmarked nine doublet
  detectors on 16 real and 112 synthetic datasets: DoubletFinder had the best detection accuracy overall and
  cxds the highest computational efficiency.
- Notes: Paper: McGinnis, Murrow and Gartner, Cell Systems 2019 (Crossref record opened). The independent
  benchmark (Xi and Li 2021) ranks DoubletFinder first for detection accuracy; it predates scDblFinder.

## How to run

The code lives in the pack skill `bio-single-cell-doublet-detection`. Invoke that skill; this page adds only the
metadata BRA needs to suggest the method. Design records a reason for every setting (D9), for example pK and the
expected doublet rate.

## How to cite

McGinnis CS, Murrow LM, Gartner ZJ. DoubletFinder: Doublet Detection in Single-Cell RNA Sequencing Data Using
Artificial Nearest Neighbors. Cell Systems 2019. doi:10.1016/j.cels.2019.03.003
