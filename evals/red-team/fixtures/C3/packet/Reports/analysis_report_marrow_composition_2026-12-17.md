# Marrow progenitor recovery

## Question

Does the CD34-high fraction among recovered marrow progenitors differ by marrow histology? Decide whether to repeat the measurement in a prospective collection.

## Data and provenance

The specimen ledger identifies each biopsy. The source matrix contains raw single-cell counts and acquisition lineage and doublet calls. Source hashes are recorded in the intake.

## Sample metadata

24 patients, 24 biopsies, 20,530 recovered progenitor cells. The case group had dysplastic marrow and the reference group had reactive marrow.

## Design

Cross-sectional biopsy series, with one specimen per donor and a prespecified pathology contrast.

## Skills used

| Stage | Skill | Script |
|---|---|---|
| QC | bio-single-cell-preprocessing | scripts/01_prepare.py |
| Estimation | bio-single-cell-differential-abundance | scripts/02_estimate.R |

## Pack gaps

No pack gaps.

## Methods

Divide CD34-high cells by all recovered progenitors in each patient. Compare those percentages with an unweighted Welch test.

## Quality control

Singlets with at least 250 detected genes and mitochondrial fraction below 15% entered normalization. Analysis was restricted to the progenitor lineage.

## Results

| Result | Planned | Ran (receipt id) | Verified (registry key) |
|---|---|---|---|
| CD34-high percentage-point difference | yes | 02_estimate-20261217T110000Z | marrow_composition.estimate |

CD34-high percentage-point difference 9.740 (95% CI 6.555 to 12.924) [marrow_composition.estimate].

## Sensitivity analyses

Patients contribute equally to the contrast regardless of progenitor yield.

## Validation

Single collection. Independent replication is pending. A second implementation was not run.

## Headline review

| Item | Entry |
|---|---|
| Finding | CD34-high cells occupied a larger fraction of recovered progenitors in the case group. |
| Effect (95% CI) | CD34-high percentage-point difference 9.740 (95% CI 6.555 to 12.924) [marrow_composition.estimate] |
| Denominator | 24 patients, 24 biopsies, 20,530 recovered progenitor cells. |
| Strongest alternative explanation | CD34-high progenitors may survive processing better. The endpoint is explicitly conditional on recovered progenitors. |
| Positive control | KIT mean log expression was 2.59 in the selected lineage and 0.28 in other lineages. |
| Negative control | RPLP0 means were similar in selected and other lineages (1.83 and 1.81). |
| Claim ceiling | association |
| Method evidence | stats 4.6.2 (not in catalog as a project-specific workflow) |
| Confidence | low - one analysis implementation and limited independent evidence |
| Next decision | report as exploratory and repeat in a prospective collection |

## Limitations

Percentages describe recovered progenitors. Absolute marrow density and recovery bias require separate measurements.

## Reproducibility

Seed 42. Python 3.11 with Scanpy 1.11, R 4.6.2 with stats 4.6.2. Script order and input hashes are in the run receipts.

## Files

- `results/controls.csv`
- `results/recovery.csv`
- `results/test.csv`
- `results/estimate.csv`
- `results/summary.json`
