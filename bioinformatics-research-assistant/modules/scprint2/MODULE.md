# scPRINT-2

BRA module (own; code from not yet recorded)

Stage: S06 Cell Type Annotation & Foundation Model Representations. Ecosystem: Python. Evidence level: unverified.

## What it answers

Next-gen single-cell foundation model pre-trained on 350M cells across 16 organisms (Feb 2026); strong in expression denoising, embedding, cell-type prediction, and cross-species/modality transfer. MUST benchmark against scVI/PCA baseline.

Question types: cell_state_discovery, atlas_mapping.

## Input contract

- raw_counts

## Output contract

- fm_embeddings
- denoised_counts
- predicted_cell_types
- inferred_grn

## When not to use

- Never deploy zero-shot without comparing against HVG+PCA / scVI on target cohort; high GPU VRAM requirement.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Kalfon, Peyre & Cantini bioRxiv 2025.12.11.693702 (v3 Posted Feb 11, 2026, doi:10.64898/2025.12.11.693702).

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
