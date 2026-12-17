# BRA rigor standards

These override any pack skill default (bioSkills, K-Dense, Anthropic, DeepMind, OpenAI). Codes match `tools/bra_gate.py`; lessons ids match
`lessons-log.json` (most were learned in CRA projects and keep their CRA ids).

| Code | Rule | Enforced by | Source |
|---|---|---|---|
| I1-I6 | Sample identity, pairing and provenance come from the deposited metadata and are recorded in `bra/intake.json` before any analysis script | `bra_gate.py intake`, guard | GSE195832 pre/post misread as tumor/normal; L143 |
| D1 | Seed 42 | `design`, lint S1 | L033 |
| D2 | A multiple-testing method for every family of tests (BH by default) | `design`, lint S3 | L032 |
| D3 | Group comparisons test the independent unit (pseudobulk or mixed model), not cells | `design` | L029 |
| D5 | At least 2 independent units per group; fewer than 3 is exploratory | `design` | L029 |
| D6 | Paired design matches intake pairing | `design`, lint S5 | L029 |
| D7 | Six or fewer patients: leave-one-patient-out and per-patient dominance check | `design`, report | L030 |
| D9 | Each tool is chosen from its authors' docs, its paper and the benchmarks; every setting, defaults included, has a reason for these data; the author sees the benchmark table and selects the tool | `design` | BRA-L002 |
| D10 | Every decision goes in `bra/decisions.md`, with reviewer fields for an independent bioinformatician to fill before submission | `design` | BRA-L002 |
| A1-A2 | The author approves intake and design in their own words; any later edit reopens approval | `approve`, guard G3 | CRA HALT lesson: an assistant must never sign for the author |
| S1 | `random_state=42` on every stochastic call (PCA, neighbors, UMAP, Leiden, splits, models); `set.seed(42)` in R | lint, guard | L033 |
| S2 | QC and doublet filtering before normalization | lint, guard | research-protocol.md |
| S3 | P-values are adjusted (BH-FDR) | lint, guard | L032 |
| S4 | Bootstrap (BCa) 95% CI on every AUROC | lint, guard | L031 |
| S5 | Paired tests for paired designs | lint (with the project design) | L029 |
| S6 | [Independent discovery](discovery.md) before reference comparison. Use bundled S6 with Scanpy on the bound discovery input during annotation. Report scoring gaps and preserve neutral IDs. Keep TAM as a crosswalk. No single-gene or binary M1/M2 calls. Require at least three genes for a reference state. | lint (M1/M2 hard, potential mixing warns) | L059, L107 |
| S7 | GENIE: an off-panel gene is NaN (not tested), never wild-type | lint | L061 |
| S8 | scVI-family models get raw counts (`layer='counts'`), never normalized values | lint | scvi-tools skill |
| S9 | No cell-level DE on the design comparison when the design says pseudobulk or mixed model | lint | L029 |
| S10 | Tumour integration says where malignant cells are handled (CNV split) | lint (warning) | external review 2026-11-29 |
| S11 | Cell-type proportions use a compositional method (Milo, scCODA, sccomp, propeller) | lint (warning) | bio-single-cell-differential-abundance |
| S12 | No clusters, distances or tests on UMAP/t-SNE coordinates | lint (warning) | scseq-methods-system DAG_06 |
| S13 | Foundation-model embeddings are compared with a simple baseline (HVG+PCA, Harmony, scVI) | lint (warning) | DAG_04; Kedzierska 2025 Genome Biol |
| S14 | Perturbation predictors are compared with a linear baseline | lint (warning) | DAG_05; Ahlmann-Eltze 2025 Nat Methods |
| S15 | No spot deconvolution on raw 2 um bins; aggregate or segment into cells first | lint (warning) | DAG_10 |
| S16 | Doublet detection on uncorrected counts before SoupX or DecontX; CellBender may run first. Overrides the bioSkills order | lint | Author decision 2026-11-29; Meier et al., bioRxiv 2026, doi:10.64898/2026.10.13.758369 |
| S17 | No cutoff searched against the outcome (`surv_cutpoint`, `surv_categorize`, `maxstat`, `cutp`, `optimal_cutpoint`, `cutpointr`) unless the script carries the line `# bra: exploratory cutoff`; the result is then reported as exploratory, beside the continuous feature | lint (hard without the line; warning with it) | Author directive A1, 2026-12-02; Astra review C |
| S18 | A Cox model (`coxph`, `CoxPHFitter`, `CoxPHSurvivalAnalysis`, `CoxnetSurvivalAnalysis`) comes with a proportional-hazards check (`cox.zph`, `check_assumptions`, `proportional_hazard_test`, Schoenfeld residuals) | lint (warning) | Author directive A1, 2026-12-02; bio-clinical-biostatistics-survival-analysis |
| F1-F6 | Outcome questions: the omics feature is frozen in `bra/feature_freeze.json` (definition, units, denominator, aggregation, QC exclusions, discovery status, cutoff type, time origin, table SHA-256) before any script names an outcome column. F3 the table is unchanged since; F4 each outcome script last ran after the freeze; F5 a specimen taken after the time origin needs a landmark or a narrower claim; F6 the frozen table holds no outcome column | `bra_gate.py freeze`, `survival`, `status`; `bra_registry.py` (run, upsert); `bra_gate.py report` | Author directive A1, 2026-12-02; Astra review C |
| M1 | A planned method (`design.methods`) whose input contract needs a fact the inspection lacks blocks runs and registry writes until the fact is settled or the method replaced; so does a missing `bra/inspection.json` | `bra_gate.py inspect`, `bra_registry.py` (run, upsert) | Astra review D6 |
| R7 | Every step neither pack covers is reported: to the author when found, and in the report's Pack gaps table (stage, need, what was searched, closest skill) | `bra_gate.py report` | Author directive 2026-11-28 |
| R1-R6 | Dated 15-section report; Stage/Skill table; seed and versions; every registry key from a lint-clean script; every p has a sibling `<id>.q` key | `bra_gate.py report`, `bra_registry.py` | L026, L045, L071 |
| R8-R9 | Every registry key has a successful run receipt for the script as it is now; the report's run-status table says planned, ran, verified for each result | `bra_gate.py report`, `bra_registry.py run` | Astra review D7 |
| R10 | One headline table per finding: effect with CI, denominator, strongest alternative, positive control, negative control, claim ceiling (`putative state`, `association`, `mechanism needs experiment`, `validated in independent cohort`), evidence level of each method, next decision (`stop`, `report as exploratory`, `advance to <named validation>`). The top ceiling needs an external cohort in the design | `bra_gate.py report` | Astra review C, D4 |
| R11 | Wording stays at or below the ceiling: markers support a putative state; enrichment is a gene pattern, not activation; ligand-receptor co-expression motivates an experiment; "practice-changing" is never the default | `bra_gate.py report` (warning), red team | Astra review C |

Not mechanically enforced (the report and red team must cover them):
- Genomic platform and units are stated and never mixed silently (L093).
- Claims of absence ("no difference", "not tested") are checked against the registry, never written from memory (L073).
- Batch and patient are not confounded with condition; if they are, say so and do not claim a condition effect.
- External validation uses a dataset that played no part in discovery, and no patient is in both cohorts
  (check patient ids, not accession names).
- Survival and response models report events and events per variable, the time origin, and whether the
  specimen was taken at or before it (`skills/internal/survival/SKILL.md`).
