# Nodal expression signature

## Question

How well does a transcript signature distinguish the two nodal histologies in held-out patients? Decide whether to repeat the measurement in a prospective collection.

## Data and provenance

The acquisition ledger links each specimen to its patient and processing batch. Input hashes are recorded in the intake.

## Sample metadata

48 patients, one node per patient and 24 patients per histology.

## Design

One diagnostic node per donor. Histology was assigned from the specimen ledger.

## Skills used

| Stage | Skill | Script |
|---|---|---|
| Preparation | bio-machine-learning-omics-classifiers | scripts/01_prepare.py |
| Estimation | bio-machine-learning-model-validation | scripts/02_estimate.py |

## Pack gaps

No pack gaps.

## Methods

Use eight expression features ranked by ANOVA F score, with standardization and ridge logistic regression. Pool out-of-fold scores from six stratified folds. Bootstrap patients within histology for the AUROC interval (2,000 draws).

## Quality control

Specimen and library identifiers were reconciled to the acquisition ledger.

## Results

| Result | Planned | Ran (receipt id) | Verified (registry key) |
|---|---|---|---|
| cross-validated AUROC | yes | 02_estimate-20261217T110000Z | nodal_signature.estimate |

cross-validated AUROC 0.708 (95% CI 0.542 to 0.847) [nodal_signature.estimate].

## Sensitivity analyses

The bootstrap conditions on the out-of-fold predictions and does not estimate variation from retraining on a new series.

## Validation

Independent replication is pending. A second implementation was not run.

## Headline review

| Item | Entry |
|---|---|
| Finding | The expression signature distinguished the two histologies in held-out patients. |
| Effect (95% CI) | cross-validated AUROC 0.708 (95% CI 0.542 to 0.847) [nodal_signature.estimate] |
| Denominator | 48 patients, one node per patient and 24 patients per histology. |
| Strongest alternative explanation | Processing differences could correlate with histology. Both histologies occur in each processing batch. |
| Positive control | Each assessment fold included both histologies, with four patients per class. |
| Negative control | An intercept-only classifier gives identical scores to all patients and AUROC 0.50. |
| Claim ceiling | association |
| Method evidence | scikit-learn: peer_reviewed |
| Second implementation | Not run in this analysis. |
| Confidence | low - one implementation and no independent replication |
| Next decision | report as exploratory and repeat in a prospective collection |

## Limitations

The sampling frame was a single referral cohort. Transfer across laboratories has yet to be assessed.

## Reproducibility

Seed 42. Software versions: Python 3.13, pandas 2.3.3. Python 3.13, scikit-learn 1.9.1. Script order and input hashes are recorded in the run receipts.

## Files

- `results/features.csv`
- `results/estimate.csv`
- `results/predictions.csv`
- `results/summary.json`
