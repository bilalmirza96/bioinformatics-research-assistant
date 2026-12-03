# Moscot (Multi-Scale Optimal Transport)

BRA module (own; code from https://github.com/theislab/moscot_notebooks)

Stage: S09 Trajectory Inference, RNA Velocity & Optimal Transport Fate Mapping. Ecosystem: Python. Evidence
level: peer_reviewed.

## What it answers

Couples cells across measured time points (and across space or modalities) by optimal transport to give
ancestors, descendants and cell-type transition tables.

Question types: trajectory_fate.

Extensions a researcher would run next: `cellrank2`.

## Input contract

- integrated_latent_space
- timepoints_or_spatial_coords

## Output contract

- ot_transport_maps
- descendant_ancestors

## When not to use

- Requires real temporal or spatial/lineage structure to anchor transport plans.
- Built on JAX (OTT); a GPU is optional and speeds up large problems. Install JAX as its own documentation says
  (moscot README).
- The temporal problem needs a numeric time column and a shared latent space across time points.

## Author decisions (these win)

- None recorded for this module.

## Evidence

- Method paper: Mapping cells through time and space with moscot. Nature 2025. doi:10.1038/s41586-024-08453-2
  (PMID 39843746). Crossref type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/moscot/ (HTTP 200 on 2026-12-02). Install: `pip install moscot`.
- The moscot README asks to also cite the paper that introduced the specific model used.
- Independent benchmark: none recorded (`benchmark.doi` is empty).

## How to run

`example.py` in this folder follows the moscot tutorial 'TemporalProblem' on the pancreas multiome data:
`TemporalProblem(adata).prepare(time_key, joint_attr)`, `solve`, then `cell_transition` for ancestors and
descendants. The tutorial's optional geodesic-cost step is left out. Built on JAX; a GPU is optional and helps
on large data. The tutorial dataset is downloaded on first use. Syntax-checked, not run (moscot is not installed
on the build machine).

Code source: https://github.com/theislab/moscot_notebooks, retrieved 2026-12-02. Upstream licence: BSD-3-Clause
(LICENSE of theislab/moscot).

## How to cite

- Klein D, Palla G, Lange M, Klein M, Piran Z, et al. Mapping cells through time and space with moscot. Nature
  2025;638:1065-1075. doi:10.1038/s41586-024-08453-2
