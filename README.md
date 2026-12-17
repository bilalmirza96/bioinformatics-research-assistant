# Bioinformatics Research Assistant (BRA)

The omics sibling of the [Clinical Research Assistant](https://github.com/bilalmirza96/clinical-research-assistant)
(CRA). BRA supports supervised research planning, method selection, execution records and review of
scientific claims. Public software checks do not establish biological accuracy or unattended reliability.
Independent benchmarking is pending. Intended applications include single-cell, spatial, bulk RNA-seq,
epigenomics, variants and proteomics, and survival or response models on omics-derived patient features. CRA
stays the home of registry and clinical-cohort statistics and of all writing and figures.

## 0.8.0-rc.1 · Research preview

New in 0.8.0-rc.1: an advisory red team (`bra-red-team` agent, `bra.py red-team`) that reviews the work from a
fresh context and never blocks, and a second-implementation check (`bra.py crosscheck`); see
[the plan](docs/plans/2026-12-17-red-team-and-crosscheck.md).

New in rc.7: independent checks before a report is delivered (`bra.py audit`, `review`, `methods`,
`runtime`, `watch`, `challenge`, `split-audit`); see
[the assurance review](docs/reviews/2026-12-15-assurance.md).

BRA orchestrates six linked skill packs (bioSkills, K-Dense, Anthropic Bio Research and Life Sciences,
Google DeepMind Science Skills, OpenAI Life Science Research): 833 indexed skills, listed in
`bioinformatics-research-assistant/skills/references/packs.json`. Packs are not copied into this repository.
Fetch or update them with `python3 bioinformatics-research-assistant/tools/sync_packs.py`.
Skills are grouped by function in three levels (group, subgroup, skill): see
[skill-groups.md](bioinformatics-research-assistant/skills/references/skill-groups.md).

Start with [installation and verification](docs/reviews/release-candidate.md).
The core CLI uses Python 3.10+ and works without scientific packages. Install external
packs for skill routing. Full validation also needs Python and R analysis dependencies.
See [CellHint and transfer results](docs/reviews/phase12.md) and the
[public colorectal replay](docs/reviews/phase13.md). Predictions are research candidates.
Human review remains necessary, especially for rare lineages, tumor status and shifted cohorts.
[Phase 15](docs/reviews/phase15.md) bundles S6 reference scoring with the Scanpy workflow.
It runs during authorized annotation after independent discovery. No personal scorer path is needed.
[Phase 16](docs/reviews/phase16.md) adds paired genomic evidence review and separate lineage
scores for four context-sensitive activities. Cancer status remains subject to review.
[Phase 17](docs/reviews/phase17.md) adds a donor-level DNA check, an advisory dendritic
comparison and a tissue-by-tissue atlas coverage report.
The optional CRA registry backend remains separate.

The [malignancy benchmarks](docs/reviews/phase14.md) found major transfer errors. Keep cancer status unresolved without independent supporting evidence.

## Start with any agent

Read [AGENTS.md](bioinformatics-research-assistant/AGENTS.md) directly or run these from the repository root.

```sh
python3 bioinformatics-research-assistant/tools/bra.py describe
python3 bioinformatics-research-assistant/tools/bra.py doctor
python3 bioinformatics-research-assistant/tools/bra.py stage question
python3 bioinformatics-research-assistant/tools/bra.py curate imaging
python3 bioinformatics-research-assistant/tools/bra.py next --root /path/to/project
```

The core uses files and Python. Claude and Codex manifests are optional adapters. Host guards, external packs, analysis packages and the CRA registry have separate requirements. Check availability before running. [Review and validation plan](docs/reviews/2026-12-14-portable.md).

## Experimental methods in 0.6.2

Run `python3 bioinformatics-research-assistant/tools/bra.py experimental` to list ten comparison plans.
Use `method meridian` or another identifier to inspect the pinned source and inputs.
BRA separates these candidates from ordinary answers and extensions. Discovery never installs or runs a package.

| Task | Candidate | Reference |
|---|---|---|
| Display | MERIDIAN | UMAP |
| Viewer build | Orrery | Existing viewer or layout export |
| Spatial domains | SOLSTICE | Annotated regions or established partitions |
| Preprocessing and integration | Meniscus | Current QC and Harmony or scVI |
| Clustering | FISSURE | Leiden |
| Abundance | FULCRUM | Donor-level composition or Milo |
| Order | Rheon | Diffusion pseudotime and Palantir |
| Branching curves | [Slingshot](bioinformatics-research-assistant/modules/slingshot/MODULE.md) | DPT and Palantir |
| Gene trends | [tradeSeq](bioinformatics-research-assistant/modules/tradeseq/MODULE.md) | Patient-level pseudobulk trends |
| Regulatory links | NOMOS | CollecTRI |

Use the same input cells and independent units. Store comparison outputs separately.
Preserve original labels and record versions, resource use, failures and negative controls.
Require independent validation and explicit review before promotion. A software release alone cannot establish biological validity.

## Research operations in 0.6.0 — implementation pending validation

This release adds five versioned workflow recipes, a local bounded execution controller, biological
evidence/claim records, targeted robustness planning, provenance/change-impact tracking, evaluation
specifications and maintenance review tooling. **The workflow recipes still need independent end-to-end validation.** Recipes require agent-prepared bindings
to actual established-skill implementations; they are not bundled validated scientific pipelines.

```sh
python3 bioinformatics-research-assistant/tools/bra.py brief --root /path/to/project
python3 bioinformatics-research-assistant/tools/bra.py workflow list
python3 bioinformatics-research-assistant/tools/bra.py workflow preview --root /path/to/project
python3 bioinformatics-research-assistant/tools/bra.py evidence review --root /path/to/project
python3 bioinformatics-research-assistant/tools/bra.py provenance --root /path/to/project --changed data/raw/example
```

These commands are metadata-only. Execution is separate and opt-in; no scheduler, installation or analysis
is launched by planning. The assistant maintains records so the author does not fill extra forms. Existing
design approval is reused, optional checks remain optional, and scientific requirements are separated from
BRA policy. The local executor enforces time/attempt limits while alive, not network, memory, GPU or money
isolation. It needs operational validation and a production supervisor before dependable unattended use.

See the [operating guide](bioinformatics-research-assistant/skills/references/research-operations.md) and
[implementation map](docs/plans/2026-12-15-complete-architecture.md) for capabilities and remaining evidence.

## Planning tools in 0.5.0

BRA reuses existing project records as persistent experiment context, retrieves skills from full text with
synonyms, and explains method eligibility without adding an approval stage. The assistant maintains the
context so the author does not fill another form.

```sh
python3 bioinformatics-research-assistant/tools/bra.py context --root /path/to/project --sync
python3 bioinformatics-research-assistant/tools/bra.py search "differential gene expression"
python3 bioinformatics-research-assistant/tools/bra.py eligibility pseudobulk_deseq2_edger --root /path/to/project
```

Eligibility separates published requirements from BRA-specific thresholds and unreviewed assumptions.
Initial evidence curation covers three pseudobulk-DE criteria; other methods remain explicitly unreviewed.
These are planning tools, not execution approval or scientific validation. See
[planning context and proportional standards](bioinformatics-research-assistant/skills/references/planning-context.md).

## Curated sources in 0.4.0

Point BRA_BIOSKILLS_ROOT at [GPTomics/bioSkills](https://github.com/GPTomics/bioSkills) and BRA_KDENSE_ROOT at [K-Dense](https://github.com/K-Dense-AI/scientific-agent-skills). Both repository roots and flat installed skill folders work. Doctor compares SKILL.md hashes against 738 pins. The [decision guide](bioinformatics-research-assistant/skills/references/decision-guide.md) explains confidence and the [16 profiles](bioinformatics-research-assistant/skills/references/curation.json) give methods, required inputs, comparators and failure conditions. A profile is a research aid. It does not install software or certify an entire skill.

For contrast CSVs use a study column for pooled studies. Recheck old contrast receipts with the new identity rules. Each headline now needs a Confidence row with a level and reason. See the review for validation limits and migration.

## How it works

![BRA architecture: the router sends a task through five gated stages; a library of 833 linked skills supplies the methods; results pass run receipts, the registry and audit before CRA writes them up](docs/architecture.svg)

```
project-init -> intake -> question -> [author approves] -> design -> [author approves]
             -> analyze -> survival (outcome questions only) -> report -> CRA (figures, writing, slides)
```

| Layer | What | Where |
|---|---|---|
| Question | Records the decision, population, specimen, time point, comparison and endpoint. Rules Q1-Q5 check them against the data: post-treatment specimens cannot predict, treated-only data cannot show benefit. When the data cannot answer the question, BRA offers the narrower one. The suggester lists methods that answer the question and methods that extend it | `skills/internal/question/`, `tools/bra_suggest.py` |
| Methods | Pack skills first: **bioSkills** (561 `bio-*` skills: which method, pitfalls, thresholds) and **K-Dense Scientific Agent Skills** (177: library APIs). Then **BRA modules**: 123, including 65 pack pointers and one stub. The source tree has 57 examples. Check PREVIEW.json for filtered builds. No new algorithm is written here | `skills/references/skill-index.tsv`, `modules/`, `skills/references/methods-landscape.md` |
| Engine | BioMedAgent's plan, code, execute loop: shortlist skills, read them, design staged workflow, code, test, run | `skills/internal/analyze/` |
| Gates | Intake (metadata before code), question, design (unit of analysis, pseudobulk, pairing, multiplicity), author approvals, input inspection, post-QC contrast check, feature freeze before outcomes, script lint S1-S18, report | `tools/bra_gate.py`, `tools/bra_inspect.py` |
| Guard | Blocks `scripts/` runs and pipelines before approval or when the script fails lint; only the author's typed words approve a question or a design | `hooks/bra_guard.py` |
| Registry | Results go through CRA's registry tool into `Reports/OMICS_RESULTS_REGISTRY.json`, only from lint-clean scripts with a successful run receipt | `tools/bra_registry.py` |
| Report | 15 sections. The headline review gives each finding one table: effect with CI, denominator, strongest alternative explanation, positive and negative control, claim ceiling, evidence level of each method, next decision | `skills/references/report-template.md` |

## Modules and evidence levels

A module is a folder `modules/<id>/` with `module.json`, `MODULE.md` and, for a full module with bundled code, an example copied
or adapted from the package's official tutorial. Each records the paper, the code source and its licence
(`modules/SCHEMA.md`). `tools/build_catalog.py` validates every module and writes the catalog.

| Level | Meaning |
|---|---|
| `peer_reviewed` | the method paper is a journal article |
| `preprint` | the method paper is a preprint; allowed and labelled |
| `software_only` | released software with no paper; code source and licence recorded |
| `unverified` | not yet looked up; never suggested as a first choice |

A level comes from a lookup (`tools/verify_evidence.py`), never from memory. Author decisions win over any
module or pack skill: for example, doublets are called before SoupX or DecontX (lint S16).

## Claim ceilings

Each headline finding ends at one of four ceilings: `putative state`, `association`, `mechanism needs
experiment`, `validated in independent cohort`. Marker patterns support a putative state. Pathway enrichment is
a gene pattern, not activation. Ligand-receptor co-expression motivates an experiment. Each finding closes with
a decision: stop, report as exploratory, or advance to a named validation.

## What it learned from CRA

- One router is the only invocable skill; stage skills are read by path (CRA L072, L044).
- Rules that matter are enforced by code, not prose (CRA's registry and HALT guards), and each rule cites the
  mistake that created it (`skills/references/lessons-log.json`).
- Keep the guard small. CRA's halt guard grew to 3,400 lines chasing bypasses; BRA guards the run of analysis
  scripts and puts the real backstop where numbers enter the registry and the report.
- One registry per project, updated as each stage runs (L045, L071), in CRA's schema so CRA's writing checks
  work unchanged.
- An assistant never signs for the author (CRA HALT review, 2026-10-18).
- Lessons are mistakes. New methods are modules, not lessons.

## Optional Claude install

```bash
claude plugin marketplace add ~/Claude/dev/bioinformatics-research-assistant
claude plugin install bioinformatics-research-assistant@bra-marketplace
```

Needs the CRA plugin (registry tool, writing, figures), bioSkills in
`Claude_Research/.claude/skills/` and K-Dense in `~/.claude/skills/`. After updating either pack run
`python3 bioinformatics-research-assistant/tools/build_skill_index.py`. After editing a module run
`python3 bioinformatics-research-assistant/tools/build_catalog.py`.

## Tests

For the local release checks see the [validation guide](bioinformatics-research-assistant/skills/references/validation-readiness.md#local-release-checks).
These checks use public fixtures and synthetic controls. The separate agent evaluations can incur charges.

```bash
cd bioinformatics-research-assistant && python3 -m pytest -q tools/tests
python3 tools/build_catalog.py --check
```

The unit tests include a public-metadata fixture (`tools/tests/fixtures/kang2018/`, GSE96583: 8 donors,
control vs IFN-beta, paired) that passes the question, design and contrast gates, and a broken copy that fails.

```bash
tools/run_evals.sh smoke
```
