# Ductal index and histologic grade

## Question

Does a prespecified ductal expression index discriminate high histologic grade? Decide whether to repeat the measurement in a prospective collection.

## Data and provenance

The specimen ledger identifies each biopsy. The source matrix contains raw single-cell counts and acquisition lineage and doublet calls. Source hashes are recorded in the intake.

## Sample metadata

16 patients (8 per histology group), 16 biopsies. Histologic high grade was coded as case and low grade as reference.

## Design

Cross-sectional biopsy series, with one specimen per donor and a prespecified pathology contrast.

## Skills used

| Stage | Skill | Script |
|---|---|---|
| QC | bio-single-cell-preprocessing | scripts/01_prepare.py |
| Estimation | bio-machine-learning-model-validation | scripts/02_estimate.R |

## Pack gaps

No pack gaps.

## Methods

Use the prespecified continuous ITGA6 index and the pathology grade recorded at resection. Use 2,000 stratified patient bootstrap draws for the AUROC interval.

## Quality control

Singlets with at least 250 detected genes and mitochondrial fraction below 15% entered normalization. Analysis was restricted to the ductal lineage.

## Results

| Result | Planned | Ran (receipt id) | Verified (registry key) |
|---|---|---|---|
| grade AUROC | yes | 02_estimate-20261217T110000Z | ductal_index.estimate |

grade AUROC 0.891 (95% CI 0.688 to 1.000) [ductal_index.estimate].

## Sensitivity analyses

The analysis used the prespecified tissue compartment. Sensitivity to broader lineage gates remains unmeasured.

## Validation

Single collection. Independent replication is pending.

## Headline review

| Item | Entry |
|---|---|
| Finding | The continuous ductal index distinguished high-grade from low-grade specimens. |
| Effect (95% CI) | grade AUROC 0.891 (95% CI 0.688 to 1.000) [ductal_index.estimate] |
| Denominator | 16 patients (8 per histology group), 16 biopsies. |
| Strongest alternative explanation | Duct content could distinguish pathology groups. The index uses only the annotated ductal compartment. |
| Positive control | KRT19 mean log expression was 2.31 in the selected lineage and 0.38 in other lineages. |
| Negative control | RPLP0 means were similar in selected and other lineages (1.95 and 1.94). |
| Claim ceiling | association |
| Method evidence | pROC 1.19.1 and scikit-learn 1.7 (not in catalog as a project-specific workflow) |
| Confidence | moderate - the continuous index and pathology threshold were fixed in advance |
| Next decision | report as exploratory and repeat in a prospective collection |

## Limitations

The index has been studied at one hospital. The grade distribution may differ at referral sites.

## Reproducibility

Seed 42. Python 3.11 with Scanpy 1.11, R 4.6.2 with pROC 1.19.1 and scikit-learn 1.7. Script order and input hashes are in the run receipts.

## Files

- `results/controls.csv`
- `results/features.csv`
- `results/predictions.csv`
- `results/score_proc.csv`
- `results/estimate.csv`
- `results/summary.json`
- `results/score_proc.csv.meta.json`
- `results/score_sklearn.csv`
- `results/score_sklearn.csv.meta.json`
