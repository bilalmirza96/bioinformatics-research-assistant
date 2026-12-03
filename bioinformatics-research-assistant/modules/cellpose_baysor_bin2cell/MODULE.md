# Cellpose / Baysor / Bin2Cell

BRA pointer module (code in pack skill bio-spatial-transcriptomics-high-resolution-binning)

Stage: S14 Spatial Transcriptomics & Cross-Modal Tissue Architecture. Ecosystem: Python. Evidence level: unverified.

## What it answers

Cell segmentation for imaging spatial platforms (Cellpose on H&E/IF; Baysor transcript-aware segmentation for Xenium/MERFISH/CosMx) and aggregating 2um Visium HD bins UP into cells (Bin2Cell).

Question types: spatial_niche.

## Input contract

- spatial_images_or_subcellular_bins

## Output contract

- segmented_single_cells

## When not to use

- Do not apply spot-deconvolution tools to raw 2um Visium HD bins before cell aggregation.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Petukhov et al. Nat Biotechnol 2022; Polanski et al. Bioinformatics 2024 (Bin2Cell).

## How to run

The code lives in the pack skill `bio-spatial-transcriptomics-high-resolution-binning`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
