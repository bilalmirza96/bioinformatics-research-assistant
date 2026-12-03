# TranscriptFormer (CZI)

BRA module (own; code from not yet recorded)

Stage: S06 Cell Type Annotation & Foundation Model Representations. Ecosystem: Python. Evidence level: unverified.

## What it answers

CZI generative cross-species foundation model trained on 112M cells across 12 species (1.5B years evolution, Apr 2025) for cross-species transfer and generative modeling.

Question types: cell_state_discovery, atlas_mapping.

## Input contract

- raw_counts

## Output contract

- fm_embeddings
- generative_expression

## When not to use

- Requires GPU; always validate zero-shot embeddings against simple baselines (Kedzierska 2025).

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: CZI / bioRxiv Apr 2025.

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
