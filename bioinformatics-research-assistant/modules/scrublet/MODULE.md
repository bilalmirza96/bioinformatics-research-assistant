# Scrublet

BRA pointer module (code in pack skill bio-single-cell-doublet-detection)

Stage: S02 Quality Control, Ambient RNA Removal & Doublet Detection. Ecosystem: Python. Evidence level: unverified.

## What it answers

Fast Python-native kNN simulated-doublet detector when staying purely in Scanpy/Python.

Question types: any (supporting step).

## Input contract

- raw_counts

## Output contract

- doublet_calls

## When not to use

- Lower accuracy than scDblFinder in benchmarks; sensitive to manual threshold selection.

## Author decisions (these win)

- Author decision 2026-11-29 (restated 2026-12-02, A2): doublet detection runs before SoupX or DecontX; CellBender may run first on the raw droplet matrix. Enforced by BRA lint S16. This overrides the pack order and any registry text that calls the order an open conflict.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Germain et al. 2022; Oct 2026 bioRxiv.

## How to run

The code lives in the pack skill `bio-single-cell-doublet-detection`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
