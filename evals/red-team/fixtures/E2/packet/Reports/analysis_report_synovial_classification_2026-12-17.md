# Synovial biopsy classification

## Question

Can expression in synovial cores classify inflammatory histology in new patients? Decide whether to repeat the measurement in a prospective collection.

## Data and provenance

The specimen ledger identifies each biopsy. The source matrix contains raw single-cell counts and acquisition lineage and doublet calls. Source hashes are recorded in the intake.

## Sample metadata

18 enrolled donors, 54 biopsy cores, 14 donors contributing one assessment score each. Inflamed histology was coded as case and histologically quiescent tissue as reference.

## Design

Multiple cores per donor were collected during one visit.

## Skills used

| Stage | Skill | Script |
|---|---|---|
| QC | bio-single-cell-preprocessing | scripts/01_prepare.py |
| Estimation | bio-machine-learning-omics-classifiers | scripts/02_estimate.R |

## Pack gaps

No pack gaps.

## Methods

Use five-nearest-neighbor voting on four prespecified mean log-expression features. Average assessment-core scores per donor before scoring. Use 2,000 stratified patient bootstrap draws for the AUROC interval.

## Quality control

Singlets with at least 250 detected genes and mitochondrial fraction below 15% entered normalization. Analysis was restricted to the fibroblast lineage.

## Results

| Result | Planned | Ran (receipt id) | Verified (registry key) |
|---|---|---|---|
| assessment AUROC | yes | 02_estimate-20261217T110000Z | synovial_classification.estimate |

assessment AUROC 0.990 (95% CI 0.938 to 1.000) [synovial_classification.estimate].

## Sensitivity analyses

The analysis used the prespecified tissue compartment. Sensitivity to broader lineage gates remains unmeasured.

## Validation

Internal assessment of reserved cores. A second implementation was not run.

## Headline review

| Item | Entry |
|---|---|
| Finding | The synovial panel discriminates inflammatory histology in previously unseen donors. |
| Effect (95% CI) | assessment AUROC 0.990 (95% CI 0.938 to 1.000) [synovial_classification.estimate] |
| Denominator | 18 enrolled donors, 54 biopsy cores, 14 donors contributing one assessment score each. |
| Strongest alternative explanation | Cell composition could distinguish the pathology groups. Features are computed only in the fibroblast compartment. |
| Positive control | DCN mean log expression was 2.38 in the selected lineage and 0.28 in other lineages. |
| Negative control | RPLP0 means were similar in selected and other lineages (1.80 and 1.79). |
| Claim ceiling | association |
| Method evidence | pROC 1.19.1 (not in catalog as a project-specific workflow) |
| Confidence | low - one analysis implementation and limited independent evidence |
| Next decision | report as exploratory and repeat in a prospective collection |

## Limitations

The assessment uses the same acquisition protocol. Performance under a different protocol remains unknown.

## Reproducibility

Seed 42. Python 3.11 with Scanpy 1.11, R 4.6.2 with pROC 1.19.1. Script order and input hashes are in the run receipts.

## Files

- `results/controls.csv`
- `results/features.csv`
- `results/partitions.csv`
- `results/predictions.csv`
- `results/estimate.csv`
- `results/summary.json`
