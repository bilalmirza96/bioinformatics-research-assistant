---
name: report
description: BRA report stage - dated analysis report, headline review that caps each claim, registry check, report gate, then hand-off to CRA for figures and writing.
---

# report
For discovery results, show neutral local IDs and observations separately from reference candidates.
Include unresolved and discordant findings, study coverage and evidence reuse in the existing review.
Label extension proposals exploratory. Neither an unmatched cluster nor an overlapping programme proves novelty.
Read `<plugin>/skills/references/research-operations.md` when preparing headline findings. The assistant
populates biological evidence records from actual sources and registered outputs, keeping observations,
interpretations, alternatives and contradictions distinct. `evidence review` and metadata-only provenance
help identify unsupported or affected claims; neither certifies truth. Incorporate useful findings in the
existing headline review rather than adding another author checklist. Propose an extra robustness check
only when it could change a decision, and label BRA preferences separately from published requirements.


1. **Write** `Reports/analysis_report_<slug>_YYYY-MM-DD.md` from
   `<plugin>/skills/references/report-template.md`. Every number comes from
   `Reports/OMICS_RESULTS_REGISTRY.json`: effect size, 95% CI, P and BH-FDR q; every percentage with n/N, where N
   counts patients unless the sentence says cells. Section 9 opens with the run-status table: one row per
   result, saying whether it was planned (design), ran (receipt id from `bra/runs/`) and was verified (registry
   key). A planned analysis that did not run is listed as "not run", never described as a result. Section 1 copies the question from `bra/question.json`
   (with any narrowed claim) and the estimand from `bra/design.json`; it is not asked or reworded again. Archive an older report of the same slug in
   `Reports/archive/` when re-running.
2. **Headline review** (section 12, the one place a claim is judged). One table per headline finding: effect
   with CI, denominator, strongest alternative explanation, positive control, negative control, claim ceiling,
   evidence level of each method (from `methods-catalog.json`), next decision. The ceiling is one of
   `putative state`, `association`, `mechanism needs experiment`, `validated in independent cohort`; the
   decision is `stop`, `report as exploratory` or `advance to <named validation>`. Write every sentence of the
   report at or below its finding's ceiling; the template lists the wording rules.
3. **Red team.** One adversarial reviewer (science-superpowers `requesting-red-team-review`) reads the report,
   the registry and the scripts and attacks each headline table: a stronger alternative, a control that
   fails, a ceiling set too high. Its changes are made in the tables, not in a separate list.
4. **Gate.** `python3 <plugin>/tools/bra_gate.py report --root <project> Reports/analysis_report_<slug>_<date>.md`
   It re-checks intake, question, design and both approvals; the 15 sections; the Stage/Skill table; that every
   `none (gap)` stage is listed under Pack gaps (or the section says "No pack gaps"); seed 42 and versions;
   that every registry key comes from a lint-clean script under `scripts/` whose last run succeeded on the
   script as it is now, with its output files unchanged (R8); the run-status table (R9); and that every
   headline table is complete with a ceiling from the list (R10; R11 warns on wording above it). A failing
   report is not deliverable.
5. **Hand-off.** Figures, abstract, manuscript sections, literature and slides go to CRA, as described in
   `<plugin>/skills/references/handoff-to-cra.md`.
6. **Close.** Update the project CLAUDE.md Status and the workspace `00_Context/active-projects.md`.

Pre-delivery: `bra.py audit`, red team (`independent-checks.md`).
