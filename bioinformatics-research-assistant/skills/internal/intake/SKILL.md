---
name: intake
description: BRA intake - get the data, copy it with provenance, and establish sample identity from the deposited metadata before any analysis code.
---

# intake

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

## 4. Gate
Run `bra_gate.py intake`. Fix every HARD finding; answer every warning in the project CLAUDE.md. Next: question.
