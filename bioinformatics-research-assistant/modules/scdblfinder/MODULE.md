# scDblFinder

BRA pointer module (code in pack skill bio-single-cell-doublet-detection)

Stage: S02 Quality Control, Ambient RNA Removal & Doublet Detection. Ecosystem: R. Evidence level: peer_reviewed.

## What it answers

Calls doublets per capture on raw counts. The registry cites it as a top-ranked general doublet detector. In BRA
it runs before SoupX or DecontX.

Question types: any (supporting step).

## Input contract

- raw_counts (uncorrected), with the capture of each cell known

## Output contract

- doublet_calls (score and class per cell)

## When not to use

- Never run pooled across multiple batches/lanes simultaneously; run per capture lane (the `samples` argument).

## Author decisions (these win)

- Author decision 2026-11-29 (restated 2026-12-02, A2): doublet detection runs before SoupX or DecontX;
  CellBender may run first on the raw droplet matrix. Enforced by BRA lint S16. This overrides the pack order
  and any registry text that calls the order an open conflict.

## Evidence

- Method paper: Germain P-L, Lun A, Garcia Meixide C, Macnair W, Robinson MD. Doublet identification in
  single-cell sequencing data using scDblFinder. F1000Research, version 2 (2022).
  doi:10.12688/f1000research.73600.2 (PMID 35814628). Crossref type journal-article, checked 2026-12-02 by
  `tools/verify_evidence.py`. Crossref records version 2 as the new version of
  doi:10.12688/f1000research.73600.1 (2021). F1000Research publishes first and reviews after publication.
- Package: https://bioconductor.org/packages/release/bioc/html/scDblFinder.html (HTTP 200 on 2026-12-02).
- Independent benchmark: none recorded yet (`benchmark.doi` is empty); the registry's citations are leads only.

## How to run

The code lives in the pack skill `bio-single-cell-doublet-detection`. Invoke that skill; this page adds only the
metadata BRA needs to suggest the method. Design records a reason for every setting (D9), for example `dbr.sd`
and `samples`.

## How to cite

Germain P-L, et al. F1000Research 2022;10:979 (version 2). doi:10.12688/f1000research.73600.2
