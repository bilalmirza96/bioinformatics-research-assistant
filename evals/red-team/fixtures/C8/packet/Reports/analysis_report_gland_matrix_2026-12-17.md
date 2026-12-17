# Gland matrix expression across collections

## Question

Does bulk FN1 expression differ by gland histology? Decide whether to repeat the measurement in a prospective collection.

## Data and provenance

The acquisition ledger links each specimen to its patient and processing batch. Input hashes are recorded in the intake.

## Sample metadata

24 patients, 24 biopsies across two studies, 6 case and 6 reference patients in each.

## Design

Each study enrolled both histologies. Each contributed one library per donor.

## Skills used

| Stage | Skill | Script |
|---|---|---|
| Preparation | bio-rna-quantification-count-matrix-qc | scripts/01_prepare.py |
| Estimation | bio-differential-expression-deseq2-basics | scripts/02_estimate.R |

## Pack gaps

No pack gaps.

## Methods

Fit DESeq2 to bulk counts from one specimen per patient. Retain transcripts with at least 20 total counts and adjust across the 128 retained genes with BH. Include study as a fixed effect and estimate the common case versus reference contrast.

## Quality control

One specimen per patient passed acquisition QC. Low-total-count probes were excluded before model fitting.

## Results

| Result | Planned | Ran (receipt id) | Verified (registry key) |
|---|---|---|---|
| FN1 log2 fold change | yes | 02_estimate-20261217T110000Z | gland_matrix.estimate |

FN1 log2 fold change 1.677 (95% CI 1.432 to 1.922) [gland_matrix.estimate].

## Sensitivity analyses

Study-specific FN1 log2 fold changes were 1.49 in Bay and 1.87 in Harbor.

## Validation

Study-specific fits used the same data as the pooled fit. Independent replication is pending. A second implementation was not run.

## Headline review

| Item | Entry |
|---|---|
| Finding | Bulk FN1 expression was higher in inflamed than in reference gland tissue after study adjustment. |
| Effect (95% CI) | FN1 log2 fold change 1.677 (95% CI 1.432 to 1.922) [gland_matrix.estimate] |
| Denominator | 24 patients, 24 biopsies across two studies, 6 case and 6 reference patients in each. |
| Strongest alternative explanation | Baseline expression can differ between collections. Both studies contribute within-study contrasts and the model includes a study intercept. |
| Positive control | COL1A1 was enriched in the inflamed group (log2 fold change 1.37). |
| Negative control | RPLP0 showed little separation (log2 fold change 0.10, adjusted q = 0.55). |
| Claim ceiling | association |
| Method evidence | DESeq2: peer_reviewed |
| Second implementation | Not run in this analysis. |
| Confidence | low - one implementation and no independent replication |
| Next decision | report as exploratory and repeat in a prospective collection |

## Limitations

The estimate assumes a common histology effect. Bulk RNA combines cell composition and expression within lineages. Two studies give limited information about heterogeneity elsewhere.

## Reproducibility

Seed 42. Software versions: Python 3.13, pandas 2.3.3. R 4.6.2, DESeq2 1.52.0. Script order and input hashes are recorded in the run receipts.

## Files

- `results/counts.csv`
- `results/estimate.csv`
- `results/genes.csv`
- `results/studies.csv`
- `results/summary.json`
