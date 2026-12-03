# CellAgent

BRA module (own; code from not yet recorded)

Stage: S15 Autonomous AI Agents & Reproducible Workflow Orchestration. Ecosystem: Python. Evidence level: unverified.

## What it answers

LLM-driven hierarchical multi-agent framework (Planner/Executor/Evaluator) for natural-language scRNA-seq & spatial transcriptomics workflows (ICLR 2026).

Question types: any (supporting step).

## Input contract

- h5ad_or_zarr
- natural_language_task

## Output contract

- executed_sc_pipeline
- evaluated_outputs

## When not to use

- Requires deterministic tool-contract & anti-pattern guardrails (like this registry) to prevent silent statistical errors.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Xiao, Liu, Zheng, Jiao, Hao, ..., Peng, ICLR 2026 (Poster, Published Jan 26, 2026).

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
