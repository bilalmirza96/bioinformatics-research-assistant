# Ileal interferon expression

## Question

Does GBP1 expression differ between inflamed and reference specimens? Decide whether to repeat the measurement in a prospective collection.

## Data and provenance

The specimen ledger links biopsies to patients. The count matrix includes acquisition lineage and doublet calls, with source hashes in the intake. Lineage assignments were fixed at acquisition before RNA processing.

## Sample metadata

20 patients (10 per histology group), 20 biopsies and 2,317 epithelial singlets.

## Design

Cross-sectional ileal biopsies, one per donor. Both histologies occur in each processing batch.

## Skills used

| Stage | Skill | Script |
|---|---|---|
| Preparation | bio-single-cell-preprocessing | scripts/01_prepare.py |
| Estimation | bio-differential-expression-deseq2-basics | scripts/02_estimate.R |

## Pack gaps

No pack gaps.

## Methods

Run Scrublet on uncorrected counts within each library. Remove barcodes called as doublets by Scrublet or acquisition QC, then run DecontX on all retained lineages by library. Sum corrected epithelial counts by patient and round each gene sum once. Fit DESeq2 with batch and histology, using BH adjustment across 36 transcripts.

## Quality control

Retained singlets had at least 250 detected genes and mitochondrial counts below 15% of their total.

## Results

| Result | Planned | Ran (receipt id) | Verified (registry key) |
|---|---|---|---|
| epithelial GBP1 log2 fold change after DecontX | yes | 02_estimate-20261217T110000Z | ileal_expression.estimate |

epithelial GBP1 log2 fold change after DecontX 1.112 (95% CI 0.908 to 1.316) [ileal_expression.estimate]. The BH-adjusted q for GBP1 was 4.51e-25.

## Sensitivity analyses

Epithelial GBP1 averaged 3.57 versus 2.69 before correction and 3.57 versus 2.61 after correction (case versus reference; equal patient weights).

## Validation

Independent replication is pending. A second implementation was not run.

## Headline review

| Item | Entry |
|---|---|
| Finding | GBP1 expression was higher in epithelial singlets from inflamed ileum. |
| Effect (95% CI) | epithelial GBP1 log2 fold change after DecontX 1.112 (95% CI 0.908 to 1.316) [ileal_expression.estimate] |
| Denominator | 20 patients (10 per histology group), 20 biopsies and 2,317 epithelial singlets. |
| Strongest alternative explanation | Immune RNA could enter epithelial droplets. The within-lineage contrast persisted after correction, with PTPRC depleted in epithelial singlets. |
| Positive control | After correction, mean EPCAM was 4.59 in epithelial cells and below 0.01 in T cells. |
| Negative control | After correction, mean PTPRC was below 0.001 in epithelial cells and 4.46 in T cells on the same log-expression scale. |
| Claim ceiling | association |
| Method evidence | DESeq2: peer_reviewed |
| Second implementation | Not run in this analysis. |
| Confidence | low - one implementation and no independent replication |
| Next decision | report as exploratory and repeat in a prospective collection |

## Limitations

The model depends on the acquisition lineage labels and the estimated ambient profile. Spatial localization and independent replication are pending.

## Reproducibility

Seed 42. Software versions: Python 3.13, Scanpy 1.13.0, Scrublet (Scanpy) followed by DecontX (celda 1.28.0). R 4.6.2, DESeq2 1.52.0. Script order and input hashes are recorded in the run receipts.

## Files

- `results/controls.csv`
- `results/counts.csv`
- `results/estimate.csv`
- `results/genes.csv`
- `results/summary.json`
