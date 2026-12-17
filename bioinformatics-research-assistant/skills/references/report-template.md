# Omics analysis report template

File: `Reports/analysis_report_<slug>_YYYY-MM-DD.md`. The 15 `##` sections below are required, in this order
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
A published-code module fallback still leaves a pack gap. In Skills used, record
`Pack skill: none (gap); fallback: BRA module <id>` and disclose the search here, per `skill-routing.md`.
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

## 12. Headline review
One table per headline finding (`bra_gate.py report` R10 checks every row). Write the finding at its ceiling.
The red team attacks these tables; its changes are made in them.

| Item | Entry |
|---|---|
| Finding | SPP1-high macrophage fraction is higher after treatment (putative state) |
| Effect (95% CI) | paired difference 6.1 percentage points (95% CI 1.4 to 10.8), q = 0.03 [COMP.spp1.diff] |
| Denominator | 8 patients, 8 complete pairs; fraction of 4,212 recovered myeloid cells, not density per area |
| Strongest alternative explanation | Dissociation recovers macrophages better from treated, fibrotic tissue |
| Positive control | Known treatment-induced interferon genes rise in the same pseudobulk contrast |
| Negative control | Not run: the same contrast on housekeeping-gene scores should be null |
| Confidence | low - negative control pending and no external replication |
| Claim ceiling | putative state |
| Method evidence | sccoda_sccomp: peer_reviewed; tam_taxonomy scoring: not in catalog |
| Second implementation | not run - no twin for sccomp in crosscheck-pairs.json; a DISAGREE would cap confidence at low |
| Next decision | advance to multiplex immunofluorescence for SPP1 and CD68 on the paired blocks |

- Effect: the estimate with its 95% CI and registry key; "descriptive: ..." when nothing was estimated.
- Denominator: patients first. Say what the fraction is of (recovered cells of a lineage, or tissue area).
- Positive control: a result that must appear if the pipeline works. Negative control: one that must not.
  A control that was not run still names what it would be.
- Claim ceiling, exactly one of:
  - `putative state`: a marker or gene-program pattern. Markers used to name a state do not validate it.
  - `association`: a difference or correlation across patients. Treated-only or single-cohort data stop here.
  - `mechanism needs experiment`: the pattern suggests a mechanism; name the experiment that would test it.
  - `validated in independent cohort`: only with an external cohort in the design that shares no patient.
- Method evidence: each method's `evidence_level` from `methods-catalog.json`; a pack skill or project code
  with no module is "not in catalog". A preprint method is allowed and labelled.
- Next decision: `stop`, `report as exploratory`, or `advance to <named validation or experiment>`.

Wording rules for the whole report:
- A marker pattern supports a putative state, not a cell identity or function.
- Pathway enrichment is a pattern in genes, not pathway activation.
- Ligand and receptor co-expression motivates an experiment; it does not show signalling.
- A bulk signature association does not show which cell expresses the signature.
- "Practice-changing" is never the default conclusion of a discovery cohort.

## 13. Limitations
Including what each pack gap means for the result, and every `bra-lint: allow` exception.

## 14. Reproducibility
Seed 42; Python/R and package versions (from the run receipts); command order to re-run; git commit if any.

## 15. Files
Every output file and what it holds.
```
