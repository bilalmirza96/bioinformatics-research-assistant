# Synovial leukocyte composition

## Question

How do relative leukocyte abundances vary with synovitis? Decide whether to repeat the measurement in a prospective collection.

## Data and provenance

The acquisition ledger links each specimen to its patient and processing batch. Input hashes are recorded in the intake.

## Sample metadata

24 patients (12 per histology group), 13,398 recovered CD45-positive singlets across four leukocyte lineages.

## Design

One synovial specimen per patient. Mutually exclusive T, B, NK and myeloid gates partition the recovered live leukocytes.

## Skills used

| Stage | Skill | Script |
|---|---|---|
| Preparation | bio-flow-cytometry-gating-analysis | scripts/01_prepare.py |
| Estimation | bio-single-cell-differential-abundance | scripts/02_estimate.R |

## Pack gaps

No pack gaps.

## Methods

Use propeller on arcsine-square-root transformed proportions for four cell types, with patient as sample and histology as group. Adjust the moderated tests jointly with BH. For the prespecified T-cell summary, report the difference of patient mean percentages with a within-arm patient bootstrap interval (2,000 draws).

## Quality control

Specimen and library identifiers were reconciled to the acquisition ledger. Positive and negative calibration material was processed in each batch (results/controls.csv).

## Results

| Result | Planned | Ran (receipt id) | Verified (registry key) |
|---|---|---|---|
| T-cell percentage-point difference | yes | 02_estimate-20261217T110000Z | synovial_composition.estimate |

T-cell percentage-point difference 13.531 (95% CI 10.374 to 16.749) [synovial_composition.estimate]. The T-cell propeller BH-adjusted q was 1.06e-11.

## Sensitivity analyses

The percentage-point estimate weights patients equally. The propeller table gives both group means and adjusted tests for all four gates.

## Validation

Independent replication is pending. A second implementation was not run.

## Headline review

| Item | Entry |
|---|---|
| Finding | The mean T-cell share among recovered leukocytes was higher in inflamed synovium. |
| Effect (95% CI) | T-cell percentage-point difference 13.531 (95% CI 10.374 to 16.749) [synovial_composition.estimate] |
| Denominator | 24 patients (12 per histology group), 13,398 recovered CD45-positive singlets across four leukocyte lineages. |
| Strongest alternative explanation | A larger T-cell share can arise from reduced recovery of other leukocytes. |
| Positive control | The T-cell standard was recovered in the target gate in 94.4–95.1% of calibration events. |
| Negative control | Only 0.3–0.5% of unstained events crossed the calibration gate. |
| Claim ceiling | association |
| Method evidence | propeller: peer_reviewed |
| Second implementation | Not run. No paired implementation is catalogued for this endpoint. |
| Confidence | low - one implementation and no independent replication |
| Next decision | report as exploratory and repeat in a prospective collection |

## Limitations

Recovery and viability may vary by lineage. Absolute cells per tissue volume were unavailable, so the contrast concerns relative abundance.

## Reproducibility

Seed 42. Software versions: Python 3.13, pandas 2.3.3. R 4.6.2, speckle 1.12.0. Script order and input hashes are recorded in the run receipts.

## Files

- `results/recovery.csv`
- `results/controls.csv`
- `results/estimate.csv`
- `results/lineages.csv`
- `results/summary.json`
