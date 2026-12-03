# scVelo / VeloVI

BRA pointer module (code in pack skill scvelo)

Stage: S09 Trajectory Inference, RNA Velocity & Optimal Transport Fate Mapping. Ecosystem: Python. Evidence level: unverified.

## What it answers

Splicing-kinetics RNA velocity (VeloVI adds Bayesian uncertainty and gene-specific likelihoods via VAE).

Question types: trajectory_fate.

## Input contract

- spliced_unspliced_counts

## Output contract

- velocity_vectors
- latent_time

## When not to use

- Fails on mature/steady-state tissues, multi-rate kinetic genes, or datasets lacking unspliced counts; ALWAYS inspect gene phase portraits and cross-check with CellRank 2 / CytoTRACE.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Bergen et al. Nat Biotechnol 2020; Gayoso et al. Nat Biotechnol 2024 (VeloVI).

## How to run

The code lives in the pack skill `scvelo`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
