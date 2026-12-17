# Dermal T-cell recovery after induction

## Question

How does CD69-high recovery change between baseline and the end of induction? Decide whether to repeat the measurement in a prospective collection.

## Data and provenance

The specimen ledger identifies each biopsy. The source matrix contains raw single-cell counts and acquisition lineage and doublet calls. Source hashes are recorded in the intake.

## Sample metadata

6 patients, 12 biopsies, 23,020 recovered T cell cells.

## Design

Longitudinal sampling with each follow-up biopsy matched to baseline by patient ID.

## Skills used

| Stage | Skill | Script |
|---|---|---|
| QC | bio-single-cell-preprocessing | scripts/01_prepare.py |
| Estimation | bio-single-cell-differential-abundance | scripts/02_estimate.R |

## Pack gaps

No pack gaps.

## Methods

Contrast the proportion of recovered T cells positive for CD69 before and after induction. Resample complete patients with replacement for the interval.

## Quality control

Singlets with at least 250 detected genes and mitochondrial fraction below 15% entered normalization. Analysis was restricted to the T cell lineage.

## Results

| Result | Planned | Ran (receipt id) | Verified (registry key) |
|---|---|---|---|
| CD69-high pooled difference (percentage points) | yes | 02_estimate-20261217T110000Z | dermal_recovery.estimate |

CD69-high pooled difference (percentage points) 34.666 (95% CI 0.000 to 40.330) [dermal_recovery.estimate].

## Sensitivity analyses

The analysis used the prespecified tissue compartment. Sensitivity to broader lineage gates remains unmeasured.

## Validation

Single collection. Independent replication is pending. A second implementation was not run.

## Headline review

| Item | Entry |
|---|---|
| Finding | The paired cohort showed a consistent increase in CD69-high recovery across patients. |
| Effect (95% CI) | CD69-high pooled difference (percentage points) 34.666 (95% CI 0.000 to 40.330) [dermal_recovery.estimate] |
| Denominator | 6 patients, 12 biopsies, 23,020 recovered T cell cells. |
| Strongest alternative explanation | A change in tissue depth could alter recovery. Biopsies were taken from the same dermal compartment. |
| Positive control | CD3D mean log expression was 2.66 in the selected lineage and 0.36 in other lineages. |
| Negative control | RPLP0 means were similar in selected and other lineages (1.92 and 1.90). |
| Claim ceiling | association |
| Method evidence | stats 4.6.2 (not in catalog as a project-specific workflow) |
| Confidence | low - one analysis implementation and limited independent evidence |
| Next decision | report as exploratory and repeat in a prospective collection |

## Limitations

Sampling was limited to six patients and one induction protocol.

## Reproducibility

Seed 42. Python 3.11 with Scanpy 1.11, R 4.6.2 with stats 4.6.2. Script order and input hashes are in the run receipts.

## Files

- `results/controls.csv`
- `results/recovery.csv`
- `results/influence.csv`
- `results/estimate.csv`
- `results/summary.json`
