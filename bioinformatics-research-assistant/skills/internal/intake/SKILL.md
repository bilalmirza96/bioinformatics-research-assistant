---
name: intake
description: BRA intake - get the data, copy it with provenance, and establish sample identity from the deposited metadata before any analysis code.
---

# intake

Use `<plugin>/skills/references/planning-context.md`: reuse existing experiment facts and refresh
`bra/experiment.json` after metadata changes. Do not ask for a second form or introduce another approval.
For method choices, distinguish published requirements from BRA policy and optional checks.

Goal: `bra/intake.json` that passes `python3 <plugin>/tools/bra_gate.py intake --root <project>`.

## 1. Find and fetch
- Search the skill index for the source: `grep -i -E "geo|sra|cellxgene|ncbi|ena" <plugin>/skills/references/skill-index.tsv`
  (for example `bio-database-access-geo-data`, `bio-database-access-sra-data`, K-Dense `cellxgene-census`, `gget`).
- Downloads run in parallel, one stream per file, with per-file speed reported (workspace rule).
- Public data only; never draft or suggest a request to authors.
- Data already in `Claude_Research/Datasets/` is copied into `data/raw/`, never read or written in place (L143).

## 2. Provenance
For every raw file record `path` (inside the project), `sha256`, and `copied_from` (URL or source path).

## 3. Sample identity (the step that failed before)
- Read the GEO series matrix (`!Sample_characteristics_ch1`), the deposit's metadata file, or the paper's
  supplementary table. Never infer condition, timepoint or tissue from file or sample names: GSE195832 `_1`/`_2`
  mean pre/post treatment, not tumor/normal.
- A GEO summary can be copied from the paper and describe a different (mouse) experiment: check taxon,
  protocol and design for each subseries.
- Fill one `samples[]` row per sample: `patient_id` (the independent unit), `condition`, `timepoint`, `tissue`,
  `batch`, and `label_source` naming the exact field or file each label came from.
- A placeholder word is a missing value, not a label: "not stated", "unknown", "unclear", "NA", "missing", an
  unnamed "other distant site". Search the paper, its supplementary tables and the deposit for the real value.
  When no public source gives it, add a `label_exceptions` entry with the sources searched. Gate check I7 stops on
  any other placeholder (BRA-L003). "unknown primary" is a real clinical category and passes.
- Set `pairing` (`none`, `paired`, `longitudinal`) from the metadata.
- Set `metadata_verified: true` only after the labels were read from source.

Inline Python to inspect metadata is fine here; analysis scripts under `scripts/` are blocked by the guard
until the design is approved.

## 4. Inspect each input (what the file is, read from the file)
Run once per matrix file or folder in `data/raw/`:
`python3 <plugin>/tools/bra_inspect.py <project>/data/raw/<file or folder> --root <project> [--donor-key <obs column>]`
- It reads `.h5ad`, a 10x or Space Ranger folder, a 10x `.h5` and a CSV/TSV counts table: headers and a sample
  only, never a whole matrix. It writes `bra/inspection.json`: layers, count provenance, cells, genes, donor key
  and cells per donor, mito prefix (`MT-` or `mt-`), spatial platform, bin size in micrometres, coordinates.
- Every fact is `observed` (read from the data), `declared` (taken from a column or folder name) or `unknown`.
  Whole-number values are evidence of raw counts, not proof. Do not edit the file by hand; an unknown fact stays
  unknown until a source settles it. Name the donor column with `--donor-key` when the tool finds none.
- An `.rds` file is not read (it would load the whole object). Run this R recipe (Seurat object; needs R with
  SeuratObject and jsonlite), then pass its JSON: `bra_inspect.py data/raw/<obj>.rds --root <project> --r-facts bra/r_facts.json`.
  Facts from the recipe are recorded as `declared`.
  ```
  Rscript -e 'a <- commandArgs(TRUE); o <- readRDS(a[1]); m <- SeuratObject::LayerData(o, layer = "counts"); set.seed(42); v <- m@x[sample.int(length(m@x), min(20000, length(m@x)))]; g <- rownames(o); jsonlite::write_json(list(count_provenance = if (all(v == round(v)) && min(v) >= 0) "integer" else "non_integer", n_cells = ncol(o), n_genes = nrow(o), layers = SeuratObject::Layers(o), mito_prefix = if (any(startsWith(g, "MT-"))) "MT-" else if (any(startsWith(g, "mt-"))) "mt-" else NULL), a[2], auto_unbox = TRUE, null = "null")' data/raw/<obj>.rds bra/r_facts.json
  ```
- Check the contract: `python3 <plugin>/tools/bra_gate.py inspect --root <project>`. An unknown fact does not
  stop the project. It blocks only the methods that need it (analyze rule 11).

## 5. Gate
Run `bra_gate.py intake`. Fix every HARD finding; answer every warning in the project CLAUDE.md. Next: question.
