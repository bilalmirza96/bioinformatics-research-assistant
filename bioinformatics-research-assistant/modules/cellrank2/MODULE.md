# CellRank 2

BRA pointer module (code in pack skill bio-single-cell-trajectory-inference)

Stage: S09 Trajectory Inference, RNA Velocity & Optimal Transport Fate Mapping. Ecosystem: Python. Evidence
level: peer_reviewed.

## What it answers

Computes macrostates, fate probabilities and driver genes from a Markov chain built with one or more kernels
(pseudotime, CytoTRACE, real time, velocity, connectivity).

Question types: trajectory_fate.

Extensions a researcher would run next: `moscot`, `palantir_cytotrace2`, `scvelo_velovi`.

## Input contract

- integrated_latent_space
- multi_view_kernels

## Output contract

- macrostates
- fate_probabilities
- driver_genes

## When not to use

- Velocity kernel alone inherits scVelo failure modes on multi-rate kinetics or steady-state tissues.

## Author decisions (these win)

- None recorded for this module.

## Evidence

- Method paper: CellRank 2: unified fate mapping in multiview single-cell data. Nature Methods 2024.
  doi:10.1038/s41592-024-02303-9 (PMID 38871986). Crossref type journal-article, checked 2026-12-02 by
  `tools/verify_evidence.py`.
- Package: https://pypi.org/project/cellrank/ (HTTP 200 on 2026-12-02). Install: `pip install cellrank`.
- Independent benchmark: none recorded (`benchmark.doi` is empty).

## How to run

The code lives in the pack skill `bio-single-cell-trajectory-inference`. Invoke that skill; this page adds only
the metadata BRA needs to suggest the method. Record the kernel choice and its reason in the design (D9).
Kernels can take input from the modules `palantir_cytotrace2`, `moscot` and `scvelo_velovi`.

## How to cite

- Weiler P, Lange M, Klein M, Pe'er D, Theis F. CellRank 2: unified fate mapping in multiview single-cell data.
  Nat Methods 2024;21:1196-1205. doi:10.1038/s41592-024-02303-9
