# BRA module schema

A BRA module is one folder, `modules/<id>/`. Modules sit outside `skills/` so they add no skill descriptions to a
session; the router reads the catalog instead. The checker is `tools/build_catalog.py`; this page explains it.
Author directives A3 to A5 of 2026-12-02 (`docs/plans/2026-12-02-expert-upgrade.md`, sections 0 and 1).

**Author decisions win over any module, pack skill or registry text.** Example: doublet detection runs before
SoupX or DecontX (2026-11-29, lint S16). A module lists the decisions that bind it in `author_decisions`.

## Files in a module folder

| File | Needed by | Content |
|---|---|---|
| `module.json` | every module | the fields below |
| `MODULE.md` | every module | one page: what it answers, input contract, when not to use, evidence, how to cite. Must carry the label line |
| `example.R` or `example.py` | full modules only | code copied or adapted from the official tutorial, vignette or README. The header names the source URL, retrieval date, upstream licence and paper DOI, and carries the label line. Only calls to the published package; no new algorithm. Clean under `bra_gate.py lint` (seed 42, QC order, doublets first) |

## Kinds and status

| `kind` | Meaning | Label line (exact text) |
|---|---|---|
| `full` | BRA's own module. The code is the published package, called as its official documentation shows | `BRA module (own; code from <code_source.url>)` |
| `pointer` | A pack skill already covers the method. The module holds metadata only; the pack owns the code | `BRA pointer module (code in pack skill <pack_skill>)` |

Status is derived by the checker and written to the catalog, never to `module.json`:

- `pointer`: kind is `pointer`.
- `full`: kind is `full` and the code source is recorded.
- `stub`: kind is `full`, `evidence_level` is `unverified`, and `code_source.url` and `code_source.licence` are
  both empty. A stub was seeded from the registry and awaits published code. Its label line is
  `BRA module (own; code from not yet recorded)`. Stubs are allowed so the catalog can be built batch by batch.
  They are listed under "Stubs awaiting published code". The suggester lists them last, marked "no published code yet", and never as a first choice.

## Fields of `module.json`

All fields are required unless marked optional. Text fields that have no value hold `""`; lists hold `[]`.

| Field | Type | Meaning |
|---|---|---|
| `id` | string | folder name; lower case letters, digits, underscores |
| `name` | string | display name of the method |
| `kind` | string | `full` or `pointer` |
| `stage_id` | string | registry stage `S00` to `S15`, or `S16` (survival, response and signature validation on patient-level omics features; BRA's own stage, added 2026-12-02) (form `Snn`) |
| `stage_name` | string | stage title; the same for every module of a stage |
| `question_types` | list | which questions the method answers, from the controlled list below. `[]` means a supporting step that serves every question (storage, alignment, QC, normalization) |
| `answers` | string | one line: what the method answers and when to use it |
| `extends` | list | ids of modules that extend this one (shown as extensions, not answers); each id must exist |
| `input_contract` | list | what the method needs (for example `raw_counts`) |
| `output_contract` | list | what it returns |
| `contraindications` | list | when not to use it |
| `ecosystem` | string | `R`, `Python`, `CLI`, or a mix as the registry gives it |
| `package` | object | `name`, `url` (package page), `install` (command), `version_tested` (empty until BRA has run it) |
| `paper` | object | `doi` (bare, `10.xxxx/...`), `pmid`, `title`, `journal`, `year` of the method paper |
| `evidence_level` | string | see below |
| `benchmark` | object | `doi`, `finding` of an independent benchmark; optional `citation` holds the registry's own words as an unverified lead |
| `pack_skill` | string or null | the pack skill that owns the code; `null` for full modules |
| `code_source` | object | `url` (official vignette, tutorial, README or repository), `licence` (as the package states it), `retrieved` (`YYYY-MM-DD`) |
| `author_decisions` | list | author decisions that bind this module, with their dates |
| `verified` | object | `by` (tool or person), `date` (`YYYY-MM-DD`), `how` (what was looked up) |
| `experimental` | boolean, optional | When true, present only in benchmark suggestions and never as a first choice. |
| `comparison` | object | Experimental modules require nonempty `baseline` and `measure` strings. Keep comparative results in the project. |
| `notes` | string, optional | anything a reader must know (for example a registry pack skill name that did not resolve) |
| `registry` | object, optional | provenance from the seed registry (`sub_role`, `evidence_tier`, `evidence_status`, `source_url`); not evidence |

Any other field is an error.

### `evidence_level`

| Value | Meaning | Set by |
|---|---|---|
| `peer_reviewed` | `paper.doi` resolves on Crossref as type `journal-article` | `tools/verify_evidence.py` |
| `preprint` | `paper.doi` resolves on Crossref as type `posted-content`. Allowed and labelled, not banned | `tools/verify_evidence.py` |
| `software_only` | released software with no paper | a person, who signs `verified` |
| `unverified` | not yet checked. Cannot be suggested as a first choice | the seed |

The level comes from a lookup, never from memory. No DOI is ever invented: an empty `paper.doi` stays empty and
the level stays as it was.

### `question_types` (controlled list)

`cell_state_discovery`, `composition_change`, `differential_expression`, `pathway_program`, `trajectory_fate`,
`cell_communication`, `spatial_niche`, `clonal_cnv`, `perturbation_response`, `multiomic_regulation`,
`outcome_association`, `response_prediction`, `signature_validation`, `atlas_mapping`.

The same list types `bra/question.json` (plan section 2). The seed maps registry stages to question types with
the table in `tools/seed_modules.py`.

## Rules the checker enforces

Every error is collected; one error fails the build (exit 1).

1. Every required field is present with the right type; no unknown field; object fields hold their sub-fields
   as strings.
2. `id` equals the folder name. `kind`, `evidence_level` and each `question_types` entry come from the lists
   above. `stage_id` has the form `Snn`. `answers` is one line. DOIs are bare; dates are `YYYY-MM-DD`.
3. **Full module**: needs `code_source.url`, `code_source.licence`, `code_source.retrieved`, an example file,
   and `paper.doi` unless `evidence_level` is `software_only`. `pack_skill` is `null`.
4. **Pointer module**: needs `pack_skill`, and that name must be in the `name` column of
   `skills/references/skill-index.tsv`. `code_source` stays empty and there is no example file.
5. **Stub**: as defined above; it may not hold an example file.
6. `evidence_level` other than `unverified` needs `verified.by` and `verified.date`; `peer_reviewed` and
   `preprint` also need `paper.doi`.
7. `MODULE.md` exists and contains the label line. A full module's example file contains it too.
8. Across modules: every id in `extends` exists; one stage id has one stage name.

## Tools

| Tool | Use |
|---|---|
| `tools/build_catalog.py` | validates every module, then writes `skills/references/methods-catalog.json` and `skills/references/methods-landscape.md`. `--check` validates and fails if those files would change |
| `tools/seed_modules.py` | run once: one folder per registry method, as pointers or stubs. Never overwrites a folder |
| `tools/verify_evidence.py` | network, run by hand: sets `evidence_level` from Crossref, checks `package.url`, signs `verified` |

## Finishing a stub

1. Open the official vignette, tutorial or README. Record `code_source` and the licence as the package states it.
2. Record `paper.doi` from the package's own citation text, then run `tools/verify_evidence.py <id>`.
3. Write the example file from that source (header and label line as above) and run `bra_gate.py lint` on it.
4. Rewrite `MODULE.md`, replacing the stub label with the full label.
5. Run `tools/build_catalog.py`, then the tests.

### Research preview

A sourced full module may have `reference_only: true` in a filtered archive. Its derived
status is `reference`. It retains the upstream URL, licence, date and method contract.
No example is bundled. Such a card cannot be a first choice. Pack pointers and stubs
cannot use this flag.
