---
name: report
description: BRA report stage - dated analysis report, registry check, report gate, then hand-off to CRA for figures and writing.
---

# report

1. **Write** `Reports/analysis_report_<slug>_YYYY-MM-DD.md` from
   `<plugin>/skills/references/report-template.md`. Every number comes from
   `Reports/OMICS_RESULTS_REGISTRY.json`: effect size, 95% CI, P and BH-FDR q; every percentage with n/N, where N
   counts patients unless the sentence says cells. Section 9 opens with the run-status table: one row per
   result, saying whether it was planned (design), ran (receipt id from `bra/runs/`) and was verified (registry
   key). A planned analysis that did not run is listed as "not run", never described as a result. Section 1 copies the question from `bra/question.json`
   (with any narrowed claim) and the estimand from `bra/design.json`; it is not asked or reworded again. Archive an older report of the same slug in
   `Reports/archive/` when re-running.
2. **Gate.** `python3 <plugin>/tools/bra_gate.py report --root <project> Reports/analysis_report_<slug>_<date>.md`
   It re-checks intake, question, design and both approvals; the 14 sections; the Stage/Skill table; that every
   `none (gap)` stage is listed under Pack gaps (or the section says "No pack gaps"); seed 42 and versions;
   that every registry key comes from a lint-clean script under `scripts/` whose last run succeeded on the
   script as it is now, with its output files unchanged (R8); and the run-status table (R9). A failing report is
   not deliverable.
3. **Red team.** Before any finding is called real, one adversarial reviewer reads the report, the registry
   and the scripts (science-superpowers `requesting-red-team-review`); record its findings and the fixes in
   the report's Limitations or Sensitivity sections.
4. **Hand-off.** Figures, abstract, manuscript sections, literature and slides go to CRA, as described in
   `<plugin>/skills/references/handoff-to-cra.md`.
5. **Close.** Update the project CLAUDE.md Status and the workspace `00_Context/active-projects.md`.
