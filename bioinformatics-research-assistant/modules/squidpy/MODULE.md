# Squidpy

BRA pointer module (code in pack skill bio-spatial-transcriptomics-spatial-statistics)

Stage: S14 Spatial Transcriptomics & Cross-Modal Tissue Architecture. Ecosystem: Python. Evidence level: unverified.

## What it answers

Core scverse spatial toolkit for spatial neighbor graphs, Moran's I / Geary's C spatially variable genes, co-occurrence, and neighborhood enrichment.

Question types: spatial_niche.

## Input contract

- spatialdata_or_anndata

## Output contract

- spatial_graphs
- morans_i_svgs
- neighborhood_enrichment

## When not to use

- Neighborhood enrichment p-values inflate if cell-type abundance gradients are not controlled.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Palla et al. Nat Methods 2022; sc-best-practices 2026.

## How to run

The code lives in the pack skill `bio-spatial-transcriptomics-spatial-statistics`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
