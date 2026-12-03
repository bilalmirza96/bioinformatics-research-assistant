# Moscot (Multi-Scale Optimal Transport)

BRA module (own; code from not yet recorded)

Stage: S09 Trajectory Inference, RNA Velocity & Optimal Transport Fate Mapping. Ecosystem: Python. Evidence level: unverified.

## What it answers

Scalable JAX-accelerated optimal transport for time-series single-cell lineage coupling, spatial-to-spatial alignment, and cross-modality mapping across millions of cells.

Question types: trajectory_fate.

## Input contract

- integrated_latent_space
- timepoints_or_spatial_coords

## Output contract

- ot_transport_maps
- descendant_ancestors

## When not to use

- Requires real temporal or spatial/lineage structure to anchor transport plans.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Klein et al. Nature 2025.

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
