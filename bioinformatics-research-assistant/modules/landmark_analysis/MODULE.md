# Landmark data set for features measured after the time origin (dynpred)

BRA module (own; code from https://cran.r-project.org/package=dynpred)

Stage: S16 Survival, Response & Signature Validation on Patient-Level Omics Features. Ecosystem: R. Evidence level: software_only.

## What it answers

Restarts the clock at a fixed landmark time when the feature was measured after the time origin (for example in
a resection specimen when time starts at diagnosis). Only patients still at risk at the landmark stay in the
data set, so the feature is known when follow-up starts. The claim then holds for those patients only.

Question types: outcome_association.

## Input contract

- patient_feature_table
- frozen_feature
- time_and_event_columns
- landmark_time
- The feature is frozen in `bra/feature_freeze.json` before any outcome column is read (`bra_gate.py freeze`).

## Output contract

- landmark_data_set

## When not to use

- The claim is conditional: it holds for patients alive and event-free at the landmark, not for all patients at
  diagnosis.
- Fix the landmark time before reading outcomes; do not try several and keep the best.
- Patients with an event or censored before the landmark are dropped; report how many.
- It does not make a post-treatment feature predictive of treatment benefit (gate Q2, Q3).
- If the feature exists at the time origin, no landmark is needed.

## Author decisions (these win)

- Author directive A1 of 2026-12-02: BRA fits survival and response models on omics-derived patient features;
  CRA keeps registry and clinical-cohort survival and writes the prose. The feature is frozen in
  bra/feature_freeze.json before any outcome column is read (gate F1-F6, `bra_gate.py freeze`).

## Evidence

- Software only. dynpred is the companion package to van Houwelingen HC, Putter H. Dynamic Prediction in
  Clinical Survival Analysis. Chapman & Hall; 2012 (named in the package DESCRIPTION and the `cutLM` help page;
  opened 2026-12-02). No journal article is named by the package.
- Method reference, not checked on Crossref: van Houwelingen HC. Dynamic prediction by landmarking in event
  history analysis. Scand J Stat 2007;34:70-85.
- Package: https://cran.r-project.org/package=dynpred (0.1.2).
- Independent benchmark: none recorded.

## How to run

`example.R`: `cutLM(data, outcome, LM, horizon, covs, ...)` as the Examples of its help page show (retrieved
2026-12-02). Parsed with R but not run: dynpred is not installed on the build machine. Upstream licence: GPL (>=
2). Fit the model on the returned data set with `cox_lifelines` or `km_logrank_survival`. The survival package's
vignette on time-dependent covariates, named in the build plan, is not in survival 3.8-13; see `notes` in
`module.json`.

Process rules (time origin, events per variable, proportional hazards, cohorts kept apart): `skills/internal/survival/SKILL.md`.

## How to cite

van Houwelingen HC, Putter H. Dynamic Prediction in Clinical Survival Analysis. Chapman & Hall; 2012. Putter H.
dynpred: Companion Package to "Dynamic Prediction in Clinical Survival Analysis".
https://CRAN.R-project.org/package=dynpred
