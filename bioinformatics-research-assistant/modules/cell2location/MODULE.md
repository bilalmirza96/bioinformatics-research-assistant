# cell2location

BRA pointer module (code in pack skill bio-spatial-transcriptomics-spatial-deconvolution)

Stage: S14 Spatial Transcriptomics & Cross-Modal Tissue Architecture. Ecosystem: Python. Evidence level: unverified.

## What it answers

Top-performing Bayesian spatial deconvolution for multicellular spots (Visium, Slide-seq) in Open Problems Spatial Decomposition; models negative-binomial gene expression + sensitivity.

Question types: spatial_niche.

## Input contract

- spatial_spot_counts
- scrna_reference

## Output contract

- spot_celltype_abundances

## When not to use

- Slow (~4.8h GPU on large benchmarks per Open Problems); unnecessary for single-cell-resolution imaging platforms (Xenium/MERFISH/CosMx) or bin-segmented Visium HD.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Kleshchevnikov et al. Nat Biotechnol 2022; Open Problems Spatial Decomposition.

## How to run

The code lives in the pack skill `bio-spatial-transcriptomics-spatial-deconvolution`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
