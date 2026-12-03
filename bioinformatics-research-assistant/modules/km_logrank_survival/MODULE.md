# Kaplan-Meier curves and log-rank test (R survival, survminer)

BRA module (own; code from https://github.com/therneau/survival)

Stage: S16 Survival, Response & Signature Validation on Patient-Level Omics Features. Ecosystem: R. Evidence level: software_only.

## What it answers

Describes time-to-event by prespecified groups of a frozen patient-level feature: Kaplan-Meier curves, events
and number at risk per group, and the log-rank test. Use it to show the data; use a Cox model for the effect
size.

Question types: outcome_association.

## Input contract

- patient_feature_table
- frozen_feature
- time_and_event_columns
- prespecified_groups
- The feature is frozen in `bra/feature_freeze.json` before any outcome column is read (`bra_gate.py freeze`).

## Output contract

- km_curves
- events_per_group
- logrank_test

## When not to use

- Groups made by a cutoff searched against the outcome are exploratory (lint S17); use maxstat_cutpoint only
  with its label, or keep the feature continuous in a Cox model.
- A log-rank P value is not an effect size; report the hazard ratio or the survival difference with a 95% CI as
  well.
- Kaplan-Meier overstates event probability when competing events exist; use a cumulative incidence estimate
  then (pack skill bio-clinical-biostatistics-survival-analysis).
- Specimen taken after the time origin: start the clock at a landmark (landmark_analysis) or narrow the claim
  (gate F5).
- ggsurvplot output is an exploratory plot; publication figures go to CRA visualize.

## Author decisions (these win)

- Author directive A1 of 2026-12-02: BRA fits survival and response models on omics-derived patient features;
  CRA keeps registry and clinical-cohort survival and writes the prose. The feature is frozen in
  bra/feature_freeze.json before any outcome column is read (gate F1-F6, `bra_gate.py freeze`).
- BRA lint S17 (2026-12-02): a cutoff searched against the outcome is exploratory and the script must carry the
  line '# bra: exploratory cutoff'.

## Evidence

- Software only. The survival package asks users to cite its manual (Therneau TM. A Package for Survival
  Analysis in R) and the book Therneau TM, Grambsch PM. Modeling Survival Data: Extending the Cox Model.
  Springer, 2000 (ISBN 0-387-98784-3). `inst/CITATION` and `DESCRIPTION` were opened on 2026-12-02; no journal
  article is named, so no DOI is recorded.
- Packages: https://cran.r-project.org/package=survival (3.8-13) and
  https://cran.r-project.org/package=survminer (0.5.2, no paper).
- Independent benchmark: none recorded.

## How to run

`example.R`: `survfit` and `survdiff` as the survival vignette shows, then `ggsurvplot` as the survminer README
shows. Run on 2026-12-02 with survival 3.8.12 and survminer 0.5.2. Upstream licences: survival LGPL (>= 2);
survminer GPL-2.

Process rules (time origin, events per variable, proportional hazards, cohorts kept apart): `skills/internal/survival/SKILL.md`.

## How to cite

Therneau TM. A Package for Survival Analysis in R. https://CRAN.R-project.org/package=survival. Therneau TM,
Grambsch PM. Modeling Survival Data: Extending the Cox Model. Springer; 2000.
