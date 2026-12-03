# Mixscape / pertpy (scverse)

BRA pointer module (code in pack skill bio-single-cell-perturb-seq)

Stage: S12 Perturbation Modeling, In-Silico Screening & Virtual Cells. Ecosystem: Python. Evidence level: unverified.

## What it answers

Essential Perturb-seq QC and analysis toolkit: filters non-perturbed 'escaping' cells (Mixscape), computes energy/E-distance between perturbations, and organizes metadata.

Question types: perturbation_response.

## Input contract

- raw_counts
- sgrna_assignments

## Output contract

- escaping_cell_filter
- perturbation_distances

## When not to use

- Requires Perturb-seq guide assignments; not a generative predictor for unseen perturbations.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Papalexi et al. Nat Genet 2021; Heumos et al. pertpy.

## How to run

The code lives in the pack skill `bio-single-cell-perturb-seq`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
