---
name: design
description: BRA design - fix the question, comparison, unit of analysis, test level, multiplicity, validation, and each tool with its settings from the authors' docs and the benchmarks; log the decisions, then get the author's approval.
---

# design

For new fine-state or programme discovery follow [independent discovery](../../references/discovery.md).
Keep reference features out of discovery. Declare cohort reuse, donor IDs, scope and any held-out
evidence in the existing design. Preserve explicit reference-transfer-only requests.

Use `<plugin>/skills/references/planning-context.md`: reuse existing experiment facts and refresh
`bra/experiment.json` after metadata changes. Do not ask for a second form or introduce another approval.
For method choices, distinguish published requirements from BRA policy and optional checks.

Goal: `bra/design.json` that passes `bra_gate.py design`, then the author's recorded approval.

Precondition: the author approved `bra/question.json` (question stage). The gate fails with D11 until then.
Read `bra/question.json` and `bra/suggestions.json` first: the design answers that question and no other.

## 1. Decide, with a reason for each choice
| Field | Rule |
|---|---|
| `question` | One sentence; when the question was narrowed, the narrowed claim. `exploratory` must match the question's `aim` |
| `estimand` | `comparison`, `unit`, `population`, `endpoint`, copied from `bra/question.json` (D12). Do not ask the author again; a change goes back to the question stage. The report reuses it |
| `min_patients_per_group` | Fewest patients per group, per target cell type, that the contrast needs after QC; default 3, never below 2 (D13). The post-QC contrast check reads it |
| `unit_of_analysis` | The independent unit: almost always `patient` (or `sample` when each patient gives one) |
| `test_level` | `pseudobulk` or `mixed_model` for group comparisons in single-cell data; `cell` only with a written `justification` (L029). Look up the method: `grep -i "pseudobulk\|differential" skill-index.tsv` |
| `comparison` | `variable` from `samples[]` and its `groups` |
| `paired` | Must equal intake `pairing != none`; paired designs use paired tests |
| `multiple_testing` | `BH` by default (L032); `holm` for a small confirmatory family |
| `seed` | 42 |
| `small_cohort_sensitivity` | With six or fewer patients: leave-one-patient-out and a dominance check (L030) |
| `validation` | External dataset if one exists (`type: external`, `datasets`); otherwise `reason` |
| `second_implementation` | For each headline result: a pair from `crosscheck-pairs.json`, or `none_reason`. A warning, never a block |
| `methods` | Optional. Module ids (from `methods-catalog.json`) the analysis plans to run. `bra_gate.py inspect --root <project>` checks each one's input contract against `bra/inspection.json`; a blocked method is replaced or the claim made descriptive before approval |

Check the design against the matching bioSkills skill (for example `bio-experimental-design-*`,
`bio-single-cell-*`, `bio-differential-expression-*`) and cite it in the design notes.

## 2. Choose each tool and its settings (D9, BRA-L002)
For a recurring multi-step workflow, use `skills/references/research-operations.md`: select a suitable
versioned recipe, have the assistant bind scripts and files, and include its operating envelope in this
same design approval. Recipes are unvalidated plans, not method endorsements. No extra approval form is
introduced. Record optional robustness checks only for uncertainties that could change a decision.

Do this for every tool before it runs on real data. A default is a setting too.
First follow `<plugin>/skills/references/skill-routing.md`: search every pack and read matching skills.
Name each selected skill and its task fit in the design notes. Report missing skill coverage now, even if a
published-code BRA module can fill it. For catalog methods, use
`python3 <plugin>/tools/bra.py eligibility <id> --root <project>` (with `--input` when multiple inputs exist).
Explain `criteria[].standard`, its source scope, and `bra_addition`; an unreviewed contract is not a published
requirement. This advisor adds no gate. Stop adding checks once the applicable published workflow answers
the question; justify any extra by the decision it could change, not by a general desire for more rigor.
1. Read the tool authors' docs or vignette. Then read the tool's original paper.
2. Write what the authors say about input data, settings and limits.
3. Compare this with the data: platform, author filtering, sample size, merged captures.
4. Find the independent benchmarks for the task. Also find the authors' own benchmark, and mark it.
   Candidates come from `bra/suggestions.json` (`answers`; `extensions` only if the author asked for them).
   After pack discovery, consult `<plugin>/skills/references/methods-landscape.md`: its section for
   the step lists what large atlases did, the benchmarks with their rankings, and newer ML and AI methods with
   their evidence level. Check each entry you use against its source; the file is a map, not proof.
5. Fill `tools[]`: name, version, task, `author_docs`, `paper`, `benchmarks`, and `settings`.
6. Give every setting a value and a reason for these data.
7. Show the author a table of the candidate tools and their benchmark results, with a recommendation.
   Include the landscape's newer methods that fit the data, each marked: independent benchmark, authors' own
   benchmark only, or preprint. A foundation model or other new tool runs only beside a classical baseline
   (lint S13/S14). A chosen tool that no pack covers is a pack gap (analyze rule 9).
8. The author selects the tool. Do not run the full analysis before this.

Standing choice (author decision 2026-11-29, lint S16): call doublets on uncorrected counts before SoupX or
DecontX; CellBender may run first. The bioSkills scRNA-seq skills say ambient first, so cite Meier et al.
(bioRxiv 2026, doi:10.64898/2026.10.13.758369, not peer reviewed) in `tools[]` and in `bra/decisions.md`.

Ambient-RNA tool (author decision 2026-11-29): choose CellBender (raw droplet matrix), SoupX, or DecontX (also
when no raw matrix exists). scAR and CellClear are pack gaps and can create counts absent from the data (Nie et
al., Nat Commun 2026, doi:10.1038/s41467-026-77458-4; Schroeder et al., bioRxiv 2026,
doi:10.64898/2026.04.08.717130, not peer reviewed). If one is used anyway, record the reason in
`bra/decisions.md` and compare cell types against the uncorrected data before analysis.

## 3. Log the decisions (D10, BRA-L002)
1. `decision_log` names `bra/decisions.md` (`init` makes it).
2. Add one entry per decision: question, options, evidence, decision, the author's words, tool and settings,
   code commit, outputs, status.
3. Leave the reviewer fields empty. An independent bioinformatician fills them before submission.

## 4. Gate and approval
1. `python3 <plugin>/tools/bra_gate.py design --root <project>` until it passes.
2. Show the author a short summary: samples per group (patients, not cells), unit, test level, multiplicity,
   validation, the tool table, and anything the gate warned about. Ask for approval.
3. When they approve, record their words exactly:
   `python3 <plugin>/tools/bra_gate.py approve --root <project> --by "<name>" --quote "<their words>"`.
   The guard checks the quote against what they typed; you cannot approve for them.
4. Any later edit to intake or design reopens the approval.

Next: analyze.
