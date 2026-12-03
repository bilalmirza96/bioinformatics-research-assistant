# scVelo / VeloVI

BRA pointer module (code in pack skill scvelo)

Stage: S09 Trajectory Inference, RNA Velocity & Optimal Transport Fate Mapping. Ecosystem: Python. Evidence
level: peer_reviewed.

## What it answers

Estimates RNA velocity from spliced and unspliced counts (scVelo dynamical model; veloVI adds a deep generative
model with uncertainty); use only for transient, non-steady-state systems.

Two tools under one id: scVelo (dynamical model of splicing kinetics) and veloVI (deep generative model with
uncertainty).

Question types: trajectory_fate.

Extensions a researcher would run next: `cellrank2`.

## Input contract

- spliced_unspliced_counts

## Output contract

- velocity_vectors
- latent_time

## When not to use

- Fails on mature/steady-state tissues, multi-rate kinetic genes, or datasets lacking unspliced counts; ALWAYS
  inspect gene phase portraits and cross-check with CellRank 2 / CytoTRACE.

## Author decisions (these win)

- None recorded for this module.

## Evidence

- Method paper: Generalizing RNA velocity to transient cell states through dynamical modeling. Nature
  Biotechnology 2020. doi:10.1038/s41587-020-0591-3 (PMID 32747759). Crossref type journal-article, checked
  2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/scvelo/ (HTTP 200 on 2026-12-02). Install: `pip install -U scvelo`.
- Second tool, veloVI: doi:10.1038/s41592-023-01994-w (PMID 37735568), Crossref type journal-article, Nature
  Methods (the registry text says Nat Biotechnol), opened 2026-12-02. Package https://pypi.org/project/velovi/
  (HTTP 200).
- Independent benchmark: none recorded (`benchmark.doi` is empty).

## How to run

The code lives in the pack skill `scvelo`. Invoke that skill; this page adds only the metadata BRA needs to
suggest the method. The pack skill `bio-single-cell-trajectory-inference` also mentions scVelo and veloVI.
veloVI trains a neural network (a GPU helps). Always inspect gene phase portraits and cross-check with
`cellrank2` or `palantir_cytotrace2`.

## How to cite

- Bergen V, Lange M, Peidli S, Wolf FA, Theis FJ. Generalizing RNA velocity to transient cell states through
  dynamical modeling. Nat Biotechnol 2020;38:1408-1414. doi:10.1038/s41587-020-0591-3
- veloVI (if used): Gayoso A, Weiler P, et al. Deep generative modeling of transcriptional dynamics for RNA
  velocity analysis in single cells. Nat Methods 2024;21:50-59. doi:10.1038/s41592-023-01994-w
