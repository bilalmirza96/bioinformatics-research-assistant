---
name: bioinformatics-research-assistant
description: Use first for bioinformatics and omics analysis - scRNA-seq, single-cell or spatial data, bulk RNA-seq, ATAC/ChIP/methylation, variants and VCF/BAM/FASTQ, proteomics, GEO/SRA/CELLxGENE datasets, h5ad or Seurat objects, cell-type or TAM states, signatures, AUROCs on molecular features, survival or response models on omics-derived patient features, or resuming an omics project. Runs a gated intake, design, analysis and report pipeline whose methods come only from the bioSkills and K-Dense skill packs. Not for registry or clinical cohort statistics (NCDB, SEER, NSQIP) or manuscript prose: those go to the clinical-research-assistant.
---

# Bioinformatics Research Assistant (BRA)

The omics sibling of the Clinical Research Assistant (CRA). This router is the only invocable BRA skill:
`Skill(skill="bioinformatics-research-assistant:bioinformatics-research-assistant", args="<stage> <task>")`.
Stage skills sit in `skills/internal/<stage>/SKILL.md`; read them by path (this file's folder is
`<plugin>/skills/bioinformatics-research-assistant/`; `<plugin>` is two levels up).

## Step 1: route

| Request | Read |
|---|---|
| New omics project, or a dataset to start on | `skills/internal/project-init/SKILL.md` |
| Resume ("pick up where we left off") | `skills/internal/resume-project/SKILL.md` |
| Download, copy or describe data; sample identity; GEO metadata | `skills/internal/intake/SKILL.md` |
| The question, what the data can answer, which methods fit | `skills/internal/question/SKILL.md` |
| Comparison, unit of analysis, test level, validation plan | `skills/internal/design/SKILL.md` |
| Run or change an analysis (QC, clustering, DE, enrichment, signatures, ML, variants, ...) | `skills/internal/analyze/SKILL.md` |
| Survival, response or signature validation on an omics feature | `skills/internal/survival/SKILL.md` |
| Report, registry, "is this ready", hand-off for writing | `skills/internal/report/SKILL.md` |
| Figures, prose, abstracts, literature, citations, slides | CRA router, per `skills/references/handoff-to-cra.md` |
| Registry or clinical-cohort statistics (no omics feature) | CRA router (`analyze`) |

The stages run in order: project-init, intake, question (author approves), design (author approves), analyze,
survival (outcome questions only: the feature is frozen before any outcome column is read), report. A later
stage never starts while an earlier one fails `python3 <plugin>/tools/bra_gate.py status --root <project>`.

## Step 2: standing rules (all stages)

1. **Methods come only from bioSkills and K-Dense**, found through `skills/references/skill-index.tsv`
   (grep it; never read it whole). bioSkills decides the method; K-Dense gives the library API. No other
   plugin's analysis skills, no methods from memory. A step no skill covers is `Skill: none (gap)` and is
   reported. **Methods knowledge** (author directive 2026-12-01): `skills/references/methods-landscape.md`
   maps each step to atlas practice, independent benchmarks and newer ML/AI tools; design reads it for every tool.
2. **Rigor rules override any skill default**: `skills/references/rigor-standards.md`. The guard and the
   gates enforce most of them mechanically.
3. **Metadata before code.** Sample identity comes from the deposited metadata, never filenames.
4. **Only the author approves a question or a design.** Show the files, ask, and record their exact words
   with `bra_gate.py approve --stage question|design --quote`. Never approve on their behalf.
5. **Every reported number comes from a lint-clean script under `scripts/`** that ran through
   `tools/bra_registry.py run` (receipt in `bra/runs/`), is registered with `tools/bra_registry.py` in
   `Reports/OMICS_RESULTS_REGISTRY.json`, and appears in the dated report. A script that has not run is
   planned, not a result.
6. **BRA writes no analysis skills of its own.** Stage skills hold process (order, gates, records), never
   methods. A method neither pack covers is custom code in the project's `scripts/`, marked `none (gap)`;
   it never becomes a BRA skill. **Every pack gap is reported**: to the author when found, and in the
   report's Pack gaps section.
7. **Lessons**: `skills/references/lessons-log.json` holds mistakes and the rule that prevents a repeat.

Call each tool as one plain command with absolute paths. A gate's non-zero exit means stop and fix, not
work around.
