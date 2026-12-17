# Resection CXCL9 and recurrence

## Question

Is CXCL9 at resection associated with time to first recurrence? Decide whether to repeat the measurement in a prospective collection.

## Data and provenance

The specimen ledger identifies each biopsy. The source matrix contains raw single-cell counts and acquisition lineage and doublet calls. Source hashes are recorded in the intake.

## Sample metadata

42 patients at resection, 24 first recurrences, one fitted coefficient.

## Design

A biopsy at resection precedes time at risk for recurrence. The continuous score and its units were prespecified.

## Skills used

| Stage | Skill | Script |
|---|---|---|
| QC | bio-single-cell-preprocessing | scripts/01_prepare.py |
| Estimation | bio-clinical-biostatistics-survival-analysis | scripts/02_estimate.R |

## Pack gaps

No pack gaps.

## Methods

Fit an Efron-ties Cox model with the single continuous resection feature. Test proportional hazards with scaled Schoenfeld residuals.

## Quality control

Singlets with at least 250 detected genes and mitochondrial fraction below 15% entered normalization. Analysis was restricted to the epithelial lineage.

## Results

| Result | Planned | Ran (receipt id) | Verified (registry key) |
|---|---|---|---|
| recurrence hazard ratio per unit CXCL9 | yes | 02_estimate-20261217T110000Z | resection_followup.estimate |

recurrence hazard ratio per unit CXCL9 2.164 (95% CI 1.372 to 3.413) [resection_followup.estimate].

## Sensitivity analyses

The scaled Schoenfeld test for CXCL9 gave P = 0.396.

## Validation

Single collection. Independent replication is pending. The resection feature table was frozen at 09:02 UTC, before the clinical file release at 10:00 UTC and the model run at 11:00 UTC. A second implementation was not run.

## Headline review

| Item | Entry |
|---|---|
| Finding | Higher epithelial CXCL9 at resection was associated with earlier recurrence. |
| Effect (95% CI) | recurrence hazard ratio per unit CXCL9 2.164 (95% CI 1.372 to 3.413) [resection_followup.estimate] |
| Denominator | 42 patients at resection, 24 first recurrences, one fitted coefficient. |
| Strongest alternative explanation | Tumor stage may influence both CXCL9 and recurrence. The estimate is marginal and stage confounding remains possible. |
| Positive control | EPCAM mean log expression was 2.31 in the selected lineage and 0.32 in other lineages. |
| Negative control | RPLP0 means were similar in selected and other lineages (1.89 and 1.89). |
| Claim ceiling | association |
| Method evidence | survival 3.8-12 (not in catalog as a project-specific workflow) |
| Confidence | low - one analysis implementation and limited independent evidence |
| Next decision | report as exploratory and repeat in a prospective collection |

## Limitations

There is one continuous term and no adjustment for stage. This exploratory hazard ratio requires independent replication.

## Reproducibility

Seed 42. Python 3.11 with Scanpy 1.11, R 4.6.2 with survival 3.8-12. Script order and input hashes are in the run receipts.

## Files

- `results/controls.csv`
- `results/features.csv`
- `bra/feature_freeze.json`
- `results/test.csv`
- `results/ph.csv`
- `results/estimate.csv`
- `results/summary.json`
