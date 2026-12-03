# UCE (Universal Cell Embeddings)

BRA module (own; code from not yet recorded)

Stage: S06 Cell Type Annotation & Foundation Model Representations. Ecosystem: Python. Evidence level: unverified.

## What it answers

Zero-shot cross-species cell representation using ESM2 protein embeddings to align genes across organisms.

Question types: cell_state_discovery, atlas_mapping.

## Input contract

- raw_counts

## Output contract

- fm_embeddings

## When not to use

- Must pass baseline comparison against HVG+PCA/scVI on target cohort (DAG_04).

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Rosen, Roohani, Agarwal, Samotorcan, Tabula Sapiens Consortium, Quake & Leskovec, bioRxiv 2023.11.28.568918 (doi:10.1101/2023.11.28.568918; cited in Kedzierska et al. PMC12007350 Ref 11).

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
