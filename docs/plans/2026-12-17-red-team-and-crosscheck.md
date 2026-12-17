# Plan: omics red team and second-implementation check (BRA 0.8.0)

Date: 2026-12-17. Status: revision 3. Revision 2 followed review by Codex (gpt-6.2-astra) and Gemini (gemini-4-neon-high).
Decisions D1-D4 made 2026-12-17 (below). Next: build, on the author's word.

Source of the idea: comparison with CRA, which has a fresh-context red team (`agents/cra-red-team.md`),
a SubagentStop hook that saves the reviewer's own output (`hooks/review_capture.py`) and double programming
(`lib/cra/estimators/crosscheck.py`). BRA has none of these. BRA's `bra.py review` is a ledger of
self-declared signoffs, not a reviewer.

Goal: catch wrong results, not only wrong process.

## What changed after review

| Review point | Change |
|---|---|
| Data boundary rested on a Bash allowlist and agent_type (both) | The reviewer reads only a packet that BRA builds; it gets no Bash |
| The audited session would save the findings (Gemini) | A SubagentStop hook saves the reviewer's own JSON, as in CRA |
| Rules code can check were in the LLM's lenses (Gemini) | Moved to `bra.py audit`; the agent judges what code cannot |
| Lenses named one preferred method (Codex) | Lenses test the principle (independent unit, pairing, estimand); clean fixtures use other valid methods |
| R12 hashed the whole report, so any prose edit forced a rerun (Gemini); author reply closed any finding (Codex) | Review is bound to a manifest of evidence and headline claims; findings are kept; author dispositions are a separate record; a wrong headline must be fixed or withdrawn |
| Seven crosscheck pairs, some not comparable (both) | Three twins first; concordance pairs wait for a written comparison contract; new status INCOMPARABLE |
| Thresholds set from one easy replay (both) | Twin tolerances fixed before any run; concordance calibrated later on strong, weak and null contrasts |

## Part A. `bra-red-team` agent

### A1. Packet

`bra.py red-team packet --mode design|results` writes `bra/red-team/<mode>/packet/` with copies of the
question and design records, intake metadata summary, scripts, receipts, aggregate outputs named in
receipts (tables up to a size limit, no matrices), the registry, `bra.py audit` output, crosscheck records,
and (results mode) the report. It excludes `*.h5ad`, `*.h5`, `*.mtx`, `*.rds`, `*.loom`, `data/raw/**`,
controlled paths in intake, and run logs unless the author marks them safe. `packet/manifest.json` lists each
file with SHA-256 and the extracted headline claims (the R10 tables). Design mode needs no report or registry.

### A2. Agent

`agents/bra-red-team.md`, model opus, tools Read, Glob, Grep only. It reads the packet path it is given and
nothing else. A small PreToolUse rule in `hooks/bra_guard.py` refuses Read, Glob and Grep outside the packet
when `agent_type` names this agent (the packet already keeps it safe if the host omits agent_type).

Judgment lenses only. Each names the BRA rule or lesson it comes from.

0. Design. Does inference respect the independent unit (donor, sample), any pairing, and the estimand?
   Is batch or study confounded with condition? Can the specimen and time point answer the question?
   Were features frozen before outcomes? Could train and test share donors or studies?
1. Biology. Do clusters and states make sense, or are they doublets, ambient RNA or stress? Is malignancy
   claimed without independent evidence?
2. Alternatives. What is the strongest other explanation for each headline, and is it addressed?
3. Claims. Does wording exceed the evidence ("validated", "predicts", causal language)?
4. Fragility. Could one donor or one study drive the result? Is a second-implementation DISAGREE hidden?

It ends with one JSON block: mode, packet manifest hash, findings (id, lens, severity CRITICAL/HIGH/MEDIUM/LOW,
file and line, evidence, fix). A number it cannot rebuild from the packet is UNVERIFIED.

### A3. Saving and gating

- `hooks/bra_review_capture.py` (SubagentStop, copied from CRA's pattern): saves the last JSON block to
  `bra/red-team/<mode>/<date>.json` with agent id, transcript hash and file hash in a provenance log the
  guard denies to every tool. Design and results records are kept apart.
- Author dispositions: `bra.py red-team respond --finding <id>` records the author's own words (same rule as
  design approval). Findings are never edited or deleted. A headline that a finding shows to be wrong must be
  fixed (a new review shows it gone) or withdrawn from the report.
- Warning R12, never a block (author decision D1, 2026-12-17: "it should not block anything"). The report
  check and `bra.py audit` print a warning when the review is missing, its manifest hash does not match the
  current evidence and headline claims, or a CRITICAL or HIGH finding has no fix or disposition. The report
  lists open findings in its limitations so the reader sees them.

### A4. Checks moved to code

Done 2026-12-17: most were already code (lint S1-S18, runtime output hashes, R10). Added to audit: lint of every
run and registered script, and crosscheck notes (advisory). Into `bra.py audit` and the R gates, not the agent: QC and doublet order (S16), BH on p-value batches,
CI on every AUROC (bootstrap or DeLong), seeds, single-gene states (L107), high confidence without external
validation (R10), and registry-to-report number reconciliation. Also add: the registered source file must
still hash to the output recorded in its receipt (receipts already hash outputs).

### Done line for Part A

- Fixtures, frozen before the agent is tuned: 8 subtle planted judgment errors (study confounded with
  condition, donor overlap between train and test, a stress cluster called a cell state, post-treatment
  specimen used to predict, causal wording on association, one donor driving a result, hidden DISAGREE,
  wrong unit of inference) and 6 clean projects, 3 of them using valid alternatives (mixed model instead of
  pseudobulk, a patient-level test, paired design). DeLong was dropped 2026-12-17: the workspace rule requires a
  bootstrap CI on every AUROC (S4, L031). Each run 3 times.
- Recorded in `evals/red-team/SCORECARD.md`: per fixture, detections and false alarms at HIGH or above,
  failures kept. Target: 7 of 8 errors caught in at least 2 of 3 runs; no CRITICAL or HIGH on clean ones.
- Tests: packet excludes matrices and controlled paths; hook saves output and provenance; a changed upstream
  output with unchanged report text makes the R12 warning appear and does not block; dispositions cannot be written by a tool call that lacks
  the author's quoted words.

## Part B. Second-implementation check (`bra.py crosscheck`)

BRA writes no new algorithms. Both results come from approved project scripts with their own receipts. The
tool compares two output tables and records the result.

### B1. Statuses

PASS, DISAGREE, INCOMPARABLE (estimand, contrast direction, identifiers or tested universe differ, or too
few rows match), NOT_RUN (reason given; no outputs needed), MISSING_DEPENDENCY (R or a package absent).

### B2. First three twins (tolerances fixed before any run)

| Question | Primary | Second | Compared |
|---|---|---|---|
| Classifier AUROC | scikit-learn | pROC (R) | AUROC on the same predictions, positive class and tie handling |
| Bulk or pseudobulk DE | pydeseq2 | DESeq2 (R) | log2FC and padj on shared genes, same design formula and contrast |
| Survival on omics features | lifelines | R survival (CRA twins reused) | HR, CI, P |

The tool checks that both receipts share the same input hashes and that the pair's contract fields
(contrast, reference level, gene universe) match, else INCOMPARABLE.

### B3. Concordance pairs later

DESeq2 against edgeR or limma-voom, gseapy against fgsea, two annotators, two abundance methods. Each needs a
written contract (estimand, direction, identifiers, universe, settings) and thresholds calibrated on strong,
weak and null contrasts across several public datasets, then tested on held-out data with corrupted outputs.
Not in 0.8.0.

### B4. Wiring

Design names a second implementation for each headline method or gives a reason (design gate rule). The R10
headline table gets a "Second implementation" row. DISAGREE caps confidence at low and is stated with the
claim (D2). INCOMPARABLE and NOT_RUN need their reason shown. Audit and the red team read
`Reports/crosscheck.json`.

### Done line for Part B

`tools/bra_crosscheck.py`, `skills/references/crosscheck-pairs.json` (contract and tolerance per twin),
tests on synthetic tables for every status, refusal when receipts are missing or inputs differ, R10 row checks,
and one real run of each twin on public data the repo already replays, recorded with versions.

## Order of work

| Step | Work | Parallel |
|---|---|---|
| 1 | Packet, agent, capture hook, guard rule, dispositions, tests | with 2 |
| 2 | Crosscheck tool, three twins, statuses, tests | with 1 |
| 3 | Move code-checkable rules into audit (A4) | after 1 |
| 4 | Fixtures and scorecard (14 fixtures x 3 runs) | after 1; runs in parallel |
| 5 | Twin runs on public data | after 2; Python and R in parallel |
| 6 | R12 warning, design rule, R10 row; docs; 0.8.0-rc.1; merge in a worktree; reinstall on the author's word | after 3-5 |

Acceleration check: no heavy compute. A GPU gives nothing here; fixture and twin runs go in parallel. Reused:
CRA's capture hook pattern, CRA's survival twins and R bridge, BRA receipts and split-audit.

## Progress (2026-12-17)

- Steps 1-2 done, merged, 0.8.0-rc.1 installed. Step 3 done (audit lints scripts; crosscheck notes).
- Step 4 run 1: `evals/red-team/SCORECARD.md`. 7 of 8 planted errors at HIGH in 3 of 3 runs; E7 found at MEDIUM;
  clean-fixture alarms traced to fixture defects. New code warning R13 for a hidden DISAGREE.
- Step 5: `docs/reviews/2026-12-17-twins.md`. AUROC and Cox PASS; pydeseq2 vs DESeq2 DISAGREE at <= 3 residual df,
  traced to the dispersion prior variance.
- Step 6 done: D15 design warning (a pair or a reason per headline result) and an R10 warning when a headline table has no "Second implementation" row; both warnings, never blocks.
- Left: fixture run 2 (fix C1, C4, C5; add unseen fixtures); concordance pairs (B3).

## Decisions

| | Decided | Advice before the decision |
|---|---|---|
| D1. Does the red team block? | Never. Warning in audit and the report check; open findings listed in the report (author, 2026-12-17) | Claude: block when missing or stale. Codex: hard gate. Gemini: warning only |
| D2. Crosscheck DISAGREE | Cap confidence and state it | All three agreed |
| D3. Second red team by Codex Astra | Optional, off by default | All three agreed |
| D4. Design-mode review | Optional | All three agreed |

## Not in scope

CRA's 3,400-line halt guard; new algorithms; reviewing CRA's writing deliverables.
