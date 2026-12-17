# Mucosal histology across collections

## Question

Can a mucosal expression panel discriminate inflammatory histology in a separate study? Decide whether to repeat the measurement in a prospective collection.

## Data and provenance

The specimen ledger identifies each biopsy. The source matrix contains raw single-cell counts and acquisition lineage and doublet calls. Source hashes are recorded in the intake.

## Sample metadata

40 enrolled donors, 80 biopsy cores, 16 donors contributing one assessment score each. Inflamed histology was coded as case and histologically quiescent tissue as reference.

## Design

Two studies contributed donors. One collection was reserved in full for assessment.

## Skills used

| Stage | Skill | Script |
|---|---|---|
| QC | bio-single-cell-preprocessing | scripts/01_prepare.py |
| Estimation | bio-machine-learning-model-validation | scripts/02_estimate.R |

## Pack gaps

No pack gaps.

## Methods

Use four-fold donor-grouped cross-validation in Estuary to select the ridge penalty. Apply the fitted model once to Inlet and average core predictions within donor. Use 2,000 stratified patient bootstrap draws for the AUROC interval.

## Quality control

Singlets with at least 250 detected genes and mitochondrial fraction below 15% entered normalization. Analysis was restricted to the epithelial lineage.

## Results

| Result | Planned | Ran (receipt id) | Verified (registry key) |
|---|---|---|---|
| external-study AUROC | yes | 02_estimate-20261217T110000Z | mucosal_classifier.estimate |

external-study AUROC 0.906 (95% CI 0.719 to 1.000) [mucosal_classifier.estimate].

## Sensitivity analyses

The ridge penalty was selected within development folds. The external collection did not enter that selection.

## Validation

One untouched study (Inlet), with donors grouped within Estuary for penalty selection. A second implementation was not run.

## Headline review

| Item | Entry |
|---|---|
| Finding | The fixed mucosal panel discriminated histology in the held-out Inlet study. |
| Effect (95% CI) | external-study AUROC 0.906 (95% CI 0.719 to 1.000) [mucosal_classifier.estimate] |
| Denominator | 40 enrolled donors, 80 biopsy cores, 16 donors contributing one assessment score each. |
| Strongest alternative explanation | Capture chemistry may shift expression. Both collections used the same assay, but differences in histology mix remain possible. |
| Positive control | EPCAM mean log expression was 2.38 in the selected lineage and 0.34 in other lineages. |
| Negative control | RPLP0 means were similar in selected and other lineages (1.92 and 1.93). |
| Claim ceiling | association |
| Method evidence | glmnet 5.2 and pROC 1.19.1 (not in catalog as a project-specific workflow) |
| Confidence | low - one analysis implementation and limited independent evidence |
| Next decision | report as exploratory and repeat in a prospective collection |

## Limitations

Only one independent collection was assessed. The interval reflects uncertainty among its donors.

## Reproducibility

Seed 42. Python 3.11 with Scanpy 1.11, R 4.6.2 with glmnet 5.2 and pROC 1.19.1. Script order and input hashes are in the run receipts.

## Files

- `results/controls.csv`
- `results/features.csv`
- `results/partitions.csv`
- `results/predictions.csv`
- `results/estimate.csv`
- `results/summary.json`
