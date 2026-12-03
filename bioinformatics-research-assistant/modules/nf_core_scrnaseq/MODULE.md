# nf-core/scrnaseq & Nextflow DSL2 / Snakemake

BRA pointer module (code in pack skill bio-workflow-management-nf-core-pipelines)

Stage: S15 Autonomous AI Agents & Reproducible Workflow Orchestration. Ecosystem: CLI. Evidence level: unverified.

## What it answers

Containerized, version-pinned HPC/cloud workflow orchestration for deterministic, auditable processing of multi-sample cohorts.

Question types: any (supporting step).

## Input contract

- raw_fastq
- samplesheet

## Output contract

- reproducible_count_matrices
- multiqc_report

## When not to use

- Overkill for interactive single-cohort exploration; essential for multi-study atlas ingestion.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Open Problems Nat Biotechnol 2025 (uses Nextflow); nf-core.

## How to run

The code lives in the pack skill `bio-workflow-management-nf-core-pipelines`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
