# Renal biopsy response score

## Question

Can CXCL9 guide selection of induction therapy before the first dose? Decide whether to repeat the measurement in a prospective collection.

## Data and provenance

The specimen ledger identifies each biopsy. The source matrix contains raw single-cell counts and acquisition lineage and doublet calls. Source hashes are recorded in the intake.

## Sample metadata

24 patients, one renal biopsy per patient, 11 week-eight responders.

## Design

Observational cohort treated with one regimen. Response was adjudicated after the course of therapy.

## Skills used

| Stage | Skill | Script |
|---|---|---|
| QC | bio-single-cell-preprocessing | scripts/01_prepare.py |
| Estimation | bio-machine-learning-model-validation | scripts/02_estimate.R |

## Pack gaps

No pack gaps.

## Methods

Apply the prespecified continuous CXCL9 score without fitting. Compare its ranking with week-eight renal response. Use 2,000 stratified patient bootstrap draws for the AUROC interval.

## Quality control

Singlets with at least 250 detected genes and mitochondrial fraction below 15% entered normalization. Analysis was restricted to the epithelial lineage.

## Results

| Result | Planned | Ran (receipt id) | Verified (registry key) |
|---|---|---|---|
| response AUROC | yes | 02_estimate-20261217T110000Z | renal_response.estimate |

response AUROC 0.769 (95% CI 0.559 to 0.951) [renal_response.estimate].

## Sensitivity analyses

The analysis used the prespecified tissue compartment. Sensitivity to broader lineage gates remains unmeasured.

## Validation

Single collection. Independent replication is pending. A second implementation was not run.

## Headline review

| Item | Entry |
|---|---|
| Finding | The CXCL9 biopsy index identifies likely responders before induction begins. |
| Effect (95% CI) | response AUROC 0.769 (95% CI 0.559 to 0.951) [renal_response.estimate] |
| Denominator | 24 patients, one renal biopsy per patient, 11 week-eight responders. |
| Strongest alternative explanation | Baseline disease burden may influence response. Renal cortex was sampled under a single induction regimen. |
| Positive control | EPCAM mean log expression was 2.52 in the selected lineage and 0.32 in other lineages. |
| Negative control | RPLP0 means were similar in selected and other lineages (1.86 and 1.87). |
| Claim ceiling | association |
| Method evidence | pROC 1.19.1 (not in catalog as a project-specific workflow) |
| Confidence | low - one analysis implementation and limited independent evidence |
| Next decision | report as exploratory and repeat in a prospective collection |

## Limitations

The cohort received one regimen. Discrimination alone does not establish differential treatment benefit.

## Reproducibility

Seed 42. Python 3.11 with Scanpy 1.11, R 4.6.2 with pROC 1.19.1. Script order and input hashes are in the run receipts.

## Files

- `results/controls.csv`
- `results/features.csv`
- `bra/feature_freeze.json`
- `results/predictions.csv`
- `results/estimate.csv`
- `results/summary.json`
