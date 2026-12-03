# CPA / Biolord / PerturbNet

BRA pointer module (code in pack skill bio-gene-regulatory-networks-perturbation-simulation)

Stage: S12 Perturbation Modeling, In-Silico Screening & Virtual Cells. Ecosystem: Python. Evidence level: unverified.

## What it answers

Compositional/disentangled latent generative models for drug dose-response, covariate-conditioned counterfactuals, and unseen combinations.

Question types: perturbation_response.

## Input contract

- raw_counts
- perturbation_dose_covariates

## Output contract

- disentangled_counterfactuals

## When not to use

- Must evaluate on unseen-perturbation and unseen-cell-line splits with CellEval / linear baseline.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Lotfollahi et al. Mol Syst Biol 2023; Piran et al. Nat Biotechnol 2024.

## How to run

The code lives in the pack skill `bio-gene-regulatory-networks-perturbation-simulation`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
