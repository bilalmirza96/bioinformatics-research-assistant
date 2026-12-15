---
name: resume-project
description: Resume a BRA omics project from its state files.
---

# resume-project

1. Find the project: the current folder or the one the user names (`bra/project.json`).
2. Read the project `CLAUDE.md`, `bra/project.json`, `bra/intake.json`, `bra/question.json`, `bra/design.json`, the latest
   `Reports/analysis_report_*.md` and the registry index (`Reports/OMICS_RESULTS_REGISTRY.md`, rendered with
   `python3 <plugin>/tools/bra_registry.py --root <project> render`).
3. Run `python3 <plugin>/tools/bra_gate.py status --root <project>` and say which stage the project is in
   (intake, question, design, awaiting approval, analyze, report) and what failed, from that output only.
4. List `scripts/` in order and the last registered analysis id. State the next concrete step and stop for
   the author's go-ahead.

For an existing project, run `python3 <plugin>/tools/bra.py audit --root <project>` alongside status. Report any unresolved checks and identify the next permitted action. For interrupted jobs add `--script scripts/name.py`. For a final report add `--report Reports/analysis_report_slug_YYYY-MM-DD.md`. Distinguish a pending post-QC check from a blocker on preparatory QC. Preserve historical receipts and do not automatically repeat a job.
