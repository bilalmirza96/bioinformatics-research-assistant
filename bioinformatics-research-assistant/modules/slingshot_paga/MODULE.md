# Slingshot / PAGA / Monocle 3

BRA pointer module (code in pack skill bio-single-cell-trajectory-inference)

Stage: S09 Trajectory Inference, RNA Velocity & Optimal Transport Fate Mapping. Ecosystem: Hybrid. Evidence level: unverified.

## What it answers

Topology-first trajectory inference: PAGA for global graph abstraction/connectivity, Slingshot for smooth principal curves, Monocle 3 for large-scale branching trajectories.

Question types: trajectory_fate.

## Input contract

- integrated_latent_space
- cluster_labels

## Output contract

- pseudotime
- lineage_curves

## When not to use

- Never force a trajectory onto disconnected mature cell types without biological continuity evidence.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Saelens et al. Nat Biotechnol 2019; Heumos et al. 2023.

## How to run

The code lives in the pack skill `bio-single-cell-trajectory-inference`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
