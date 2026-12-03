# rapids-singlecell

BRA module (own; code from not yet recorded)

Stage: S00 Data Infrastructure, Storage & Out-of-Core Scaling. Ecosystem: Python. Evidence level: unverified.

## What it answers

Drop-in GPU acceleration for Scanpy preprocessing, PCA, Harmony, neighbors, UMAP, and Leiden on >500k cells.

Question types: any (supporting step).

## Input contract

- h5ad_or_zarr

## Output contract

- gpu_anndata

## When not to use

- No NVIDIA GPU available; small datasets (<50k cells) where CPU overhead is negligible.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: sc-best-practices 2026 GPU chapter.

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
