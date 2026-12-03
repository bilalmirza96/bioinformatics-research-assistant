# Geneformer (v1/v2)

BRA module (own; code from not yet recorded)

Stage: S06 Cell Type Annotation & Foundation Model Representations. Ecosystem: Python. Evidence level: unverified.

## What it answers

Rank-value-encoded transformer useful for fine-tuned network/dosage-sensitivity tasks when labeled training data is scarce.

Question types: cell_state_discovery, atlas_mapping.

## Input contract

- raw_counts

## Output contract

- fm_embeddings
- in_silico_perturbation_rank

## When not to use

- Zero-shot embeddings often fail to beat simple baselines (Kedzierska 2025); discards absolute count magnitudes.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Theodoris et al. Nature 2023;618:616-624; Kedzierska et al. Genome Biol 2025;26:101 (PMC12007350; zero-shot underperforms baselines); Xu et al. CellBench-LS bioRxiv 2026.04.01.714123 (Posted Apr 5, 2026).

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
