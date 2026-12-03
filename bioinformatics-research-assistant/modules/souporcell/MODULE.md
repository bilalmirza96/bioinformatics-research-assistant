# Souporcell / Vireo

BRA module (own; code from not yet recorded)

Stage: S01 Read Alignment, Quantification & Demultiplexing. Ecosystem: CLI. Evidence level: unverified.

## What it answers

Genotype-free or reference-SNP genetic demultiplexing of pooled donors and ground-truth cross-donor doublet detection.

Question types: any (supporting step).

## Input contract

- aligned_bam
- filtered_counts

## Output contract

- donor_assignments
- genetic_doublets

## When not to use

- Single-donor captures; datasets lacking BAM files.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Heumos et al. Nat Rev Genet 2023.

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
