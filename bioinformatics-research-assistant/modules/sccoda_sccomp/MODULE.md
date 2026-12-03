# scCODA / tascCODA / sccomp

BRA pointer module (code in pack skill bio-single-cell-differential-abundance)

Stage: S07 Differential Expression & Compositional/Differential Abundance. Ecosystem: Hybrid. Evidence level: unverified.

## What it answers

Compositionally aware Bayesian models (Dirichlet-multinomial / beta-binomial) for discrete cell-type proportion shifts, solving the sum-to-1 simplex constraint trap.

Question types: differential_expression, composition_change.

## Input contract

- cell_type_counts_per_sample
- donor_id_replicates>=3

## Output contract

- compositional_da_results

## When not to use

- Never use naive t-tests or chi-square on cell-type percentages (violates compositional closure).

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Buttner et al. Nat Commun 2021; Mangiola et al. PNAS 2023; sc-best-practices 2026.

## How to run

The code lives in the pack skill `bio-single-cell-differential-abundance`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
