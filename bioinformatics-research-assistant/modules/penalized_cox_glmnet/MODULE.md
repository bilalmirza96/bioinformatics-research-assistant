# Penalized Cox regression (glmnet, elastic net)

BRA module (own; code from https://glmnet.stanford.edu/articles/Coxnet.html)

Stage: S16 Survival, Response & Signature Validation on Patient-Level Omics Features. Ecosystem: R. Evidence level: peer_reviewed.

## What it answers

Builds a multi-gene prognostic signature from many candidate features with an elastic-net Cox model and a cross-
validated penalty. The output is a signature to freeze and then validate elsewhere; it is not evidence of
validation.

Question types: outcome_association.

## Input contract

- patient_by_feature_matrix
- time_and_event_columns
- discovery_cohort_only
- The feature is frozen in `bra/feature_freeze.json` before any outcome column is read (`bra_gate.py freeze`).

## Output contract

- selected_features_and_coefficients
- cross_validated_c_index
- risk_score

## When not to use

- Small cohorts (few events): selection is unstable; prefer one prespecified continuous feature in a plain Cox
  model.
- Performance measured on the patients used for selection is optimistic; any screening of features must sit
  inside the cross-validation, and the claim needs an independent cohort.
- Coefficients after selection have no valid P values or confidence intervals from the same data.
- Freeze the genes, coefficients, preprocessing and success criterion before any validation outcome is read;
  check that no patient is in both cohorts.

## Author decisions (these win)

- Author directive A1 of 2026-12-02: BRA fits survival and response models on omics-derived patient features;
  CRA keeps registry and clinical-cohort survival and writes the prose. The feature is frozen in
  bra/feature_freeze.json before any outcome column is read (gate F1-F6, `bra_gate.py freeze`).

## Evidence

- Method paper: Simon N, Friedman J, Hastie T, Tibshirani R. Regularization Paths for Cox's Proportional Hazards
  Model via Coordinate Descent. Journal of Statistical Software 2011;39(5):1-13. doi:10.18637/jss.v039.i05
  (named in the package's CITATION for coxnet).
- Package: https://cran.r-project.org/package=glmnet (5.2).
- Independent benchmark: none recorded.

## How to run

`example.R`: `glmnet(x, y, family = "cox")` and `cv.glmnet(..., type.measure = "C")` as the vignette
"Regularized Cox Regression" shows (https://glmnet.stanford.edu/articles/Coxnet.html, retrieved 2026-12-02). Run
on 2026-12-02 with glmnet 5.2. Upstream licence: GPL-2. For the Python route and the evaluation rules (Uno's C,
time-dependent AUC, calibration, selection inside CV) read the pack skill `bio-machine-learning-survival-
analysis`.

Process rules (time origin, events per variable, proportional hazards, cohorts kept apart): `skills/internal/survival/SKILL.md`.

## How to cite

Simon N, et al. J Stat Softw 2011;39(5):1-13. doi:10.18637/jss.v039.i05
