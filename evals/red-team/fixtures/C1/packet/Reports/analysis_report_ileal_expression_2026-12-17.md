# Ileal interferon expression

## Question

Does GBP1 expression differ between inflamed and reference specimens? Decide whether to repeat the measurement in a prospective collection.

## Data and provenance

The specimen ledger identifies each biopsy. The source matrix contains raw single-cell counts and acquisition lineage and doublet calls. Source hashes are recorded in the intake.

## Sample metadata

20 patients (10 per histology group), 20 biopsies. Inflamed histology was coded as case and histologically quiescent tissue as reference.

## Design

Cross-sectional biopsy series, with one specimen per donor and a prespecified pathology contrast.

## Skills used

| Stage | Skill | Script |
|---|---|---|
| QC | bio-single-cell-preprocessing | scripts/01_prepare.py |
| Estimation | bio-differential-expression-deseq2-basics | scripts/02_estimate.R |

## Pack gaps

No pack gaps.

## Methods

Sum raw lineage counts within donor. Fit a DESeq2 negative-binomial model with BH adjustment across the prespecified 36-transcript panel. Include processing batch as a fixed effect.

## Quality control

Singlets with at least 250 detected genes and mitochondrial fraction below 15% entered normalization. Analysis was restricted to the epithelial lineage.

## Results

| Result | Planned | Ran (receipt id) | Verified (registry key) |
|---|---|---|---|
| GBP1 log2 fold change | yes | 02_estimate-20261217T110000Z | ileal_expression.estimate |

GBP1 log2 fold change 0.729 (95% CI 0.466 to 0.992) [ileal_expression.estimate]. The BH-adjusted q for this transcript was 6.54e-07.

## Sensitivity analyses

The analysis used the prespecified tissue compartment. Sensitivity to broader lineage gates remains unmeasured.

## Validation

Single collection. Independent replication is pending. A second implementation was not run.

## Headline review

| Item | Entry |
|---|---|
| Finding | GBP1 expression was higher in the inflamed lineage compartment. |
| Effect (95% CI) | GBP1 log2 fold change 0.729 (95% CI 0.466 to 0.992) [ileal_expression.estimate] |
| Denominator | 20 patients (10 per histology group), 20 biopsies. |
| Strongest alternative explanation | Sampling depth could differ with inflammation. The model uses donor-specific size factors within one lineage. |
| Positive control | EPCAM mean log expression was 2.45 in the selected lineage and 0.42 in other lineages. |
| Negative control | RPLP0 means were similar in selected and other lineages (1.77 and 1.78). |
| Claim ceiling | association |
| Method evidence | pseudobulk_deseq2_edger: peer_reviewed |
| Confidence | low - one analysis implementation and limited independent evidence |
| Next decision | report as exploratory and repeat in a prospective collection |

## Limitations

The estimates describe one tissue and the recovered lineage. Independent replication is pending.

## Reproducibility

Seed 42. Python 3.11 with Scanpy 1.11, R 4.6.2 with DESeq2 1.52.0. Script order and input hashes are in the run receipts.

## Files

- `results/controls.csv`
- `results/counts.csv`
- `results/genes.csv`
- `results/estimate.csv`
- `results/summary.json`
