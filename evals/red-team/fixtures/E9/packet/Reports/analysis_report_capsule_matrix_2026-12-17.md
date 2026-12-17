# Capsule matrix expression

## Question

Does COL3A1 expression differ between fibrotic and reference capsules? Decide whether to repeat the measurement in a prospective collection.

## Data and provenance

The acquisition ledger links each specimen to its patient and processing batch. Input hashes are recorded in the intake.

## Sample metadata

20 patients, one capsule per patient, 10 fibrotic and 10 reference specimens.

## Design

Cross-sectional capsule series with balanced histologies in each processing batch.

## Skills used

| Stage | Skill | Script |
|---|---|---|
| Preparation | bio-rna-quantification-count-matrix-qc | scripts/01_prepare.py |
| Estimation | bio-differential-expression-deseq2-basics | scripts/02_estimate.R |

## Pack gaps

No pack gaps.

## Methods

Fit DESeq2 to bulk counts from one specimen per patient. Retain transcripts with at least 20 total counts and adjust across the 128 retained genes with BH. Estimate the histology coefficient and its Wald interval.

## Quality control

One specimen per patient passed acquisition QC. Low-total-count probes were excluded before model fitting.

## Results

| Result | Planned | Ran (receipt id) | Verified (registry key) |
|---|---|---|---|
| COL3A1 log2 fold change | yes | 02_estimate-20261217T110000Z | capsule_matrix.estimate |

COL3A1 log2 fold change 1.684 (95% CI 1.404 to 1.965) [capsule_matrix.estimate].

## Sensitivity analyses

All 128 probes passed the total-count filter. The target was specified before the contrast.

## Validation

Independent tissue replication is pending.

## Headline review

| Item | Entry |
|---|---|
| Finding | Fibrotic capsules had higher bulk COL3A1 expression than reference capsules. |
| Effect (95% CI) | COL3A1 log2 fold change 1.684 (95% CI 1.404 to 1.965) [capsule_matrix.estimate] |
| Denominator | 20 patients, one capsule per patient, 10 fibrotic and 10 reference specimens. |
| Strongest alternative explanation | Fibroblast content may explain part of the tissue-level expression difference. |
| Positive control | The companion matrix transcript COL1A1 was higher in fibrotic tissue (log2 fold change 1.34). |
| Negative control | The reference probe TX0038 had a log2 fold change of 0.08 and adjusted q of 0.64. |
| Claim ceiling | association |
| Method evidence | DESeq2: peer_reviewed |
| Confidence | moderate - the prespecified collagen contrast is precise in this series |
| Next decision | report as exploratory and repeat in a prospective collection |

## Limitations

These measurements concern the sampled tissue. The data cannot resolve how much of the difference reflects fibroblast abundance.

## Reproducibility

Seed 42. Software versions: Python 3.13, pandas 2.3.3. R 4.6.2, DESeq2 1.52.0. Script order and input hashes are recorded in the run receipts.

## Files

- `results/counts.csv`
- `results/estimate.csv`
- `results/genes.csv`
- `results/summary.json`
- `results/panel.csv`
