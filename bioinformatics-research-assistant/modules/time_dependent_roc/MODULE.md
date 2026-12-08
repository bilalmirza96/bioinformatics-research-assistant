# Time-dependent ROC curve and AUC for censored data (timeROC)

BRA module (own; code from https://cran.r-project.org/package=timeROC)

Stage: S16 Survival, Response & Signature Validation on Patient-Level Omics Features. Ecosystem: R. Evidence level: peer_reviewed.

## What it answers

Measures how well a frozen continuous feature or signature score separates patients with and without the event
by fixed time points (for example 1, 3 and 5 years), with confidence intervals, under censoring. It measures
discrimination only.

Question types: outcome_association, signature_validation.

## Input contract

- patient_feature_table
- frozen_feature
- time_and_event_columns
- prespecified_time_points
- The feature is frozen in `bra/feature_freeze.json` before any outcome column is read (`bra_gate.py freeze`).

## Output contract

- auc_at_time_points_with_ci
- time_dependent_roc_curves

## When not to use

- AUC in the cohort that built or tuned the score is optimistic; report it on held-out or independent patients.
- Choose the time points before reading outcomes, inside the follow-up most patients have.
- Discrimination is not calibration and not clinical utility; say so.
- Do not pick a cutoff from the ROC curve and then test it in the same patients (lint S17 rule).
- Few events by a time point: the interval is wide; show it and do not round it away.

## Author decisions (these win)

- Author directive A1 of 2026-12-02: BRA fits survival and response models on omics-derived patient features;
  CRA keeps registry and clinical-cohort survival and writes the prose. The feature is frozen in
  bra/feature_freeze.json before any outcome column is read (gate F1-F6, `bra_gate.py freeze`).

## Evidence

- Method paper: Blanche P, Dartigues J-F, Jacqmin-Gadda H. Estimating and comparing time-dependent areas under
  receiver operating characteristic curves for censored event times with competing risks. Statistics in Medicine
  2013;32(30):5381-5397. doi:10.1002/sim.5958 (named in the package DESCRIPTION).
- Package: https://cran.r-project.org/package=timeROC (0.4.1).
- Independent benchmark: none recorded.

## How to run

`example.R`: `timeROC(T, delta, marker, cause=1, weighting="marginal", times, iid=TRUE)` then `confint()`, as
the Examples of the package help pages show (retrieved 2026-12-02). Parsed with R but not run: timeROC is not
installed on the build machine. Upstream licence: GPL (>= 2). The Python equivalent (`cumulative_dynamic_auc`)
is in the pack skills `scikit-survival` and `bio-machine-learning-survival-analysis`.

Process rules (time origin, events per variable, proportional hazards, cohorts kept apart): `skills/internal/survival/SKILL.md`.

## How to cite

Blanche P, et al. Stat Med 2013;32(30):5381-5397. doi:10.1002/sim.5958
