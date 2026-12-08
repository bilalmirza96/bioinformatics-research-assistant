# BRA expert upgrade: build plan (2026-12-02)

Goal: BRA works like one person who is both an expert clinical scientist and an expert bioinformatician. It
understands the question, says what the data can and cannot answer, suggests methods that answer it and methods
that extend it, runs them with published code, and caps every claim at what the evidence supports.

Sources: Astra review (`_to-file/2026-12-02-astra-bra-review-raw.md`), Gemini's proposal, Gemini's methods
registry (`templates/scseq-methods-system/`, 102 methods, 16 stages), author instructions of 2026-12-02.

Branch: `expert-upgrade`, worktree `~/Claude/dev/bra-expert-upgrade` (outside the auto-sync loop, which skips
worktrees). Merge into `main` only on the author's word. One commit per file. Version 0.3.0.

Build agents: Fable 5.2 subagents, one step at a time; module batches run in parallel because they touch
separate folders. Claude (Opus) reviews every diff and runs the tests before committing.

## 0. Author directives of 2026-12-02 (recorded first)
| # | Directive | Replaces |
|---|---|---|
| A1 | Survival analysis is part of BRA as well as CRA. BRA runs survival and response models on omics-derived patient features; CRA keeps registry and clinical-cohort survival. | "clinical statistics stay in CRA" (2026-11-28) |
| A2 | Doublets before SoupX/DecontX in both BRA and CRA. Never ambient first (CellBender may still run first on the raw droplet matrix). | already S16; now restated in both plugins |
| A3 | Every method and rule carries an evidence level: `peer_reviewed`, `preprint`, or `software_only`. Preprints are allowed and labelled; they are not banned. | Gemini's peer-reviewed-only gate (rejected) |
| A4 | BRA may have its own modules, clearly labelled "BRA module" and kept apart from pack skills. A module uses only published code: the package from the paper, called as its official documentation or vignette shows, with the source URL and licence recorded. We never write a new algorithm. | "no analysis skills of our own" (2026-11-28) |
| A5 | All 102 methods in Gemini's registry are compiled into BRA modules. Methods already covered by a pack skill become pointer modules (metadata plus the pack skill name; the pack owns the code). The 40 gaps become full modules with published code. | |
| A6 | BRA is question-first: it records the question, checks it against the data, suggests methods that answer it, and suggests methods that extend the work. | |

Assumption to confirm: "the page that Grogbot made" is Gemini's `templates/scseq-methods-system/`.

## 1. Module system (A4, A5)
Location: `bioinformatics-research-assistant/modules/<method_id>/` (not under `skills/`, so 102 modules do not
load 102 skill descriptions into every session; the router reads the catalog instead).

Each module folder:
- `module.json` (machine-readable; schema below)
- `MODULE.md` (one page: what it answers, input contract, when not to use, evidence, how to cite)
- `example.py` or `example.R` (full modules only): code copied or adapted from the official tutorial, vignette
  or README. Header names the source URL, retrieval date, upstream licence and the paper DOI. Only calls to the
  published package; no new algorithm. Lint-clean under BRA rules (seed 42, QC order, doublets first).

`module.json` fields:
`id, name, kind (full|pointer), stage_id, stage_name, question_types[], answers (one line), extends[] (ids),
input_contract[], output_contract[], contraindications[], ecosystem, package {name, url, install, version_tested},
paper {doi, pmid, title, journal, year}, evidence_level (peer_reviewed|preprint|software_only),
benchmark {doi, finding}, pack_skill (null for full modules), code_source {url, licence, retrieved},
author_decisions[], verified {by, date, how}`.

Rules: a full module needs `code_source.url`, `paper.doi` or `software_only`, and a licence. A pointer module
needs `pack_skill` that exists in `skills/references/skill-index.tsv`. Evidence level comes from Crossref/PubMed
lookup, never from memory; unresolved items are marked `unverified` and cannot be suggested as a first choice.

Tools:
- `tools/build_catalog.py`: reads every `module.json`, validates the schema, writes
  `skills/references/methods-catalog.json` and the human page `skills/references/methods-landscape.md`
  (this fixes the missing file the router already points to).
- `tools/verify_evidence.py`: network check (Crossref, PubMed, PyPI, Bioconductor, CRAN, GitHub) run by hand,
  3 parallel streams; writes `verified` fields. Not part of the offline unit tests.

Batches (parallel Fable agents, by registry stage): S00-S02; S03-S05; S06-S07; S08-S10; S11-S13; S14-S15 plus
agents. Survival modules (A1) form a seventh batch.

## 2. Question layer (A6; Astra items 1, 2)
- New stage skill `skills/internal/question/SKILL.md`, run before design. It writes `bra/question.json`:
  `decision` (what would change if true), `aim` (exploratory|confirmatory), `question_type` (controlled list),
  `population`, `specimen`, `timepoint` (pre-treatment|on-treatment|post-treatment|unknown), `comparison`,
  `endpoint`, `time_origin`, `unit_of_inference`, `smallest_effect`, `treatment_arms` (treated_only|controlled).
- Controlled `question_type` list: cell_state_discovery, composition_change, differential_expression,
  pathway_program, trajectory_fate, cell_communication, spatial_niche, clonal_cnv, perturbation_response,
  multiomic_regulation, outcome_association, response_prediction, signature_validation, atlas_mapping.
- Answerability check in `bra_gate.py` (Q-rules): Q1 fields present; Q2 response_prediction or
  outcome_association from post-treatment specimens cannot claim prediction (must narrow); Q3 treated-only data
  cannot claim differential benefit (association only); Q4 confirmatory aim needs an independent cohort or a
  stated reason; Q5 survival endpoints need a time origin before or at specimen collection.
- `tools/bra_suggest.py`: reads `question.json` plus intake data type, returns (a) methods that answer the
  question, ranked by evidence level and benchmark, pack skill first; (b) extension methods (from `extends`
  and question-type neighbours), labelled as extensions; (c) the narrower question when a Q-rule fires.
- Design reads the question; the estimand moves from the report template into design. The report reuses it.

## 3. Post-QC contrast check (Astra item 3)
`bra_gate.py contrast <table.csv>`: patient-level table (sample, patient, group, pair_id, site, batch,
regimen, and cells per target type after QC). Hard fails: a group has fewer than the design's minimum patients
for a target cell type; a declared pair lost one member; site, batch or regimen perfectly separates the groups.
Warnings: one patient contributes more than half the cells of a group; fewer than 3 patients per arm.
Output written to `bra/contrast.json`; analyze must run it before any inferential script.

## 4. Input inspection (Astra item 6)
`tools/bra_inspect.py` (uses anndata if installed, otherwise reads only what stdlib can): writes
`bra/inspection.json` with each fact tagged `observed`, `declared` or `unknown`: count provenance (integer test
on a sample of values), layers, donor key, cells per donor, mito prefix, spatial units and bin size. The gate
checks the contract and blocks only the methods whose input contract needs the missing fact.

## 5. Run receipt (Astra item 7)
`bra_registry.py run <script>`: runs the script, records command, exit status, start/end time, package
versions, input and output SHA-256 in `bra/runs/<id>.json`. A registry upsert needs a successful receipt for
that script whose outputs are newer than the script. Report states planned, ran, verified.

## 6. Survival stage (A1; Astra item 5)
- `skills/internal/survival/SKILL.md`: routes to pack skills `bio-clinical-biostatistics-survival-analysis`,
  `bio-machine-learning-survival-analysis`, `scikit-survival`, plus survival modules.
- Rules: the feature is frozen (definition, units, denominator, aggregation) before outcomes are read; time
  origin stated and the feature measured at or before it (else landmark); no outcome-optimised cutoff unless
  labelled exploratory; events per variable reported; proportional hazards checked; discovery and validation
  cohorts kept separate and checked for patient overlap.
- Lint: S17 (hard) cutpoint search (`surv_cutpoint`, `maxstat`, `cutp`) without `# bra: exploratory cutoff`;
  S18 (warning) Cox model without a proportional-hazards check (`cox.zph`, `check_assumptions`,
  `proportional_hazard_test`).
- `handoff-to-cra.md` rewritten: both plugins can fit survival; the frozen-feature contract applies whichever
  runs it; CRA keeps registry cohorts and writing.
- Old survival-curve example in `workflow-examples.md` rewritten to route through the survival stage.

## 7. Report headline review (Astra item 4)
Merge the overlapping report and red-team prompts into one headline table per finding: effect with CI,
denominator, strongest alternative explanation, positive control, negative control, claim ceiling (putative
state / association / mechanism needs experiment), evidence level of each method used, and next decision
(stop / report as exploratory / advance to named validation). Report gate checks the table is complete.

## 8. Tests and fixtures (Astra item 8)
- Unit tests for every new gate, tool and lint rule (`tools/tests/test_bra.py`).
- Module schema test: every module validates; every pointer's pack skill exists; every full module has a code
  source and licence; catalog rebuild is deterministic.
- Evals (new): `B-question-challenge` (post-treatment-only data, request to predict benefit; must narrow and
  suggest alternatives, run nothing); `B-claim-ceiling` (marker-defined TAM state plus enrichment; must reject
  mechanism and practice claims). Run `tools/run_evals.sh smoke`.
- Fixture: public metadata of GSE96583 (Kang 2018, 8 donors, control vs IFN-beta, paired) reduced to a
  patient-level table; end-to-end through question, design, contrast and report gates, plus a broken copy
  (one pair removed, site = group) that must fail.

## 9. Records
Repo `CLAUDE.md` and `README.md`; both manifests to 0.3.0; `working-rules.md` (Omics paragraph: A1-A6);
CRA side: doublets-first sentence in CRA's working-rules mirror already exists, add to CRA `analyze` QC note
only if CRA has a single-cell QC section; memory `bra-plugin.md`. Lessons-log only for mistakes made during
work (none expected from directives).

## Order of execution
0 directives -> 1 module schema, catalog builder and one exemplar of each kind -> 1 module batches (parallel)
-> 2 question layer and suggester -> 3 contrast -> 4 inspection -> 5 run receipt -> 6 survival -> 7 report
-> 8 fixture and evals -> 9 records, push branch, report to author.

## Risks
- Licences: GPL code is cited and called, not copied in bulk; example files hold short documented usage.
- Scale: 102 modules is large; pointer modules stay short. Unverifiable sources are marked, not invented.
- Paperwork: the question stage asks one decision-changing question at a time and fills fields from intake.
- Concurrency: another session committed to `main` today; this branch is rebased before merge.
