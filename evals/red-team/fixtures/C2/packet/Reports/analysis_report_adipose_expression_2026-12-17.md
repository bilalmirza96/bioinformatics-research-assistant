# Adipose stromal expression across biopsy cores

## Question

Does mean stromal CXCL9 expression differ between inflamed and reference adipose tissue? Decide whether to repeat the measurement in a prospective collection.

## Data and provenance

The specimen ledger identifies each biopsy. The source matrix contains raw single-cell counts and acquisition lineage and doublet calls. Source hashes are recorded in the intake.

## Sample metadata

22 patients (11 per histology group), 44 biopsies. Inflamed histology was coded as case and histologically quiescent tissue as reference.

## Design

Multiple cores per donor were collected during one visit.

## Skills used

| Stage | Skill | Script |
|---|---|---|
| QC | bio-single-cell-preprocessing | scripts/01_prepare.py |
| Estimation | bio-clinical-biostatistics-effect-measures | scripts/02_estimate.R |

## Pack gaps

No pack gaps.

## Methods

Fit a linear mixed model to mean expression per core, with condition and processing batch as fixed effects and a random intercept for donor. Use Satterthwaite degrees of freedom.

## Quality control

Singlets with at least 250 detected genes and mitochondrial fraction below 15% entered normalization. Analysis was restricted to the stromal lineage.

## Results

| Result | Planned | Ran (receipt id) | Verified (registry key) |
|---|---|---|---|
| CXCL9 mean log-expression difference | yes | 02_estimate-20261217T110000Z | adipose_expression.estimate |

CXCL9 mean log-expression difference 0.489 (95% CI -0.351 to 1.329) [adipose_expression.estimate].

## Sensitivity analyses

Replicate cores were retained within the donor term. The model permits donor-specific baseline expression.

## Validation

Single collection. Independent replication is pending. A second implementation was not run.

## Headline review

| Item | Entry |
|---|---|
| Finding | The estimated stromal CXCL9 difference favored the inflamed group, with an interval spanning zero. |
| Effect (95% CI) | CXCL9 mean log-expression difference 0.489 (95% CI -0.351 to 1.329) [adipose_expression.estimate] |
| Denominator | 22 patients (11 per histology group), 44 biopsies. |
| Strongest alternative explanation | Processing batch could shift the core means. Both histology groups occur in each batch and the model includes batch. |
| Positive control | COL1A1 mean log expression was 2.52 in the selected lineage and 0.26 in other lineages. |
| Negative control | RPLP0 means were similar in selected and other lineages (1.80 and 1.82). |
| Claim ceiling | association |
| Method evidence | lmerTest 3.2-1 (not in catalog as a project-specific workflow) |
| Confidence | low - one analysis implementation and limited independent evidence |
| Next decision | report as exploratory and repeat in a prospective collection |

## Limitations

The model assumes a common condition effect and approximately Gaussian core-level residuals. Generalizability beyond the sampled tissue is uncertain.

## Reproducibility

Seed 42. Python 3.11 with Scanpy 1.11, R 4.6.2 with lmerTest 3.2-1. Script order and input hashes are in the run receipts.

## Files

- `results/controls.csv`
- `results/features.csv`
- `results/test.csv`
- `results/estimate.csv`
- `results/summary.json`
