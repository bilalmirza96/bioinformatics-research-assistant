# GPTCelltype / LLM Marker Annotation

BRA module (own; code from not yet recorded)

Stage: S06 Cell Type Annotation & Foundation Model Representations. Ecosystem: Hybrid. Evidence level: unverified.

## What it answers

Rapid hypothesis-generating annotation from top marker genes for non-canonical tissues.

Question types: cell_state_discovery, atlas_mapping.

## Input contract

- cluster_marker_genes
- tissue_context

## Output contract

- draft_cell_type_labels

## When not to use

- NEVER use as sole final annotation without canonical marker verification and ontology grounding (hallucination risk on rare/tumor states).

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Hou & Ji Nat Methods 2024.

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
