# scFoundation

BRA module (own; code from not yet recorded)

Stage: S06 Cell Type Annotation & Foundation Model Representations. Ecosystem: Python. Evidence level: unverified.

## What it answers

100M-parameter asymmetric encoder-decoder foundation model for read-depth-enhanced embeddings and few-shot fine-tuning.

Question types: cell_state_discovery, atlas_mapping.

## Input contract

- raw_counts

## Output contract

- fm_embeddings

## When not to use

- Dataset-sensitive in low-supervision benchmarks (CellBench-LS 2026); validate against HVG+PCA/scVI baseline (DAG_04).

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Hao, Gong, Zeng, Liu, Guo, Cheng, Wang, Ma, Zhang & Song, Nat Methods 2024;21(8):1481-1491; Xu et al. CellBench-LS bioRxiv 2026.04.01.714123 (Posted Apr 5, 2026).

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
