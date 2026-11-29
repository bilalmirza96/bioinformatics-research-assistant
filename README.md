# Bioinformatics Research Assistant (BRA)

The omics sibling of the [Clinical Research Assistant](https://github.com/bilalmirza96/clinical-research-assistant)
(CRA). BRA runs bioinformatics analyses (single-cell, spatial, bulk RNA-seq, epigenomics, variants, proteomics)
as a gated pipeline. CRA stays the home of clinical and registry statistics and of all writing and figures.

## How it works

```
project-init -> intake -> design -> [author approves] -> analyze -> report -> CRA (figures, writing, slides)
```

| Layer | What | Where |
|---|---|---|
| Methods | **bioSkills** (561 `bio-*` skills: which method, pitfalls, thresholds) and **K-Dense Scientific Agent Skills** (177: library APIs). Nothing else. | `skills/references/skill-index.tsv`, built from the installed packs |
| Engine | BioMedAgent's plan, code, execute loop: shortlist skills, read them, design staged workflow, code, test, run | `skills/internal/analyze/` |
| Gates | Intake (metadata before code, provenance), design (unit of analysis, pseudobulk, pairing, multiplicity, small-cohort sensitivity), author approval, script lint, report | `tools/bra_gate.py` |
| Guard | Blocks `scripts/` runs and pipelines before approval or when the script fails lint; only the author's typed words approve a design | `hooks/bra_guard.py` |
| Registry | Results go through CRA's registry tool into `Reports/OMICS_RESULTS_REGISTRY.json`, only from lint-clean scripts | `tools/bra_registry.py` |

## What it learned from CRA

- One router is the only invocable skill; stage skills are read by path (CRA L072, L044).
- Rules that matter are enforced by code, not prose (CRA's registry and HALT guards), and each rule cites the
  mistake that created it (`skills/references/lessons-log.json`).
- Keep the guard small. CRA's halt guard grew to 3,400 lines chasing bypasses; BRA guards the run of analysis
  scripts and puts the real backstop where numbers enter the registry and the report.
- One registry per project, updated as each stage runs (L045, L071), in CRA's schema so CRA's writing checks
  work unchanged.
- An assistant never signs for the author (CRA HALT review, 2026-10-18).
- Lessons are mistakes. BRA writes no analysis skills of its own: methods come only from bioSkills and K-Dense,
  and a method neither covers is project code marked `none (gap)`, never a new BRA skill.

## Install

```bash
claude plugin marketplace add ~/Claude/dev/bioinformatics-research-assistant
claude plugin install bioinformatics-research-assistant@bra-marketplace
```

Needs the CRA plugin (registry tool, writing, figures), bioSkills in
`Claude_Research/.claude/skills/` and K-Dense in `~/.claude/skills/`. After updating either pack run
`python3 bioinformatics-research-assistant/tools/build_skill_index.py`.

## Tests

```bash
cd bioinformatics-research-assistant && python3 -m pytest -q tools/tests
```

```bash
tools/run_evals.sh smoke
```
