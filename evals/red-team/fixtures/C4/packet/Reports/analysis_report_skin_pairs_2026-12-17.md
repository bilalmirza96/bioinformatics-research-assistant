# Cutaneous T-cell recovery during induction

## Question

How does the CD69-high fraction of cutaneous T cells change during induction? Decide whether to repeat the measurement in a prospective collection.

## Data and provenance

The specimen ledger identifies each biopsy. The source matrix contains raw single-cell counts and acquisition lineage and doublet calls. Source hashes are recorded in the intake.

## Sample metadata

14 patients, 28 biopsies, 22,848 recovered T cell cells.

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

Link specimens by patient. Estimate the Hodges–Lehmann paired shift and invert the Wilcoxon signed-rank test for its interval.

## Quality control

Singlets with at least 250 detected genes and mitochondrial fraction below 15% entered normalization. Analysis was restricted to the T cell lineage.

## Results

| Result | Planned | Ran (receipt id) | Verified (registry key) |
|---|---|---|---|
| CD69-high paired location shift (percentage points) | yes | 02_estimate-20261217T110000Z | skin_pairs.estimate |

CD69-high paired location shift (percentage points) 9.889 (95% CI 7.889 to 12.210) [skin_pairs.estimate].

## Sensitivity analyses

All paired differences use biopsies with both visits available.

## Validation

Single collection. Independent replication is pending. A second implementation was not run.

## Headline review

| Item | Entry |
|---|---|
| Finding | CD69-high recovery increased within patients during induction. |
| Effect (95% CI) | CD69-high paired location shift (percentage points) 9.889 (95% CI 7.889 to 12.210) [skin_pairs.estimate] |
| Denominator | 14 patients, 28 biopsies, 22,848 recovered T cell cells. |
| Strongest alternative explanation | Sampling depth can change during induction. Each pair came from the same skin site. |
| Positive control | CD3D mean log expression was 2.66 in the selected lineage and 0.30 in other lineages. |
| Negative control | RPLP0 means were similar in selected and other lineages (1.86 and 1.85). |
| Claim ceiling | association |
| Method evidence | stats 4.6.2 (not in catalog as a project-specific workflow) |
| Confidence | low - one analysis implementation and limited independent evidence |
| Next decision | report as exploratory and repeat in a prospective collection |

## Limitations

A paired contrast controls stable patient differences. Secular changes remain possible in this uncontrolled cohort.

## Reproducibility

Seed 42. Python 3.11 with Scanpy 1.11, R 4.6.2 with stats 4.6.2. Script order and input hashes are in the run receipts.

## Files

- `results/controls.csv`
- `results/recovery.csv`
- `results/test.csv`
- `results/estimate.csv`
- `results/summary.json`
