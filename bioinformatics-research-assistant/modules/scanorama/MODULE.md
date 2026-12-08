# Scanorama

BRA pointer module (code in pack skill bio-single-cell-batch-integration)

Stage: S05 Batch Correction, Atlas Integration & Query-to-Reference Mapping. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Panoramic mutual-nearest-neighbour stitching of batches with partly overlapping cell types; returns an
integrated embedding and optional corrected expression.

Question types: atlas_mapping.

Natural next steps (extensions, not answers): `scib_metrics`, `leiden`.

## Input contract

- log1p_matrix
- batch_key

## Output contract

- integrated_latent_space
- corrected_expression

## When not to use

- The registry warns of over-correction and of strain above 500,000 cells compared with scVI; that figure was
  not checked against a source.

## Author decisions (these win)

- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.
- Author decision (research-protocol.md; restated in the module batch brief 2026-12-02; BRA lint S2): QC
  filtering runs before normalization.

## Evidence

- Method paper: Hie B, Bryson B, Berger B. Efficient integration of heterogeneous single-cell transcriptomes
  using Scanorama. Nature Biotechnology 2019. doi:10.1038/s41587-019-0113-3 (PMID 31061482). Crossref type
  journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/scanorama/ (HTTP 200 on 2026-12-02). Install: `pip install scanorama`.
- Benchmark (doi:10.1038/s41592-021-01336-8, opened on Crossref 2026-12-02): Luecken et al. 2022 (68 method and
  preprocessing combinations, 13 atlas-level tasks): scANVI, Scanorama, scVI and scGen perform well,
  particularly on complex integration tasks.

## How to run

The code lives in the pack skill `bio-single-cell-batch-integration`. Invoke that skill; this page adds only the
metadata BRA needs to suggest the method. It covers Scanorama. Score the result with the `scib_metrics` module
against the unintegrated baseline. Design records a reason for every setting (D9).

## How to cite

Hie B, Bryson B, Berger B. Nature Biotechnology 2019;37(6):685-691. doi:10.1038/s41587-019-0113-3
