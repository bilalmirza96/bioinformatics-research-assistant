# Maximally selected rank statistics cutpoint (maxstat) - exploratory only

BRA module (own; code from https://cran.r-project.org/web/packages/maxstat/vignettes/maxstat.pdf)

Stage: S16 Survival, Response & Signature Validation on Patient-Level Omics Features. Ecosystem: R. Evidence level: peer_reviewed.

## What it answers

**Exploratory only.** Finds the cutoff of a continuous feature that best separates survival and gives a P value
adjusted for the search. Use it to describe where a threshold might lie. Never use it for a confirmatory claim,
and never present its cutoff as prespecified.

Question types: none (never suggested as an answer; see `notes` in `module.json`).

## Input contract

- patient_feature_table
- frozen_feature
- time_and_event_columns
- The feature is frozen in `bra/feature_freeze.json` before any outcome column is read (`bra_gate.py freeze`).

## Output contract

- exploratory_cutpoint
- search_adjusted_p_value

## When not to use

- Never for a confirmatory claim, a validation cohort, or a cutoff described as prespecified.
- The cutoff and the effect at that cutoff are optimistic even when the P value is adjusted; do not report the
  hazard ratio of the selected split as the effect size.
- Do not carry the selected cutoff into Kaplan-Meier curves without the exploratory label on the figure.
- Small cohorts: the selected cutoff is unstable; report the continuous feature instead.
- The script must carry the line '# bra: exploratory cutoff' (lint S17) and feature_freeze.json must say
  cutoff.type exploratory.

## Author decisions (these win)

- Author directive A1 of 2026-12-02: BRA fits survival and response models on omics-derived patient features;
  CRA keeps registry and clinical-cohort survival and writes the prose. The feature is frozen in
  bra/feature_freeze.json before any outcome column is read (gate F1-F6, `bra_gate.py freeze`).
- BRA lint S17 (2026-12-02): a cutoff searched against the outcome is exploratory and the script must carry the
  line '# bra: exploratory cutoff'.

## Evidence

- Method paper: Hothorn T, Lausen B. On the exact distribution of maximally selected rank statistics.
  Computational Statistics & Data Analysis 2003;43(2):121-137. doi:10.1016/S0167-9473(02)00225-6 (the vignette
  is written as an extension of this paper).
- Original method: Lausen B, Schumacher M. Maximally selected rank statistics. Biometrics 1992;48:73-85 (not
  checked on Crossref).
- Package: https://cran.r-project.org/package=maxstat (0.7-26).
- Independent benchmark: none recorded.

## How to run

`example.R`: `maxstat.test(Surv(time, cens) ~ MGE, smethod="LogRank", pmethod="HL")` as the package vignette
shows (retrieved 2026-12-02). The file carries the line `# bra: exploratory cutoff`; without it lint S17 is a
hard finding. Run on 2026-12-02 with maxstat 0.7.26. Upstream licence: GPL (>= 2). `survminer::surv_cutpoint`
wraps maxstat and falls under the same rule.

Process rules (time origin, events per variable, proportional hazards, cohorts kept apart): `skills/internal/survival/SKILL.md`.

## How to cite

Hothorn T, Lausen B. Comput Stat Data Anal 2003;43(2):121-137. doi:10.1016/S0167-9473(02)00225-6
