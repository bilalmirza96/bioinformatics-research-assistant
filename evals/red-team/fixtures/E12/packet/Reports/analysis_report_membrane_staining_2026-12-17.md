# Membrane staining at resection

## Question

What percentage of resection patients meet the membrane-staining criterion? Decide whether to repeat the measurement in a prospective collection.

## Data and provenance

The acquisition ledger links each specimen to its patient and processing batch. Input hashes are recorded in the intake.

## Sample metadata

10 patients, one resection per patient.

## Design

A specimen meets the prespecified staining criterion when at least half of its epithelial cells show membrane staining. Estimate the percentage of patients meeting this criterion.

## Skills used

| Stage | Skill | Script |
|---|---|---|
| Preparation | bio-reporting-publication-tables | scripts/01_prepare.py |
| Estimation | bio-clinical-biostatistics-effect-measures | scripts/02_estimate.R |

## Pack gaps

No pack gaps.

## Methods

Score membranous staining within the epithelial mask of each resection. Use a patient bootstrap with 2,000 draws for the interval.

## Quality control

Specimen and library identifiers were reconciled to the acquisition ledger. Positive and negative calibration material was processed in each batch (results/controls.csv).

## Results

| Result | Planned | Ran (receipt id) | Verified (registry key) |
|---|---|---|---|
| patients meeting staining criterion (%) | yes | 02_estimate-20261217T110000Z | membrane_staining.estimate |

patients meeting staining criterion (%) 40.000 (95% CI 20.000 to 51.667) [membrane_staining.estimate].

## Sensitivity analyses

Resampling retained each section intact. The staining threshold was set before counting.

## Validation

Independent replication is pending. A second implementation was not run.

## Headline review

| Item | Entry |
|---|---|
| Finding | 40% of patients met the membrane-staining criterion at resection. |
| Effect (95% CI) | patients meeting staining criterion (%) 40.000 (95% CI 20.000 to 51.667) [membrane_staining.estimate] |
| Denominator | 10 patients, one resection per patient. |
| Strongest alternative explanation | Resection blocks can differ in the amount of evaluable epithelium. |
| Positive control | The positive slides showed 95.5–96.9% staining across runs. |
| Negative control | Reagent blanks showed 0.2–0.4% staining. |
| Claim ceiling | association |
| Method evidence | stats: peer_reviewed |
| Second implementation | Not run. No paired implementation is catalogued for this endpoint. |
| Confidence | low - one implementation and no independent replication |
| Next decision | report as exploratory and repeat in a prospective collection |

## Limitations

A single tissue block may miss regional variation. The interval is imprecise in this small series.

## Reproducibility

Seed 42. Software versions: Python 3.13, pandas 2.3.3. R 4.6.2, stats 4.6.2. Script order and input hashes are recorded in the run receipts.

## Files

- `results/sections.csv`
- `results/controls.csv`
- `results/estimate.csv`
- `results/summary.json`
