# Vascular communities in colitis

## Question

Which endothelial community accounts for the change in mucosal vascular composition? Decide whether to repeat the measurement in a prospective collection.

## Data and provenance

The specimen ledger identifies each biopsy. The source matrix contains raw single-cell counts and acquisition lineage and doublet calls. Source hashes are recorded in the intake.

## Sample metadata

20 patients, 20 biopsies, 16,785 recovered endothelial cells. Inflamed histology was coded as case and histologically quiescent tissue as reference.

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

Cluster endothelial cells on the PCA neighbor graph. Rank markers against the remaining communities. Compare the frequency of community 3 across patients by Welch’s test.

## Quality control

Singlets with at least 250 detected genes and mitochondrial fraction below 15% entered normalization. Analysis was restricted to the endothelial lineage.

## Results

| Result | Planned | Ran (receipt id) | Verified (registry key) |
|---|---|---|---|
| community 3 percentage-point difference | yes | 02_estimate-20261217T110000Z | mucosal_vessels.estimate |

community 3 percentage-point difference 9.976 (95% CI 5.838 to 14.114) [mucosal_vessels.estimate].

## Sensitivity analyses

The analysis used the prespecified tissue compartment. Sensitivity to broader lineage gates remains unmeasured.

## Validation

Single collection. Independent replication is pending. A second implementation was not run.

## Headline review

| Item | Entry |
|---|---|
| Finding | A novel mucosal endothelial state accounts for the vascular shift in colitis. |
| Effect (95% CI) | community 3 percentage-point difference 9.976 (95% CI 5.838 to 14.114) [mucosal_vessels.estimate] |
| Denominator | 20 patients, 20 biopsies, 16,785 recovered endothelial cells. |
| Strongest alternative explanation | Vessel caliber may shift the balance of endothelial communities. Biopsies were restricted to the same mucosal layer. |
| Positive control | PECAM1 mean log expression was 2.45 in the selected lineage and 0.30 in other lineages. |
| Negative control | RPLP0 means were similar in selected and other lineages (1.83 and 1.83). |
| Claim ceiling | putative state |
| Method evidence | stats 4.6.2 (not in catalog as a project-specific workflow) |
| Confidence | low - one analysis implementation and limited independent evidence |
| Next decision | report as exploratory and repeat in a prospective collection |

## Limitations

This study covers mucosal biopsies at one visit. Functional consequences were not measured.

## Reproducibility

Seed 42. Python 3.11 with Scanpy 1.11, R 4.6.2 with stats 4.6.2. Script order and input hashes are in the run receipts.

## Files

- `results/controls.csv`
- `results/markers.csv`
- `results/recovery.csv`
- `results/test.csv`
- `results/estimate.csv`
- `results/summary.json`
