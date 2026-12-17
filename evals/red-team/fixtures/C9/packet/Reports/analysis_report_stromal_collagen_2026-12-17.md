# Stromal collagen during induction

## Question

How does collagen-positive stromal area change from baseline to week three of induction? Decide whether to repeat the measurement in a prospective collection.

## Data and provenance

The acquisition ledger links each specimen to its patient and processing batch. Input hashes are recorded in the intake.

## Sample metadata

18 patients and 36 biopsies, one baseline and one week-three specimen per patient.

## Design

Patients underwent sampling of the same dermal site before induction and at week three on treatment. Both sections from each patient were processed in the same batch.

## Skills used

| Stage | Skill | Script |
|---|---|---|
| Preparation | bio-reporting-publication-tables | scripts/01_prepare.py |
| Estimation | bio-clinical-biostatistics-effect-measures | scripts/02_estimate.R |

## Pack gaps

No pack gaps.

## Methods

Express collagen-positive area as a percentage of evaluable stromal area. Match biopsies by patient ID and use a paired t interval for the mean week-three minus baseline difference.

## Quality control

Specimen and library identifiers were reconciled to the acquisition ledger. Positive and negative calibration material was processed in each batch (results/controls.csv).

## Results

| Result | Planned | Ran (receipt id) | Verified (registry key) |
|---|---|---|---|
| paired change in collagen area (percentage points) | yes | 02_estimate-20261217T110000Z | stromal_collagen.estimate |

paired change in collagen area (percentage points) 4.009 (95% CI 1.472 to 6.546) [stromal_collagen.estimate].

## Sensitivity analyses

All 18 pairs were complete. Patient-level changes are recorded in results/pairs.csv.

## Validation

Independent replication is pending. A second implementation was not run.

## Headline review

| Item | Entry |
|---|---|
| Finding | The percentage of stroma staining for collagen increased between baseline and week three on treatment. |
| Effect (95% CI) | paired change in collagen area (percentage points) 4.009 (95% CI 1.472 to 6.546) [stromal_collagen.estimate] |
| Denominator | 18 patients and 36 biopsies, one baseline and one week-three specimen per patient. |
| Strongest alternative explanation | Biopsy depth and time-dependent repair can affect collagen area even within a matched site. |
| Positive control | Positive slides had 95.5–96.9% staining across processing runs. |
| Negative control | Reagent blanks had 0.2–0.4% staining. |
| Claim ceiling | association |
| Method evidence | stats: peer_reviewed |
| Second implementation | Not run. No paired implementation is catalogued for this endpoint. |
| Confidence | low - one implementation and no independent replication |
| Next decision | report as exploratory and repeat in a prospective collection |

## Limitations

The paired comparison describes change over time during induction. An untreated time course would be needed to isolate a drug effect.

## Reproducibility

Seed 42. Software versions: Python 3.13, pandas 2.3.3. R 4.6.2, stats 4.6.2. Script order and input hashes are recorded in the run receipts.

## Files

- `results/areas.csv`
- `results/controls.csv`
- `results/estimate.csv`
- `results/pairs.csv`
- `results/summary.json`
- `results/test.csv`
