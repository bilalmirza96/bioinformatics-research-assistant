# CellRank 2

BRA pointer module (code in pack skill bio-single-cell-trajectory-inference)

Stage: S09 Trajectory Inference, RNA Velocity & Optimal Transport Fate Mapping. Ecosystem: Python. Evidence level: unverified.

## What it answers

Modular Markov-chain fate mapping combining arbitrary kernels (Pseudotime, CytoTRACE, RealTime/Moscot, Velocity, Connectivity) without relying solely on fragile RNA velocity.

Question types: trajectory_fate.

## Input contract

- integrated_latent_space
- multi_view_kernels

## Output contract

- macrostates
- fate_probabilities
- driver_genes

## When not to use

- Velocity kernel alone inherits scVelo failure modes on multi-rate kinetics or steady-state tissues.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Weiler et al. Nat Methods 2024; sc-best-practices 2026.

## How to run

The code lives in the pack skill `bio-single-cell-trajectory-inference`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
