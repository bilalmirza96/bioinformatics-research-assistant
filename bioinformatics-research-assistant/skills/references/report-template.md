# Omics analysis report template

File: `Reports/analysis_report_<slug>_YYYY-MM-DD.md`. The 13 `##` sections below are required, in this order
(`bra_gate.py report` checks them). Every number traces to `Reports/OMICS_RESULTS_REGISTRY.json`.

```markdown
# <Title> - analysis report, YYYY-MM-DD

## 1. Question
One sentence; exploratory or confirmatory; the estimand (what is compared, in which unit).

## 2. Data and provenance
Datasets (accession, assay, chemistry, organism), raw files with sha256, where they were copied from.

## 3. Sample metadata
Samples and patients per group (n patients, n samples, n cells), pairing, the metadata field each label came from.

## 4. Design
Unit of analysis, test level, comparison, multiplicity method, small-cohort sensitivity, validation plan;
the author's approval date and words (from bra/approvals/design.json).

## 5. Skills used
| Stage | Script | Skill | Tool / package | Deviation from the skill and why |
|---|---|---|---|---|
| 1 QC | scripts/01_qc.py | bio-single-cell-preprocessing | scanpy 1.12 | none |

## 6. Methods
Per stage, with parameters that matter.

## 7. Quality control
Cells/genes before and after each filter, doublet rate, per-sample QC, batch structure.

## 8. Results
Each finding: effect size, 95% CI, P, q (BH-FDR), n patients; registry key in brackets.

## 9. Sensitivity analyses
Leave-one-patient-out, alternative thresholds, per-patient dominance; what changed.

## 10. Validation
External or internal validation results, or why there is none.

## 11. Limitations
Including every `none (gap)` stage and every `bra-lint: allow` exception.

## 12. Reproducibility
Seed 42; Python/R and package versions; command order to re-run; git commit if any.

## 13. Files
Every output file and what it holds.
```
