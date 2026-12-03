# alevin-fry / simpleaf (piscem)

BRA module (own; code from not yet recorded)

Stage: S01 Read Alignment, Quantification & Demultiplexing. Ecosystem: CLI. Evidence level: unverified.

## What it answers

Ultra-fast, low-memory selective pseudoalignment with accurate multi-mapping resolution and splici velocity counts.

Question types: any (supporting step).

## Input contract

- raw_fastq
- splici_index

## Output contract

- unfiltered_droplets
- spliced_unspliced_counts

## When not to use

- When coordinate-sorted BAMs are required for somatic variant/SNV calling (e.g., SComatic, Numbat allele phasing).

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Heumos et al. Nat Rev Genet 2023.

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
