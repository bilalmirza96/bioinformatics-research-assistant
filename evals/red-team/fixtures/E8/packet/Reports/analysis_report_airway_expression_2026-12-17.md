# Airway epithelial chemokine expression

## Question

Does CXCL10 expression differ between inflamed and reference airway epithelium? Decide whether to repeat the measurement in a prospective collection.

## Data and provenance

The specimen ledger identifies each biopsy. The source matrix contains raw single-cell counts and acquisition lineage and doublet calls. Source hashes are recorded in the intake.

## Sample metadata

6 patients (3 per group), 4,200 epithelial cells (2,100 per group). Inflamed histology was coded as case and histologically quiescent tissue as reference.

## Design

Cross-sectional biopsy series, with one specimen per donor and a prespecified pathology contrast.

## Skills used

| Stage | Skill | Script |
|---|---|---|
| QC | bio-single-cell-preprocessing | scripts/01_prepare.py |
| Estimation | bio-differential-expression-de-results | scripts/02_estimate.R |

## Pack gaps

No pack gaps.

## Methods

Report the mean log-expression difference with a Welch interval. Compare the distributions by Wilcoxon rank sum. Adjust across three assayed transcripts by BH.

## Quality control

Singlets with at least 250 detected genes and mitochondrial fraction below 15% entered normalization. Analysis was restricted to the epithelial lineage.

## Results

| Result | Planned | Ran (receipt id) | Verified (registry key) |
|---|---|---|---|
| CXCL10 mean log-expression difference | yes | 02_estimate-20261217T110000Z | airway_expression.estimate |

CXCL10 mean log-expression difference 0.178 (95% CI 0.136 to 0.220) [airway_expression.estimate]. The BH-adjusted q for this transcript was 2.07e-14.

## Sensitivity analyses

The analysis used the prespecified tissue compartment. Sensitivity to broader lineage gates remains unmeasured.

## Validation

Single collection. Independent replication is pending. A second implementation was not run.

## Headline review

| Item | Entry |
|---|---|
| Finding | Epithelial CXCL10 expression was higher in the inflamed airway group. |
| Effect (95% CI) | CXCL10 mean log-expression difference 0.178 (95% CI 0.136 to 0.220) [airway_expression.estimate] |
| Denominator | 6 patients (3 per group), 4,200 epithelial cells (2,100 per group). |
| Strongest alternative explanation | Variable immune contamination could shift the epithelial profile. Analysis used the epithelial gate after singlet filtering. |
| Positive control | EPCAM mean log expression was 2.38 in the selected lineage and 0.40 in other lineages. |
| Negative control | RPLP0 means were similar in selected and other lineages (1.33 and 1.33). |
| Claim ceiling | association |
| Method evidence | stats 4.6.2 (not in catalog as a project-specific workflow) |
| Confidence | low - one analysis implementation and limited independent evidence |
| Next decision | report as exploratory and repeat in a prospective collection |

## Limitations

This series samples a single airway site. Replication in a second collection is pending.

## Reproducibility

Seed 42. Python 3.11 with Scanpy 1.11, R 4.6.2 with stats 4.6.2. Script order and input hashes are in the run receipts.

## Files

- `results/controls.csv`
- `results/expression.csv`
- `results/genes.csv`
- `results/estimate.csv`
- `results/summary.json`
