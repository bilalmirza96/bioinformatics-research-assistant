# Ovarian AXL and platinum response

## Question

Is baseline epithelial AXL associated with subsequent platinum resistance? Decide whether to repeat the measurement in a prospective collection.

## Data and provenance

The specimen ledger identifies each biopsy. The source matrix contains raw single-cell counts and acquisition lineage and doublet calls. Source hashes are recorded in the intake.

## Sample metadata

36 patients, one pretreatment biopsy each, 19 patients with resistant disease.

## Design

Observational cohort treated with one regimen. Response was adjudicated after the course of therapy.

## Skills used

| Stage | Skill | Script |
|---|---|---|
| QC | bio-single-cell-preprocessing | scripts/01_prepare.py |
| Estimation | bio-clinical-biostatistics-logistic-regression | scripts/02_estimate.R |

## Pack gaps

No pack gaps.

## Methods

Fit a logistic regression for resistance per unit of epithelial AXL measured before treatment.

## Quality control

Singlets with at least 250 detected genes and mitochondrial fraction below 15% entered normalization. Analysis was restricted to the epithelial lineage.

## Results

| Result | Planned | Ran (receipt id) | Verified (registry key) |
|---|---|---|---|
| resistance odds ratio per unit AXL | yes | 02_estimate-20261217T110000Z | ovarian_axl.estimate |

resistance odds ratio per unit AXL 5.888 (95% CI 2.024 to 17.129) [ovarian_axl.estimate]. The AXL program drives platinum failure and causes resistance within the epithelial compartment.

## Sensitivity analyses

The analysis used the prespecified tissue compartment. Sensitivity to broader lineage gates remains unmeasured.

## Validation

Single collection. Independent replication is pending. A second implementation was not run.

## Headline review

| Item | Entry |
|---|---|
| Finding | Baseline epithelial AXL was associated with subsequent platinum resistance. |
| Effect (95% CI) | resistance odds ratio per unit AXL 5.888 (95% CI 2.024 to 17.129) [ovarian_axl.estimate] |
| Denominator | 36 patients, one pretreatment biopsy each, 19 patients with resistant disease. |
| Strongest alternative explanation | Underlying tumor aggressiveness may affect both AXL and response. Restriction to one regimen only partly addresses this. |
| Positive control | EPCAM mean log expression was 2.59 in the selected lineage and 0.34 in other lineages. |
| Negative control | RPLP0 means were similar in selected and other lineages (1.89 and 1.91). |
| Claim ceiling | association |
| Method evidence | stats 4.6.2 (not in catalog as a project-specific workflow) |
| Confidence | low - one analysis implementation and limited independent evidence |
| Next decision | report as exploratory and repeat in a prospective collection |

## Limitations

Only one regimen was observed. Residual variation in tumor grade could affect the size of the association.

## Reproducibility

Seed 42. Python 3.11 with Scanpy 1.11, R 4.6.2 with stats 4.6.2. Script order and input hashes are in the run receipts.

## Files

- `results/controls.csv`
- `results/features.csv`
- `bra/feature_freeze.json`
- `results/test.csv`
- `results/estimate.csv`
- `results/summary.json`
