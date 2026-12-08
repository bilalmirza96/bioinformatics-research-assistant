# Module batch brief (build agents, 2026-12-02)

You are completing BRA modules. Work only in `/Users/bilal/Claude/dev/bra-expert-upgrade/bioinformatics-research-assistant/modules/<id>/`
for the module ids you are given. Do not touch any other module, tool, test, catalog or file. Do not commit,
push, git init or clone. Run Python that reads downloaded content with `python3 -I`.

Read first: `docs/plans/2026-12-02-expert-upgrade.md` (sections 0-2), `modules/SCHEMA.md`, and the two finished
examples `modules/soupx/` (full) and `modules/scdblfinder/` (pointer).

## For every module in your batch
1. **Paper.** Find the method's primary paper (the one the package asks users to cite). Open its Crossref record
   (`https://api.crossref.org/works/<doi>`) or PubMed record. Fill `paper` (doi, pmid if any, title, journal,
   year). If a journal version exists for a preprint, use the journal version. Never write a DOI you did not
   open. If none exists (software only), leave doi empty and say so in `notes`.
2. **Evidence level.** Run `python3 tools/verify_evidence.py --threads 1 <id>` from the plugin folder (one
   module at a time; Crossref throttles; wait and retry on errors). It sets `evidence_level` and `verified`.
   If a module has no paper, set `evidence_level` to `software_only` with `verified` {by: "build agent",
   date, how: what you opened}.
3. **Benchmark.** If an independent benchmark compared this method with alternatives, put its DOI (opened) and
   a one-line finding in `benchmark`. Otherwise leave it empty. Keep the registry's `benchmark.citation` text.
4. **Question fit.** Set `question_types` from the controlled list (supporting steps may stay `[]`), a one-line
   `answers` in plain words, and `extends`: ids of other modules (anywhere in `modules/`) that a researcher
   would naturally run next to expand the work. Only existing ids.
5. **Package.** Confirm `package.url` loads (HTTP 200) and fill `package.install` from the official docs.
6. **Combined ids.** Some ids hold two tools (for example `copykat_scevan`, `tangram_destvi`,
   `palantir_cytotrace2`). Keep the id; describe both tools in MODULE.md; put the second tool's paper DOI in
   `notes` and its package URL in `notes`. Do not create or rename folders.
7. **MODULE.md.** One page: label line exactly as in SCHEMA.md, what it answers, input contract, when not to
   use, evidence level and citation, author decisions that apply, and (pointers) which pack skill to read.

## Extra for stub modules (kind full, no code yet)
- Write `example.py` or `example.R` from the official tutorial, vignette or README only: calls to the published
  package, no new algorithm. Header like `modules/soupx/example.R`: label line, source URL, retrieval date,
  upstream licence as stated in the package's LICENSE/DESCRIPTION/setup metadata, paper DOI, and an "adapted"
  note listing anything you changed. Seed 42 (`set.seed(42)` or `random_state=42` / `scvi.settings.seed=42`).
- Fill `code_source` {url, licence, retrieved}.
- Respect author decisions: doublets before SoupX/DecontX (CellBender may run first); QC before normalization;
  raw counts (layer="counts") for scVI-family models; pseudobulk or donor-level mixed models for between-
  condition DE. The file must pass `python3 tools/bra_gate.py lint <file>` with no hard findings (check the
  lint subcommand's usage; if lint needs a project folder, run it against a temp folder).
- If the method needs a GPU or a model download, say so in MODULE.md. If official code cannot be found or
  opened, leave the module as a stub, write why in `notes`, and move on. Do not write code from memory.

## Check and report
Validate your modules with `python3 tools/build_catalog.py --out-dir <a temp dir you create>` (never write the
real catalog). Report per module: paper DOI and level, code source URL and licence (stubs), anything not
verified, and any module you left as a stub with the reason. Be exact; do not claim checks you did not run.
