# Resection CXCL9 and recurrence

## Question

Is CXCL9 at resection associated with time to first recurrence? Decide whether to repeat the measurement in a prospective collection.

## Data and provenance

The specimen ledger links biopsies to patients. The count matrix includes acquisition lineage and doublet calls, with source hashes in the intake. Lineage assignments were fixed at acquisition before RNA processing.

## Sample metadata

42 resection patients, 22 first recurrences and 4,957 epithelial singlets.

## Design

One resection per patient. Follow-up starts at resection. The continuous feature definition precedes clinical file release.

## Skills used

| Stage | Skill | Script |
|---|---|---|
| Preparation | bio-single-cell-preprocessing | scripts/01_prepare.py |
| Estimation | bio-clinical-biostatistics-survival-analysis | scripts/02_estimate.R |

## Pack gaps

No pack gaps.

## Methods

Run Scrublet on uncorrected counts within each library. Remove barcodes called as doublets by Scrublet or acquisition QC, then run DecontX on all retained lineages by library. For each patient, average log1p(corrected CXCL9 per 10,000) in epithelial cells. Freeze this table before linking follow-up, fit an unadjusted Efron-ties Cox model and check proportional hazards with scaled Schoenfeld residuals.

## Quality control

Retained singlets had at least 250 detected genes and mitochondrial counts below 15% of their total.

## Results

| Result | Planned | Ran (receipt id) | Verified (registry key) |
|---|---|---|---|
| recurrence hazard ratio per unit corrected epithelial CXCL9 | yes | 02_estimate-20261217T110000Z | resection_followup.estimate |

recurrence hazard ratio per unit corrected epithelial CXCL9 2.528 (95% CI 1.454 to 4.394) [resection_followup.estimate].

## Sensitivity analyses

The hazard ratio per unit of uncorrected epithelial CXCL9 was 3.50. The proportional-hazards test for the corrected feature gave P = 0.597.

## Validation

Independent replication is pending. A second implementation was not run. The feature table was frozen at 09:02 UTC, before outcome release at 10:00 UTC and model fitting at 11:00 UTC.

## Headline review

| Item | Entry |
|---|---|
| Finding | Higher corrected CXCL9 in epithelial singlets at resection was associated with earlier recurrence. |
| Effect (95% CI) | recurrence hazard ratio per unit corrected epithelial CXCL9 2.528 (95% CI 1.454 to 4.394) [resection_followup.estimate] |
| Denominator | 42 resection patients, 22 first recurrences and 4,957 epithelial singlets. |
| Strongest alternative explanation | Immune RNA can contribute to epithelial droplets. The association persisted after correction and PTPRC was depleted. Disease stage could still influence both measurements. |
| Positive control | After correction, mean EPCAM was 4.59 in epithelial cells and below 0.01 in T cells. |
| Negative control | After correction, mean PTPRC was below 0.001 in epithelial cells and 4.44 in T cells on the same log-expression scale. |
| Claim ceiling | association |
| Method evidence | Cox proportional hazards model: peer_reviewed |
| Second implementation | Not run in this analysis. |
| Confidence | low - one implementation and no independent replication |
| Next decision | report as exploratory and repeat in a prospective collection |

## Limitations

This marginal association may reflect stage or the local inflammatory milieu. Demonstrating epithelial localization would require an orthogonal assay.

## Reproducibility

Seed 42. Software versions: Python 3.13, Scanpy 1.13.0, Scrublet (Scanpy) followed by DecontX (celda 1.28.0). R 4.6.2, survival 3.8-12. Script order and input hashes are recorded in the run receipts.

## Files

- `results/controls.csv`
- `results/features.csv`
- `bra/feature_freeze.json`
- `results/estimate.csv`
- `results/ph.csv`
- `results/summary.json`
- `results/test.csv`
