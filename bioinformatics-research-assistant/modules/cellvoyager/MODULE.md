# CellVoyager

BRA module (own; code from not yet recorded)

Stage: S15 Autonomous AI Agents & Reproducible Workflow Orchestration. Ecosystem: Python. Evidence level: unverified.

## What it answers

Peer-reviewed AI CompBio agent (Nat Methods Apr 2026) that autonomously explores scRNA-seq datasets in Python to generate and test novel hypotheses beyond original manuscripts.

Question types: any (supporting step).

## Input contract

- h5ad_or_zarr
- research_hypothesis_or_manuscript

## Output contract

- autonomous_analysis_notebooks
- novel_biological_insights

## When not to use

- Never trust autonomous agent outputs without human/statistical gate verification (pseudobulk, FDR, negative controls).

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Alber, Chen, Sun, Isakova, Wilk & Zou, Nat Methods 2026 Apr;23(4):749-759 (PMID:41845065, doi:10.1038/s41592-026-03029-6).

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
