# Logistic regression for binary response (statsmodels)

BRA pointer module (code in pack skill bio-clinical-biostatistics-logistic-regression)

Stage: S16 Survival, Response & Signature Validation on Patient-Level Omics Features. Ecosystem: Python. Evidence level: software_only.

## What it answers

Estimates the odds ratio of a frozen patient-level feature for a binary response endpoint (for example
pathological complete response), with a 95% CI, adjusted for prespecified covariates. Keep the feature
continuous. From a treated-only cohort it shows an association with response, not benefit.

Question types: response_prediction.

## Input contract

- patient_feature_table
- frozen_feature
- binary_response_column
- prespecified_covariates
- The feature is frozen in `bra/feature_freeze.json` before any outcome column is read (`bra_gate.py freeze`).

## Output contract

- odds_ratio_with_ci
- events_per_variable

## When not to use

- Treated-only cohort: association with response only, never differential benefit (gate Q3).
- Post-treatment specimen: the feature cannot predict the response it was measured after (gate Q2).
- Fewer than about 10 patients in the smaller response class per model term: fit the feature alone; with
  separation use the Firth penalty (pack skill).
- An AUROC needs a bootstrap CI (lint S4) and held-out or independent patients.
- No cutoff searched against the response unless labelled exploratory (the S17 rule applies to any outcome).

## Author decisions (these win)

- Author directive A1 of 2026-12-02: BRA fits survival and response models on omics-derived patient features;
  CRA keeps registry and clinical-cohort survival and writes the prose. The feature is frozen in
  bra/feature_freeze.json before any outcome column is read (gate F1-F6, `bra_gate.py freeze`).

## Evidence

- Software only: logistic regression is a standard model with no single method paper; the pack skill uses
  statsmodels. No DOI is recorded.
- Package: https://pypi.org/project/statsmodels/.
- Independent benchmark: none recorded.

## How to run

The code lives in the pack skill `bio-clinical-biostatistics-logistic-regression` (marginal and conditional
estimands, Firth penalty for separation). Read that skill; this page adds the BRA metadata and rules. The same
survival-stage rules apply: frozen feature, no outcome-optimised cutoff unless labelled exploratory, events per
variable, discovery and validation cohorts kept apart.

Process rules (time origin, events per variable, proportional hazards, cohorts kept apart): `skills/internal/survival/SKILL.md`.

## How to cite

Cite the software version used (statsmodels) and the reporting guideline the pack skill names.
