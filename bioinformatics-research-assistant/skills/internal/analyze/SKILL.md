---
name: analyze
description: BRA analysis stage - BioMedAgent's plan, code, execute loop with methods from the linked skill packs, scripts under scripts/, lint before every run.
---

# analyze

For population or programme discovery, read [independent discovery](../../references/discovery.md) first.
Defer fine-state taxonomy lookup and previous fine labels until findings are frozen. For subsequent
comparison, annotation or a reference-only request, use `<plugin>/skills/internal/taxonomy/SKILL.md`.

Precondition: `python3 <plugin>/tools/bra_gate.py status --root <project>` exits 0. If not, go back to intake
or design; the guard blocks `scripts/` runs until it does.

## Engine
For an approved multi-step workflow, read `<plugin>/skills/references/research-operations.md`. The workflow
controller defaults to preview; explicit execution must remain within the existing approved design and
budget. Never launch it during a no-analysis/no-compute task. It is unvalidated code, not a certified
unattended service. On failure, preserve the result and explain the cause; do not change scientific
parameters to obtain a favorable result. Updated inputs invalidate dependent conclusions via provenance.

Follow `biomedagent-engine.md` (this folder) Phases 1-3: classify, refine, check memory
(`references/memory-log.json`), shortlist skills from `<plugin>/skills/references/skill-index.tsv`, read their
SKILL.md files, design the staged workflow (each stage names its `Skill:`), code, test, execute, summarize.
Start from a `bio-workflows-*` template when one matches the whole analysis.

## BRA rules on top of the engine
1. **Scripts, not inline code.** Each stage is `scripts/NN_<step>.py` (or `.R`), reading the previous
   stage's files and writing to `data/processed/`, `Reports/` and `figures/`. Results that will be reported
   are written by a script to a JSON in `Reports/`.
2. **Lint before running.** `python3 <plugin>/tools/bra_gate.py lint --root <project> scripts/NN_<step>.py`.
   The guard runs the same lint and refuses a failing script. Rules S1-S18 are in
   `<plugin>/skills/references/rigor-standards.md`. Use `# bra-lint: allow Sx <reason>` only when the rule
   truly does not apply, and repeat the reason in the report. Then run it with a receipt (rule 12).
3. **Seeds 42, QC before normalization, pseudobulk or mixed models for group tests, BH-FDR on every family of
   p-values, bootstrap CIs on every AUROC, paired tests for paired designs, independent discovery before annotation,
   reference scoring through the post-freeze `bra_discovery.reconcile(..., score_inputs=...)` adapter (at least 3 genes per state), GENIE panel coverage. No cutoff
   searched against an outcome unless the script says `# bra: exploratory cutoff` (S17); a Cox model comes with
   a proportional-hazards check (S18).**
4. **Contrast check after QC, before any inferential script.** When QC is done, a script writes one
   patient-level table (CSV): `sample, patient, group, pair_id, site, batch, regimen`, then one column per
   target cell type holding its cells after QC. `group` holds the design's comparison groups. Then run
   `python3 <plugin>/tools/bra_gate.py contrast --root <project> <table.csv>` (writes `bra/contrast.json`).
   It stops (C1-C3) when a group has fewer patients with cells than the design's `min_patients_per_group`, a
   declared pair lost a member, a patient repeats across independent arms, or study, site, batch
   or regimen perfectly separates groups overall or among cells of a target. A single patient
   sustaining overlap warrants review (C3). BRA also warns (C4, C5)
   when one patient gives more than half a group's cells or an arm has fewer than 3 patients. On a hard
   finding do not run DE, composition, correlation or any other test: show the author the table and go back
   to design (a narrower contrast, another cell type, or descriptive work). Batch correction does not repair
   site = group. A known, accepted overlap is recorded in `design.contrast_exceptions`
   (`[{"factor": "site", "reason": "..."}]`), which reopens the design approval. Re-run the check when QC or
   the design changes. The registry refuses results without a passing check for patient-level designs.
5. **Small cohorts** (six or fewer patients): per-patient contribution to each cell pool, and leave-one-patient-out
   for every headline result (L030).
6. **Register as you go**, not at the end (L071): after each stage that yields a reported number,
   `python3 <plugin>/tools/bra_registry.py --root <project> upsert-batch --from Reports/results_<stage>.json`.
   Each payload carries `id`, `label`, `value`, `ci`, `p`, `n` (patients, not cells), `analysis_id`,
   `script`, `source_file`, `source_key`, `date`, `reason`. The registry refuses a result whose script has no
   successful run receipt (rule 12). A tested result also gets a sibling key
   `<id>.q` holding its BH-FDR q (the CRA registry schema has no q field; the report gate checks the pair).
7. **Claims come from outputs.** Report numbers read from the stage's output file, never from memory or a
   draft. The run receipt (rule 12) already ties each registered result to a completed run, so a fresh re-run
   per stage is not needed; re-run once before the report only when inputs or code changed after the receipt.
8. **Figures for publication** go to CRA `visualize` (House Figure Style) with the registered values;
   exploratory plots may use the skill's defaults in `figures/exploratory/`.
9. **Pack skill first, then a BRA module; gaps are always reported.** Follow
   `<plugin>/skills/references/skill-routing.md`. When no pack skill covers a step, tell the
   author immediately what was searched and why the closest candidates do not fit, even if a module fits.
   Then look in `<plugin>/skills/references/methods-landscape.md` for a full module. If one fits, read
   `<plugin>/modules/<id>/MODULE.md` and its example, and mark the stage `Skill: BRA module <id>` with its
   evidence level. If none fits, tell the author at once, in the workflow you present for approval before
   coding: the step, what you searched for in the index and the catalog, and the closest skill or module and
   why it does not fit. The stage is written as project code in `scripts/` from the tool authors' own docs,
   marked `Skill: none (gap)`, and listed in the report's Pack gaps section (`bra_gate.py report` R7 fails
   otherwise). BRA never writes a new algorithm (author directive A4, 2026-12-02).
10. **Memory.** After a successful run append the pattern to `references/memory-log.json` (skills used,
   failures and fixes).
11. **Check each method's inputs before running it.** For every planned method that is a catalog module
   (`design.methods`, or the module behind the stage's skill):
   `python3 <plugin>/tools/bra_gate.py inspect --root <project> --method <module id>`. It compares the module's
   `input_contract` with `bra/inspection.json` (intake step 4). A method is blocked (M1) only when its own
   contract needs a fact that is unknown or not met: raw counts, a donor key or enough donors, spatial
   coordinates, a bin size. Do not run a blocked method and do not work around it (no "assume the matrix is
   counts"). Settle the fact from a source and inspect again, or tell the author and offer the descriptive
   alternative the finding names. Every other method goes on. A pass that rests on a `declared` fact (M2) is
   confirmed against the metadata and noted in the report.
12. **Run every script with a receipt.**
   `python3 <plugin>/tools/bra_registry.py --root <project> run scripts/NN_<step>.py [-- <arguments>]`
   runs it with the data venv Python or Rscript, shows its output, and writes `bra/runs/<id>.json` (command,
   times, exit status, versions, input and output SHA-256) and `bra/runs/<id>.log`. Outputs are the files the run
   created or changed under `results/` or `Reports/`: write every reported number there. A script that was
   written and linted but not run this way is **planned**, not done: say so, and never describe its expected
   output as a result. Editing the script, or any file the run wrote, after the run voids the receipt: run it
   again. The run's exit status is the script's.
13. **Outcome questions go through the survival stage.** When the question type is `outcome_association`,
   `response_prediction` or `signature_validation`, stop when the omics feature exists and read
   `<plugin>/skills/internal/survival/SKILL.md`. Freeze the feature in `bra/feature_freeze.json`
   (`python3 <plugin>/tools/bra_gate.py freeze --root <project>`) before any script names an outcome column.
   `bra_registry.py run` refuses such a script without a freeze, and the registry refuses its results unless
   its last run is newer than the freeze (F1-F6).
14. **Planned methods are checked before every run.** When `design.methods` is set, `bra_registry.py` (run and
   upsert) refuses while `bra/inspection.json` is missing or a planned module fails its input check (M1, rule
   11). Settle the fact and inspect again, or replace the method in the design (the author approves again).

### Source checks in 0.5.0

Run `python3 <plugin>/tools/bra.py methods --root <project>` to inspect unchecked inputs and evidence gaps. Unknown module IDs block execution. If the design specifies holdouts or multiple testing families, record the actual allocations in bra/validation.json following `bra.py validation --help`. Check the declarations against the code and stop dependent inference if they disagree.

Prefer exact scalar JSON output keys. For nested JSON use a slash-prefixed JSON Pointer. The registry compares the value at that key with the proposed value. A missing key or a mismatched scalar blocks the write. Check unkeyed objects and other formats manually. Keep the estimate at its original precision and round only for display. CRA batches use atomic writes. Check the registry after a failure before considering a retry.
