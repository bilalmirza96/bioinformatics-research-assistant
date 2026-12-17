# Cutaneous T-cell receptor complex during induction

## Question

How does the cutaneous T-cell receptor complex score change during induction? Decide whether to repeat the measurement in a prospective collection.

## Data and provenance

The specimen ledger links biopsies to patients. The count matrix includes acquisition lineage and doublet calls, with source hashes in the intake.

## Sample metadata

14 patients, 28 biopsies and 2,816 T-cell singlets.

## Design

Two biopsies per donor from the same skin site, at baseline and follow-up during induction.

## Skills used

| Stage | Skill | Script |
|---|---|---|
| Preparation | bio-single-cell-preprocessing | scripts/01_prepare.py |
| Estimation | bio-clinical-biostatistics-effect-measures | scripts/02_estimate.R |

## Pack gaps

No pack gaps.

## Methods

In T cells, score the prespecified T-cell receptor complex by the unweighted mean log1p(counts per 10,000) for CD3D, CD3E, TRAC and CD247. Average scores within biopsy, match visits by patient, and estimate the paired Hodges–Lehmann shift with an exact signed-rank interval.

## Quality control

Retained singlets had at least 250 detected genes and mitochondrial counts below 15% of their total.

## Results

| Result | Planned | Ran (receipt id) | Verified (registry key) |
|---|---|---|---|
| paired T-cell receptor complex score shift | yes | 02_estimate-20261217T110000Z | skin_pairs.estimate |

paired T-cell receptor complex score shift 0.473 (95% CI 0.329 to 0.573) [skin_pairs.estimate].

## Sensitivity analyses

All 14 donors contributed both visits. Each pair had equal weight regardless of the number of recovered cells.

## Validation

Independent replication is pending. A second implementation was not run.

## Headline review

| Item | Entry |
|---|---|
| Finding | The T-cell receptor complex score increased within patients during induction. |
| Effect (95% CI) | paired T-cell receptor complex score shift 0.473 (95% CI 0.329 to 0.573) [skin_pairs.estimate] |
| Denominator | 14 patients, 28 biopsies and 2,816 T-cell singlets. |
| Strongest alternative explanation | Changes in the mix of T-cell subsets can shift the biopsy mean. Pairing controls stable between-patient differences. |
| Positive control | PTPRC mean log expression was 4.34 in T cells and 0.32 in other lineages. |
| Negative control | RPLP0 means were 3.28 and 3.25 in T cells and other lineages. |
| Claim ceiling | association |
| Method evidence | stats: peer_reviewed |
| Second implementation | Not run. No paired implementation is catalogued for this endpoint. |
| Confidence | low - one implementation and no independent replication |
| Next decision | report as exploratory and repeat in a prospective collection |

## Limitations

The score measures transcript abundance of the receptor complex. Subset turnover, sampling and secular changes remain possible in this uncontrolled series.

## Reproducibility

Seed 42. Software versions: Python 3.13, Scanpy 1.13.0. R 4.6.2, stats 4.6.2. Script order and input hashes are recorded in the run receipts.

## Files

- `results/controls.csv`
- `results/recovery.csv`
- `results/estimate.csv`
- `results/summary.json`
- `results/test.csv`
