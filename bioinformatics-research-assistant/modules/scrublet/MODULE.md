# Scrublet

BRA pointer module (code in pack skill bio-single-cell-doublet-detection)

Stage: S02 Quality Control, Ambient RNA Removal & Doublet Detection. Ecosystem: Python. Evidence level:
peer_reviewed.

## What it answers

Scrublet simulates doublets from the observed cells and scores each cell by the density of simulated doublets
among its neighbours. It is Python-native and also ships in Scanpy as `scanpy.pp.scrublet`. In BRA it runs
before SoupX or DecontX.

Question types: any (supporting step).

Natural next steps (extensions): `soupx`, `decontx`.

## Input contract

- raw_counts

## Output contract

- doublet_calls

## When not to use

- The doublet-score threshold may need manual setting; check the score histogram.
- Run per capture, on raw uncorrected counts, before SoupX or DecontX.
- The registry says scDblFinder is more accurate (lead, not checked here).

## Author decisions (these win)

- Author decision 2026-11-29 (restated 2026-12-02, A2): doublet detection runs before SoupX or DecontX;
  CellBender may run first on the raw droplet matrix. Enforced by BRA lint S16. This overrides the pack order
  and any registry text that calls the order an open conflict.

## Evidence

- Method paper: Wolock SL, Lopez R, Klein AM. Scrublet: Computational Identification of Cell Doublets in
  Single-Cell Transcriptomic Data. Cell Systems 2019. doi:10.1016/j.cels.2018.11.005 (PMID 30954476). Crossref
  type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/scrublet/ (HTTP 200 on 2026-12-02). Install: `pip install scrublet`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's own citation, kept as a lead
  only: Germain et al. 2022; Oct 2026 bioRxiv.
- Notes: Paper is the Cell Systems paper the Scrublet README points to (Wolock, Lopez and Klein 2019). Scanpy
  also ships the method as scanpy.pp.scrublet. Benchmark lead not confirmed: Xi and Li, Cell Systems 2021
  (doi:10.1016/j.cels.2020.11.008) benchmarked nine doublet detectors, but its abstract does not list them and
  the full text could not be opened, so benchmark.doi stays empty.

## How to run

The code lives in the pack skill `bio-single-cell-doublet-detection`. Invoke that skill; this page adds only the
metadata BRA needs to suggest the method. Design records a reason for every setting (D9), for example the
expected doublet rate and the score threshold.

## How to cite

Wolock SL, Lopez R, Klein AM. Scrublet: Computational Identification of Cell Doublets in Single-Cell
Transcriptomic Data. Cell Systems 2019. doi:10.1016/j.cels.2018.11.005
