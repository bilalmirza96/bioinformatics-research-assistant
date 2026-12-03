# Cell2Sentence-Scale (C2S-Scale 27B)

BRA module (own; code from not yet recorded)

Stage: S06 Cell Type Annotation & Foundation Model Representations. Ecosystem: Python. Evidence level: unverified.

## What it answers

27B-parameter LLM unifying rank-ordered cell sentences with biomedical text/RL fine-tuning (Yale/Google 2025-2026); experimentally validated dual-context virtual screen (silmitasertib/CX-4945).

Question types: cell_state_discovery, atlas_mapping.

## Input contract

- raw_counts
- text_metadata

## Output contract

- natural_language_reasoning
- perturbation_predictions

## When not to use

- Heavy multi-GPU inference/fine-tuning cost; requires experimental or baseline validation for novel claims.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Rizvi et al. bioRxiv 2025/2026 (PMC12632461).

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
