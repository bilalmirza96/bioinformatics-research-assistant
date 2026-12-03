---
name: survival
description: BRA survival stage - freeze an omics-derived patient feature before any outcome is read, then route survival, response and signature-validation models to the pack skills and BRA survival modules. Runs after analyze has produced the feature, for outcome questions only.
---

# survival

When: the approved question type is `outcome_association`, `response_prediction` or `signature_validation`,
and analyze has produced the omics feature (a cell fraction, a signature score, a program usage, a clone
label). Process only: this stage holds order, records and gates. The methods are in the pack skills and
modules of step 5.

Scope (author directive A1, 2026-12-02): BRA fits survival and response models on omics-derived patient
features. Registry and clinical-cohort survival with no omics feature stays in CRA. CRA writes the prose for
both (`skills/references/handoff-to-cra.md`).

## 1. Freeze the feature before any outcome column is read
1. Write the patient-level feature table: one row per patient, the patient id and the feature. No outcome
   column in it.
2. `python3 <plugin>/tools/bra_gate.py freeze --root <project>` writes the template `bra/feature_freeze.json`.
   Fill it:

| Field | Content |
|---|---|
| `feature`, `definition` | Name; how it is computed and by which script |
| `units` | For example percent, score, log2 CPM |
| `denominator` | Fraction of recovered cells of a lineage, or density per tissue area. These are different questions |
| `aggregation` | The rule that turns cells or spots into one value per patient |
| `qc_exclusions` | Samples and cells excluded, and why |
| `discovery_status` | `prespecified` (fixed from earlier work), `discovered_blind` (found here without outcomes), or `outcome_informed` (chosen with outcomes in view: exploratory only) |
| `cutoff` | `type`: `continuous` (default), `prespecified` (with `value` and `source`) or `exploratory` |
| `time_origin`, `specimen_timing` | When the clock starts; `at_or_before_origin` or `after_origin` |
| `landmark` or `narrowed_claim` | One of them when the specimen was taken after the time origin |
| `outcome_columns` | Names of the clinical columns holding time, event or response (or in `bra/question.json`) |
| `feature_table.path` | The table of step 1 |

3. Run `bra_gate.py freeze` again: it records the table's SHA-256 and the time. Show the author the file.
4. Check at any time, read-only: `python3 <plugin>/tools/bra_gate.py survival --root <project>` (F1-F6).

The gate reads the run receipts. A script whose code names an outcome column runs only after the freeze
(`bra_registry.py run` refuses it otherwise), and its results are registered only when its last run is newer
than the freeze. Changing the feature after outcomes were seen is a new freeze with `discovery_status`
`outcome_informed`. Never rewrite the freeze to make a result fit.

## 2. Time origin
State the time origin. Confirm from the metadata that the specimen was taken at or before it. If it was taken
later (a resection specimen, clock at diagnosis), use a landmark at specimen collection among patients still
at risk then (`landmark_analysis`), or narrow the claim. Say how patients who never reached the specimen are
handled.

## 3. Rules for every model
1. **No outcome-optimised cutoff** unless it is labelled exploratory: the line `# bra: exploratory cutoff` in
   the script (lint S17), `cutoff.type` `exploratory`, and the word exploratory in the report. Give the
   continuous result beside it.
2. **Report events** and events per model term, not only patients. Below about 10 events per term, fit the
   feature alone or with one prespecified covariate.
3. **Check proportional hazards** for every Cox model (lint S18) and show the result. If it fails, report a
   measure that does not need it (the pack skill names them).
4. **Keep discovery and validation cohorts apart.** Freeze the signature, its direction, the preprocessing and
   the success criterion before a validation outcome is read. Check patient overlap by patient id, not by
   accession. Score each cohort alone.
5. **Response (binary) endpoints** use logistic models under the same rules. Treated-only data show
   association with response, not benefit (Q3).
6. **Small cohorts**: prefer the continuous feature, one model, no selection. Say what the study can show (the
   direction and rough size of an association) and what it cannot (a threshold, independence from stage, a
   validated predictor).
7. Effect size with 95% CI and P for every claim; BH-FDR across the features or signatures tested.

## 4. Say what the result supports
An association in the discovery cohort is a hypothesis. The report's headline table (report stage, R10) sets
each finding's claim ceiling and its next decision: stop, report as exploratory, or advance to a named
validation cohort.

## 5. Route to the method
Read the pack skill or module page before writing code; the suggester lists them
(`python3 <plugin>/tools/bra_suggest.py --root <project>`).

| Need | Read |
|---|---|
| Kaplan-Meier, log-rank, Cox with PH diagnostics, RMST, competing risks | pack skill `bio-clinical-biostatistics-survival-analysis`; modules `km_logrank_survival`, `cox_lifelines` |
| Multi-feature prognostic model, prediction-grade evaluation | pack skill `bio-machine-learning-survival-analysis`; modules `penalized_cox_glmnet`, `random_survival_forest` |
| scikit-survival API | pack skill `scikit-survival` |
| Discrimination over time | module `time_dependent_roc` |
| Feature measured after the time origin | module `landmark_analysis` |
| Signature score per patient from bulk data | module `gsva_ssgsea_scoring` |
| Binary response | pack skill `bio-clinical-biostatistics-logistic-regression`; module `logistic_response_model` |
| Where might a threshold lie (exploratory only) | module `maxstat_cutpoint` |

Modules are in `<plugin>/modules/<id>/`. Scripts go under `scripts/`, pass lint, run through
`bra_registry.py run`, and their numbers are registered (analyze rules 2, 6 and 12).

Next: report. For prose and publication figures hand off to CRA with the frozen feature table and
`bra/feature_freeze.json`.
