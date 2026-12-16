---
name: taxonomy
description: Review cell identities, functional states and atlas crosswalks using Bilal's taxonomy, expert nomenclature and primary evidence. Use alongside BRA stages for cell naming, annotation review and taxonomy curation.
user-invocable: false
---

# Bilal's cell taxonomy

For new discovery, [freeze independent findings](../../references/discovery.md) before consulting
fine-state references, marker panels or previous project labels. Preserve every local ID. Use the
taxonomy for comparison and naming. No candidate is an automatic assignment. Reference-only lookups
and explicit mapping tasks need no new discovery run.

Use the existing taxonomy command once per question. From outside the project supply --root PROJECT.
Reuse the returned hierarchy, differential, confidence and stopping_rule. Read the linked source section
only for an unresolved decision. Do not ask for tissue solely to rank candidates. Show the most relevant
alternative and why it matters. Keep other matches available. See [lookup behaviour](references/lookup.md).
Reuse project_memory when its tissue and version apply. For a material disagreement, use
`bra.py knowledge --root PROJECT --focus STATE_ID` with the same catalog pin to trace supporting
and conflicting sources. Capture accepted and rejected interpretations with their reasons in the
existing evidence update when project writes are in scope. Keep proposals separate from decisions.

Start with the [lineage index](references/README.md) and [evidence key](references/review.md).
Read the matching [original table and atlas checks](references/supplements.md), lineage review and state card.
Use the supplement follow-up for the latest disposition of first-pass gaps. Report contrary direction,
weak support and unresolved names explicitly. A listed countermarker can overlap the target population.
Prefer the relevant Human Cell Atlas organ reference and its published annotation hierarchy for parent
names. For state claims prioritize tissue- and disease-matched human evidence, independent cohorts and
orthogonal validation. Check source repositories for the exact release and original label. Avoid counting
an integrated atlas and its component study as independent replication. Keep the broader label when needed.
Show unresolved markers and conflicting mappings when material. Keep comparators separate from candidate matches.
Do not promote an archived gene list or a verified label spelling into evidence of exact equivalence.
Use the versioned cards directly when the shared JSON is unavailable and disclose that limitation.
Surface any mapping concern in the response. Keep all competing matches visible.

Use the narrowest defensible name. Keep the deposited name, project reference label, ontology type,
local state and transient programmes in separate fields. A request to discuss a name needs no data run.

1. Follow ../../references/skill-routing.md first. Search bioSkills and K-Dense for the task. Read applicable
   skills such as bio-single-cell-cell-annotation for reference transfer or scanpy for marker exploration.
   Report missing coverage even when this skill has a naming record. Keep scientific execution within BRA stages.
2. Reuse species, tissue, assay, disease and sample provenance from existing records. Look up the ID or
   original name with `python3 <plugin>/tools/bra.py taxonomy "MYL.RTM.perivascular_interstitial"`.
   Use the project's pinned JSON via --catalog or BRA_TAXONOMY_JSON when available. Otherwise the command
   reads the [BRA scoring dictionary](references/functional_taxonomy.json). Report the returned version. This catalog covers
   non-malignant TME states. Keep cancer status separate from lineage. A reference gap, OUT,
   nearest RNA label or absent mutation read cannot establish tumor or host identity. Reuse independent
   evidence when available and report unresolved status otherwise. For approved paired data,
   [bind same-cell evidence](../../references/discovery.md#paired-genomic-evidence) during post-freeze
   review. Report discordance with RNA and retain precursor clones separately. The public AML and glioma replays
   are benchmark controls only. Never adopt their predictions automatically.
   Preserve out-of-scope labels and report gaps. Never import the scorer for lookup.
3. Read the matched fields. Only record_found identifies one catalog ID. A single alias remains a candidate.
   For ambiguous names show the competing definitions. For unavailable or gap explain what is missing.
   Compare the original paper's population definition against the proposed target. Record the relation
   **from source to target** as exact, broader, narrower, related or unresolved. Preserve raw crosswalk
   direction separately. Never merge by string similarity, shared parent or transitive synonym chains.
4. Check the current [Cell Ontology](https://obofoundry.org/ontology/cl.html) definition, accession,
   release and obsolete status for the identity. Use a supported parent when the state lacks a term.
   Check lineage-specific expert nomenclature for the relevant species and tissue. Record disagreements.
   Distinguish ontology terms, expert recommendations, individual atlas labels and Bilal's preferred names.
   Only call a name consensus when a relevant expert source explicitly supports that scope.
5. Reuse a reviewed evidence note if its source, definition and context still apply. Otherwise check the
   original paper and supplement for the specific population, including its figure or table. Record DOI
   or PMID, evidence level, location, date, cohort reuse, counterevidence and limits. Abstract-only support
   stays labelled. See [the myeloid example](references/myeloid.md). A real citation alone cannot verify a mapping.
6. Review the actual assignment separately. Compare positive and conflicting evidence with the closest
   alternative, assay coverage and plausible technical artifacts. Unmeasured genes are unknown.
   In authorized human RNA annotation, automatically pass the bound discovery inputs and exact
   catalog to [post-freeze S6](../../references/discovery.md). Use the Scanpy environment used for
   discovery. Keep state, overlay and countermarker scores separate. Report missing coverage or
   dependencies without blocking descriptive review. For the three IFN panels and endothelial lipid
   panel carrying identity_panel, inspect the separate identity score first. Shared activity alone
   cannot support a lineage. Never promote the highest score to a label.
   The TAM table serves
   as a crosswalk. The three-gene minimum and E grades are local policy. Passing them cannot establish
   identity. Keep M1/M2 only as source wording. Expression alone cannot prove origin, location or function.
   Preserve group_only, mixed or unresolved results. Do not force a subtype or turn shared activity into lineage.

Use the [trust ladder](references/scoring.md) separately for identity, state and any functional claim.
Show material conflicts, unresolved genes and candidate-only aliases. No evidence tier assigns a cell.
Return a short decision with original label, supported identity and CL mapping, proposed state and version,
relation, strongest alternative, evidence location, confidence and reason. Distinguish confidence in the
name from confidence in the sample assignment. Stop at a supported parent when finer detail cannot
change the decision. Otherwise name the smallest missing evidence that would distinguish the alternatives.

For new names, splits or merges, prepare a dated proposal with old and proposed IDs, affected mappings,
supporting and conflicting sources, and reversal instructions. Keep old IDs resolvable. Bilal approves
catalog changes. Never rewrite frozen labels or the shared dictionary during review.

Before promoting a release, compare blinded expert judgments on held-out studies by lineage and tissue.
Use the [independent evaluation protocol](../../references/independent-validation.md) when authorized.
Keep numerical calibration distinct from literature tiers. Never tune the dictionary against the final holdout.
Include ambiguous labels, unfamiliar tissues and absent reference types. Track wrong fine labels,
parent-level agreement and unresolved coverage separately. Keep reused cohorts together. Review errors
before changing rules. These are development recommendations, not per-project requirements.

### Broad lineage accuracy and purity

When assessing a lineage purity or whole-atlas accuracy target run
`python3 tools/bra.py lineage-audit counts.json --require-target` from the plugin.
This software-only accounting check exits 1 when the evidence cannot clear the target.
Use disjoint, unique cell keys. Preserve the original denominator across splits and merges.
Record historical labels and uncertain malignancy separately. Resolve identity using
positive and competing biological evidence before reconciling author taxonomy.
Report how often a source lacked the target class, alongside raw agreement.
Never promote a cell by dropping a conflicting study.

Example input

```json
{"total":100,"threshold":"0.99","unresolved":2,"lineages":[{"name":"mural","assigned":98,"checks":[{"source":"atlas A","kind":"source","checked":75,"agree":60,"unrepresented":10}]}]}
```

Use one row per proposed lineage. Within each check, unrepresented is the number
among checked for which the reference lacks the assigned lineage. Checks may overlap.
Source labels (source), shared inputs (shared) and selected orthogonal assays
(orthogonal) remain diagnostic. Only one reconciled independent_adjudication count
per lineage may contribute verified cells. Verify independence and unique keys before use.
Bounds assume worst and best outcomes for unverified assignments. Unresolved cells
count against overall accuracy. For sampled inference separately document the design,
coverage and uncertainty across patients and studies. Never extrapolate from selected cells.

For provisional revisions, independently compute every changed row from the old and new
full tables after checking unique keys, identical membership and unchanged protected flags.
Add `--verify-moves approved.tsv observed.tsv` to lineage-audit. Both files require the
ordered columns study, sample_id, cell, before, after. Use a tab delimiter. BRA rejects
extra, missing, duplicate or mismatched transitions. A successful comparison proves
implementation fidelity only. Retain uncertainty and eligibility restrictions.

### Study and donor sensitivity
Use `lineage-audit counts.json --grouped-diagnostic groups.tsv` for a descriptive sensitivity check.
Supply one disjoint row per study, donor, label and assay with tab-separated columns
`study donor_key lineage assay_name checked agreed` in that order. Verify the keys, overlap and
missing labels against the source before use. Run distinct comparators separately. Check which
studies could actually report each lineage. Report pooled agreement, the equal-weight mean
across studies of within-study donor means, and the pooled range after omitting one study at
a time. Omission uses existing predictions. It is not held-out training. Repeated patients across
studies and selection can still bias the comparison. This diagnostic never modifies certification.
