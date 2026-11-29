# BRA repository

## 1. Overview
Bioinformatics Research Assistant: a Claude Code plugin for gated omics analysis, sibling of CRA
(`~/Claude/dev/clinical-research-assistant`). Methods come only from bioSkills and K-Dense; CRA does writing,
figures and clinical statistics. Author: Bilal Mirza.

## 2. Status
v0.2.0 (2026-11-29): router, six stage skills, `bra_gate.py` (lint S1-S11), guard hook, registry wrapper,
47 unit tests, 2 behaviour evals. Gemini audit triaged in `docs/reviews/2026-11-29-gemini-audit-kit.md`.
Next: first real project run (HNSCC-TAM or ESCC scRNA-seq).

## 3. Key paths
- Plugin: `bioinformatics-research-assistant/` (router `skills/bioinformatics-research-assistant/SKILL.md`)
- Gates: `tools/bra_gate.py`; guard: `hooks/bra_guard.py`; registry: `tools/bra_registry.py`
- Skill index: `skills/references/skill-index.tsv` (`tools/build_skill_index.py`)
- Lessons: `skills/references/lessons-log.json`; rigor table: `skills/references/rigor-standards.md`

## 4. Conventions
- Stdlib-only Python for gates and hooks; every new check gets a test in `tools/tests/test_bra.py`.
- Router stays under 1,000 tokens (tested).
- Lessons are mistakes made during work. No analysis skills of our own (author directive 2026-11-28): methods
  come only from bioSkills and K-Dense; stage skills hold process only; a gap is project code, never a BRA skill.
- One commit per file (workspace git-hygiene rule); bump version in both manifests together.
- Never `git init` or clone under iCloud.
- Evals (learned 2026-11-29, first smoke runs 0/2 while BRA behaved correctly): graders accept every route to the
  same behaviour (Read, cat/head in Bash, the Skill tool) and match a runner before a script name, not the name
  alone; the eval sandbox has its own HOME, so a case that needs the skill packs copies them in its setup.sh.
  `tools/run_evals.sh` keeps each trace in `evals/results/<stamp>/traces/`; read the trace before changing BRA.

## 5. Open questions / blockers
- Mixed projects (omics features plus clinical outcomes): BRA project as a sibling folder, its feature table
  copied into the CRA project. Not yet tried on a real project.
- Inline code (python -c, heredocs) is not guarded by design; the registry and report gates are the backstop.
