# SComatic

BRA module (own; code from not yet recorded)

Stage: S11 Cancer Genomics: CNV, Somatic Mutations & Clonal Lineage. Ecosystem: Python. Evidence level: unverified.

## What it answers

De novo somatic SNV detection directly from high-throughput scRNA-seq / scATAC-seq BAMs without matched bulk WGS (F1 0.6-0.7 vs 0.2-0.4 for prior tools).

Question types: clonal_cnv.

## Input contract

- aligned_bam
- cell_type_labels

## Output contract

- single_cell_somatic_snvs

## When not to use

- Requires aligned BAM files (not count-only .h5ad) and cell-type annotations to filter germline/RNA-editing artifacts.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Muyas et al. Nat Biotechnol 2024 (42:758-767).

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
