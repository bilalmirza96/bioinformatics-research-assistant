---
name: resume-project
description: Resume a BRA omics project from its state files.
---

# resume-project

For independent discovery, use `brief --blind --root PROJECT` and follow
[discovery](../../references/discovery.md) until local findings are frozen. Skip the full
handoff below while blind. Use only label-free planning records and existing authorization.
After freezing, use `brief --full --root PROJECT` for comparison and reporting.
On a no-compute request, read existing records only. Skip rendering, scanning and running gates.

Use `<plugin>/skills/references/planning-context.md`: reuse existing experiment facts and refresh
`bra/experiment.json` after metadata changes. Do not ask for a second form or introduce another approval.
For method choices, distinguish published requirements from BRA policy and optional checks.

1. Find the project: the current folder or the one the user names (`bra/project.json`).
   Start with `python3 <plugin>/tools/bra.py brief --root <project>` for metadata-only context, workflow,
   evidence and maintenance state. See `skills/references/research-operations.md`. Do not execute, score
   evaluations or verify data hashes when the author requested no compute.
   Reuse the brief's memory, prior rejections and incremental plan. Surface only changes that could
   alter the decision. Respect frozen records. When literature maintenance is in scope and network
   access is authorized, run maintenance scan once if literature.scan_due is true. Skip scans during
   a no-compute or offline request. Keep candidate discoveries separate from adopted evidence.
2. Read the project `CLAUDE.md`, `bra/project.json`, `bra/intake.json`, `bra/question.json`, `bra/design.json`, the latest
   `Reports/analysis_report_*.md` and the registry index (`Reports/OMICS_RESULTS_REGISTRY.md`, rendered with
   `python3 <plugin>/tools/bra_registry.py --root <project> render`).
3. Run `python3 <plugin>/tools/bra_gate.py status --root <project>` and say which stage the project is in
   (intake, question, design, awaiting approval, analyze, report) and what failed, from that output only.
4. List `scripts/` in order and the last registered analysis id. State the next concrete step and stop for
   the author's go-ahead.

For an existing project, run `python3 <plugin>/tools/bra.py audit --root <project>` alongside status. Report any unresolved checks and identify the next permitted action. For interrupted jobs add `--script scripts/name.py`. For a final report add `--report Reports/analysis_report_slug_YYYY-MM-DD.md`. Distinguish a pending post-QC check from a blocker on preparatory QC. Preserve historical receipts and do not automatically repeat a job.
