# RCTD (spacexr)

BRA pointer module (code in pack skill bio-spatial-transcriptomics-spatial-deconvolution)

Stage: S14 Spatial Transcriptomics & Cross-Modal Tissue Architecture. Ecosystem: R. Evidence level: unverified.

## What it answers

Fast (~21 min CPU in Open Problems), accurate Poisson platform-effect-corrected deconvolution for Visium/Slide-seq when GPU budget is constrained.

Question types: spatial_niche.

## Input contract

- spatial_spot_counts
- scrna_reference

## Output contract

- spot_celltype_weights

## When not to use

- Requires matched scRNA-seq reference.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Cable et al. Nat Biotechnol 2022; Open Problems Spatial Decomposition.

## How to run

The code lives in the pack skill `bio-spatial-transcriptomics-spatial-deconvolution`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
