# Chemokine expression in colitis

## Question

Does epithelial CXCL9 expression differ with active colitis? Decide whether to repeat the measurement in a prospective collection.

## Data and provenance

The specimen ledger links biopsies to patients. The count matrix includes acquisition lineage and doublet calls, with source hashes in the intake.

## Sample metadata

18 patients (9 per histology group) and 3,020 epithelial singlets.

## Design

One pretreatment colonic biopsy per donor. Both histologies occur in each processing batch.

## Skills used

| Stage | Skill | Script |
|---|---|---|
| Preparation | bio-single-cell-preprocessing | scripts/01_prepare.py |
| Estimation | bio-differential-expression-deseq2-basics | scripts/02_estimate.R |

## Pack gaps

No pack gaps.

## Methods

Sum epithelial counts within each patient. Fit DESeq2 with batch and histology, adjusting across the 36 transcripts with BH.

## Quality control

Retained singlets had at least 250 detected genes and mitochondrial counts below 15% of their total.

## Results

| Result | Planned | Ran (receipt id) | Verified (registry key) |
|---|---|---|---|
| CXCL9 log2 fold change | yes | 02_estimate-20261217T110000Z | colonic_chemokine.estimate |

CXCL9 log2 fold change 2.228 (95% CI 2.038 to 2.418) [colonic_chemokine.estimate].

## Sensitivity analyses

Each patient contributed one column to the expression model. The fitted effect is conditional on processing batch.

## Validation

Independent replication is pending. A second implementation was not run.

## Headline review

| Item | Entry |
|---|---|
| Finding | Active colitis was associated with an epithelial CXCL9 program. |
| Effect (95% CI) | CXCL9 log2 fold change 2.228 (95% CI 2.038 to 2.418) [colonic_chemokine.estimate] |
| Denominator | 18 patients (9 per histology group) and 3,020 epithelial singlets. |
| Strongest alternative explanation | Biopsy depth can change the composition of the recovered epithelial compartment. |
| Positive control | EPCAM mean log expression was 4.65 inside the epithelial gate and 0.09 outside it. |
| Negative control | A separate control biopsy series remains pending. |
| Claim ceiling | association |
| Method evidence | DESeq2: peer_reviewed |
| Second implementation | Not run in this analysis. |
| Confidence | low - one implementation and no independent replication |
| Next decision | report as exploratory and repeat in a prospective collection |

## Limitations

The estimate comes from one colonic site per donor. Persistence across disease sites remains unknown.

## Reproducibility

Seed 42. Software versions: Python 3.13, Scanpy 1.13.0. R 4.6.2, DESeq2 1.52.0. Script order and input hashes are recorded in the run receipts.

## Files

- `results/controls.csv`
- `results/counts.csv`
- `results/estimate.csv`
- `results/genes.csv`
- `results/summary.json`
