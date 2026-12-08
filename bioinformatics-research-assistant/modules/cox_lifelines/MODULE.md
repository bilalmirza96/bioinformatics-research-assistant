# Cox proportional hazards model (lifelines)

BRA pointer module (code in pack skill bio-clinical-biostatistics-survival-analysis)

Stage: S16 Survival, Response & Signature Validation on Patient-Level Omics Features. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Estimates the hazard ratio of a frozen patient-level feature with a 95% CI, adjusted for prespecified clinical
covariates, and checks proportional hazards. Keep the feature continuous (per SD or per stated unit).

Question types: outcome_association, signature_validation.

## Input contract

- patient_feature_table
- frozen_feature
- time_and_event_columns
- prespecified_covariates
- The feature is frozen in `bra/feature_freeze.json` before any outcome column is read (`bra_gate.py freeze`).

## Output contract

- hazard_ratio_with_ci
- events_per_variable
- proportional_hazards_check

## When not to use

- Fewer than about 10 events per model term: the model is overfitted; fit the feature alone or with one
  covariate and say what the study cannot show.
- Proportional hazards rejected or curves cross: one hazard ratio misleads; report RMST or a time-varying effect
  (pack skill).
- A hazard ratio from the cohort that defined the feature is discovery, not validation; validate a frozen
  feature in a cohort with no shared patients.
- Specimen taken after the time origin: landmark_analysis first (gate F5).
- Binary response endpoints: use logistic_response_model.

## Author decisions (these win)

- Author directive A1 of 2026-12-02: BRA fits survival and response models on omics-derived patient features;
  CRA keeps registry and clinical-cohort survival and writes the prose. The feature is frozen in
  bra/feature_freeze.json before any outcome column is read (gate F1-F6, `bra_gate.py freeze`).
- BRA lint S18 (2026-12-02): a Cox model is reported with a proportional-hazards check.

## Evidence

- Software paper: Davidson-Pilon C. lifelines: survival analysis in Python. Journal of Open Source Software
  2019;4(40):1317. doi:10.21105/joss.01317.
- Package: https://pypi.org/project/lifelines/ (0.30.3, MIT).
- Independent benchmark: none recorded.

## How to run

The code lives in the pack skill `bio-clinical-biostatistics-survival-analysis` (Cox PH diagnostics section:
`CoxPHFitter`, `proportional_hazard_test`, `check_assumptions`). Read that skill; this page adds the BRA
metadata and rules. Report events, events per variable and the PH check (lint S18).

Process rules (time origin, events per variable, proportional hazards, cohorts kept apart): `skills/internal/survival/SKILL.md`.

## How to cite

Davidson-Pilon C. J Open Source Softw 2019;4(40):1317. doi:10.21105/joss.01317
