# scGPT

BRA module (own; code from not yet recorded)

Stage: S06 Cell Type Annotation & Foundation Model Representations. Ecosystem: Python. Evidence level: unverified.

## What it answers

Generative pre-trained transformer (33M cells) useful when fine-tuned for specific annotation or multi-omic tasks.

Question types: cell_state_discovery, atlas_mapping.

## Input contract

- raw_counts

## Output contract

- fm_embeddings
- predicted_cell_types

## When not to use

- Independent benchmarks (Kedzierska Genome Biol 2025; sc-best-practices 2026) show zero-shot scGPT often underperforms scVI/Harmony/PCA; fine-tuning and baseline checks required.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Cui et al. Nat Methods 2024;21(8):1470-1480; Kedzierska et al. Genome Biol 2025;26:101 (PMC12007350; zero-shot often underperforms HVG/scVI); Xu et al. CellBench-LS bioRxiv 2026.04.01.714123 (Posted Apr 5, 2026).

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
