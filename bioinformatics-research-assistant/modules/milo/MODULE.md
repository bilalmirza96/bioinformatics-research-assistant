# Milo (miloR / milopy)

BRA pointer module (code in pack skill bio-single-cell-differential-abundance)

Stage: S07 Differential Expression & Compositional/Differential Abundance. Ecosystem: Hybrid. Evidence level:
peer_reviewed.

## What it answers

Tests differential abundance between conditions on overlapping kNN-graph neighbourhoods with sample-level counts
and spatial FDR; use when state shifts do not follow cluster borders.

Question types: composition_change.

Extensions a researcher would run next: `sccoda_sccomp`, `pseudobulk_deseq2_edger`.

## Input contract

- knn_graph
- donor_id_replicates>=3

## Output contract

- da_neighborhoods

## When not to use

- Requires >=3 biological replicates per condition; sensitive to under-integrated batch effects in the kNN
  graph.

## Author decisions (these win)

- None recorded for this module.

## Evidence

- Method paper: Differential abundance testing on single-cell data using k-nearest neighbor graphs. Nature
  Biotechnology 2021. doi:10.1038/s41587-021-01033-z (PMID 34594043). Crossref type journal-article, checked
  2026-12-02 by `tools/verify_evidence.py`.
- Package: https://bioconductor.org/packages/release/bioc/html/miloR.html (HTTP 200 on 2026-12-02). Install:
  `BiocManager::install("miloR")`.
- Independent benchmark: none recorded (`benchmark.doi` is empty); the registry's citations are leads only.

## How to run

The code lives in the pack skill `bio-single-cell-differential-abundance` (it covers Milo, scCODA, sccomp and
propeller). Invoke that skill; this page adds only the metadata BRA needs to suggest the method. Counts per
neighbourhood are made per sample, so the test unit is the sample (donor), not the cell. Design records a reason
for every setting (D9), for example `k`, `d` and `prop`.

## How to cite

- Dann E, Henderson NC, Teichmann SA, Morgan MD, Marioni JC. Differential abundance testing on single-cell data
  using k-nearest neighbor graphs. Nat Biotechnol 2022;40:245-253. doi:10.1038/s41587-021-01033-z
