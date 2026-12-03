# Palantir / CytoTRACE 2

BRA module (own; code from not yet recorded)

Stage: S09 Trajectory Inference, RNA Velocity & Optimal Transport Fate Mapping. Ecosystem: Hybrid. Evidence level: unverified.

## What it answers

Markov-chain fate probabilities from a root cell (Palantir) and deep-learning developmental potency / root-cell identification (CytoTRACE 2).

Question types: trajectory_fate.

## Input contract

- pca_embedding_or_counts

## Output contract

- pseudotime
- differentiation_potency

## When not to use

- Palantir requires selecting a biologically valid root cell.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Setty et al. Nat Biotechnol 2019 (Palantir); Kang et al. Nat Methods 2025 Nov;22(11):2258-2263 (CytoTRACE 2, PMID:41145665, doi:10.1038/s41592-025-02857-2).

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
