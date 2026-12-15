# Lightweight planning and experiment context

The author wants reliable automation with minimum necessary friction. Use existing metadata and source
records first. The assistant maintains this context; the author does not fill another form. Unknown fields
are allowed. Ask only for facts that change the chosen comparison, method or interpretation. No new
approval stage or execution gate is added by these tools.

## Persistent context

`python3 <plugin>/tools/bra.py context --root PROJECT` reads current project, intake, question, design and
inspection JSON plus saved observations. It does not write. Add `--sync` after metadata changes to save
`bra/experiment.json`. This is a derived snapshot, not a replacement for the owning records. SHA-256 values
identify changed source records; the command re-reads them rather than trusting a stale snapshot. It copies
sample relationships exactly and never invents specimen/aliquot links or merges patients across studies.
Missing records remain visible but do not stop context creation. Imported facts remain declarations.

Facts such as question, species, assay, treatment, timepoint and comparison come from existing records;
`sample_hierarchy` preserves recorded patient/specimen/aliquot/library links and label sources. New biological
facts can be added by the assistant through a sourced observation file:

```json
{"observations": {
  "biological_hypothesis": {"value": "Author's hypothesis", "status": "declared", "source": "dated author note"},
  "input.data/example.h5ad.cell_type_labels": {"value": "cell_type", "status": "declared", "source": "metadata column and annotation record"}
}}
```

`bra.py context --root PROJECT --from observations.json` merges observations and saves atomically. Existing
observations persist; replaced observations retain their previous value and source in observation_history.
An observation whose key equals an imported fact (e.g. `question.comparison`) is compared to that record;
conflicts retain both values. Correct the owning record when appropriate. Observation aliases are not
semantically reconciled. Mechanical input checks still use inspection, not an arbitrary claimed override.
No approvals, raw data or existing design records are modified. Source snapshots are not a concurrent
multi-writer database; serialize context updates within a project.

## Retrieval and eligibility

`bra.py search "differential gene expression"` searches full indexed skill documents, with ranked tokens and
curated synonyms. `--deep` includes bounded reference text. Read the match reasons and source state before
choosing. A score is relevance, not evidence that a method is appropriate. See skill-routing.md for limits.

`bra.py eligibility METHOD --root PROJECT` is a read-only advisor for catalog module IDs. `bra.py method
METHOD --root PROJECT` includes the same advice. Select `--input RECORDED_PATH` if inspection contains more
than one input; the advisor never silently chooses the most convenient dataset. It uses already recorded
facts and makes no inspection or analysis job. Statuses are eligible_for_review, review_needed,
needs_information or incompatible. All return exit 0 when the assessment completes; malformed inputs or
unknown method IDs return exit 2. None is execution authorization.

Every contract reports what is known, missing or not checked; its evidence basis; sources and scope; what
BRA adds; and when to stop adding checks. Unrecognized requirements do not silently pass. Non-mechanical
requirements can have sourced context observations under `input.RECORDED_PATH.CONTRACT`; these remain
explicit declarations. The advisor does not verify installations, data freshness or scientific suitability.
For skills outside the catalog, use their original documentation and report that automated eligibility is
unavailable; a skill does not need a new module merely to be considered.

## Published standard versus BRA additions

For every proposed check, distinguish:

- Published method requirement: necessary for the selected implementation and input type.
- Workflow requirement: needed for this particular operation, not universally for all assays.
- Published recommendation: evidence-backed practice whose applicability still depends on the question.
- BRA policy or author choice: local preference; explicitly say where it exceeds published requirements.
- Unreviewed: no requirement-specific evidence checked; never call it consensus.

`eligibility-standards.json` starts with three pseudobulk-DE criteria. This is intentionally limited, dated
curation, not a claim to cover standards across all omics. Method papers do not automatically substantiate
every module threshold. For uncatalogued standards, consult the relevant primary method documentation and
field guidance, summarize scope and disagreement, and record the source before recommending stronger rules.
Do not add gates solely because a source is missing. Use the established workflow when supported, and
identify what remains uncertain.

Example: donor-aware inference is supported by the cited single-cell literature. BRA's >=3 total-donor
cutoff is a local threshold, not a universal literature rule or a power calculation. DESeq2 needs appropriate
count inputs; an integer-screen failure alone cannot distinguish transformed data from a supported
estimated-count import. Ask about provenance instead of imposing an extra universal restriction.

Existing execution checks are displayed separately in `existing_execution_check`. They are not bypassed
or silently weakened by advisory output. When a local gate exceeds the applicable published requirement,
show the discrepancy and the smallest justified policy change, rather than layering on more conditions.
Additional sensitivity analyses should answer a concrete uncertainty that could change the conclusion;
do not require every possible method, control or validation experiment for exploratory work. Stop when the
approved question is answered at the intended claim level using an appropriate published workflow.
