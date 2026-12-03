# 10x Cell Ranger / Cell Ranger ARC

BRA module (own; code from not yet recorded)

Stage: S01 Read Alignment, Quantification & Demultiplexing. Ecosystem: CLI. Evidence level: unverified.

## What it answers

Vendor-validated default for 10x Chromium 3'/5', Flex (probe-based FFPE), VDJ, and Multiome assays.

Question types: any (supporting step).

## Input contract

- raw_fastq
- 10x_reference

## Output contract

- unfiltered_droplets
- filtered_counts
- aligned_bam

## When not to use

- Non-10x chemistries; tight HPC CPU-hour budgets where STARsolo/alevin-fry is 5-10x faster.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: sc-best-practices 2026.

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
