# Random survival forest (scikit-survival)

BRA pointer module (code in pack skill scikit-survival)

Stage: S16 Survival, Response & Signature Validation on Patient-Level Omics Features. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Fits a non-linear survival predictor from many patient-level features, with no proportional-hazards assumption.
It is a prediction model: it is judged only on held-out patients and gives no hazard ratio. It needs a large
cohort.

Question types: outcome_association.

## Input contract

- patient_by_feature_matrix
- time_and_event_columns
- discovery_cohort_only
- The feature is frozen in `bra/feature_freeze.json` before any outcome column is read (`bra_gate.py freeze`).

## Output contract

- risk_scores
- out_of_sample_c_index
- permutation_importance

## When not to use

- Small cohorts or few events: a forest cannot be validated; use one continuous feature in a Cox model.
- It gives no hazard ratio; do not report variable importance as an effect size.
- The C-index alone is not enough: report time-dependent AUC, the Brier score and calibration on held-out
  patients (pack skill).
- Preprocessing and feature screening must sit inside the cross-validation pipeline (leakage).

## Author decisions (these win)

- Author directive A1 of 2026-12-02: BRA fits survival and response models on omics-derived patient features;
  CRA keeps registry and clinical-cohort survival and writes the prose. The feature is frozen in
  bra/feature_freeze.json before any outcome column is read (gate F1-F6, `bra_gate.py freeze`).

## Evidence

- Method paper: Ishwaran H, Kogalur UB, Blackstone EH, Lauer MS. Random survival forests. The Annals of Applied
  Statistics 2008;2(3):841-860. doi:10.1214/08-AOAS169.
- Software paper: Polsterl S. scikit-survival: A Library for Time-to-Event Analysis Built on Top of scikit-
  learn. J Mach Learn Res 2020;21(212):1-6 (JMLR issues no DOI; not checked on Crossref).
- Package: https://pypi.org/project/scikit-survival/ (0.28.0, GPL-3.0-or-later).
- Independent benchmark: none recorded.

## How to run

The code lives in the pack skill `scikit-survival` (K-Dense; `references/ensemble-models.md`,
`RandomSurvivalForest`, with `random_state=42`). Read `bio-machine-learning-survival-analysis` for when a forest
is the wrong tool and for prediction-grade evaluation.

Process rules (time origin, events per variable, proportional hazards, cohorts kept apart): `skills/internal/survival/SKILL.md`.

## How to cite

Ishwaran H, et al. Ann Appl Stat 2008;2(3):841-860. doi:10.1214/08-AOAS169. Polsterl S. J Mach Learn Res
2020;21(212):1-6.
