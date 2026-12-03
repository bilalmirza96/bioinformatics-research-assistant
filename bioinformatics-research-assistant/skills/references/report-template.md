# Omics analysis report template

File: `Reports/analysis_report_<slug>_YYYY-MM-DD.md`. The 14 `##` sections below are required, in this order
(`bra_gate.py report` checks them). Every number traces to `Reports/OMICS_RESULTS_REGISTRY.json`.

```markdown
# <Title> - analysis report, YYYY-MM-DD

## 1. Question
Copied, not rewritten: the question and aim from `bra/question.json` (the narrowed claim when one was written,
and why the wider claim cannot be made); the estimand from `bra/design.json` (`estimand`: comparison, unit,
population, endpoint); the intended decision.

## 2. Data and provenance
Datasets (accession, assay, chemistry, organism), raw files with sha256, where they were copied from.

## 3. Sample metadata
Samples and patients per group (n patients, n samples, n cells), pairing, the metadata field each label came from.

## 4. Design
Unit of analysis, test level, comparison, multiplicity method, small-cohort sensitivity, validation plan;
the author's approval dates and words (from bra/approvals/question.json and bra/approvals/design.json).

## 5. Skills used
| Stage | Script | Skill | Tool / package | Deviation from the skill and why |
|---|---|---|---|---|
| 1 QC | scripts/01_qc.py | bio-single-cell-preprocessing | scanpy 1.12 | none |

## 6. Pack gaps
Every stage marked `none (gap)` above: the step neither bioSkills nor K-Dense covers. Always present; write
"No pack gaps" when every stage has a skill.
| Stage | What was needed | Searched | Closest skill and why it does not fit |
|---|---|---|---|
| 4 Velocity on spliced/unspliced | RNA velocity with ... | grep "velocity|scvelo" skill-index.tsv | scvelo (K-Dense) covers X, not Y |

## 7. Methods
Per stage, with parameters that matter.

## 8. Quality control
Cells/genes before and after each filter, doublet rate, per-sample QC, batch structure. The post-QC contrast
check (`bra/contrast.json`): patients and cells per group for each target cell type, and every warning.

## 9. Results
Run status first: one row per result. Planned = in the approved design. Ran = the receipt id from `bra/runs/`
(`bra_registry.py run`), or "not run". Verified = its registry key, or "no". Every registry key appears once (a
`.q` key goes with its result). A row that did not run stays in the table and has no number below it.
| Result | Planned | Ran (receipt id) | Verified (registry key) |
|---|---|---|---|
| CD8 T cell DE, post vs pre | yes (design.methods: pseudobulk_deseq2_edger) | 03_de-20261202T101502Z | DE.cd8.log2fc |
| Trajectory of exhausted CD8 | yes | not run | no |

Each finding: effect size, 95% CI, P, q (BH-FDR), n patients; registry key in brackets.

## 10. Sensitivity analyses
Leave-one-patient-out, alternative thresholds, per-patient dominance; what changed.

## 11. Validation
External or internal validation results, or why there is none.

## 12. Limitations
Including what each pack gap means for the result, and every `bra-lint: allow` exception.

## 13. Reproducibility
Seed 42; Python/R and package versions (from the run receipts); command order to re-run; git commit if any.

## 14. Files
Every output file and what it holds.
```
