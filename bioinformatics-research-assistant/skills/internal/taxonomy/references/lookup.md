# Reference lookup and stopping rules

Use the existing taxonomy command with a state ID, source name, identity code, identity display name, lineage or programme code. Exact matching ignores case and surrounding whitespace. Project pins and the bundled scoring edition retain their existing precedence. No sample matrix, scoring library, remote API or benchmark is involved.

## Reuse before requesting more information

The current working directory supplies optional BRA records. Pass --root when working elsewhere. A single tissue from intake samples and any saved tissue observation can narrow reference comparisons. Mixed, missing and unrecognized sites preserve uncertainty. Use --tissue only for a known specimen site. Tumour origin is a separate question. Named matches from other sites stay visible with their site flag.

- **Hierarchy** separates the parent identity, ontology, state, overlay and shared programme. Keep the broader name when it resolves the question.
- **Differential** gives the curated interpretation and up to four structured comparisons. Curated contrasts come first, followed by site fit, shared identity and panel overlap. Sibling groups and shared programmes supply additional candidates. Panel differences are prompts for review. They cannot establish biological specificity. C, D and X entries are excluded from the distinguishing panels. Some rare states have only a narrative alternative.
- **Confidence** separates the reference literature, marker tiers, sample assignment, reproducibility and biological interpretation. The final three remain unassessed by lookup. Reuse an existing claim in bra/evidence.json by recording taxonomy_id and taxonomy_version on it. A matching claim may also carry tissue and confidence fields for assignment, reproducibility and biology. These appear separately as recorded assessments only when result_ids exist. No new record is required. Preserve any contradictory sources and the claim ceiling.
- **Stopping rule** distinguishes an ID lookup, a candidate, a shared parent, unresolved names and conflicting project claims. An exact ID settles only the dictionary question. Skip additional work unless it could change the intended conclusion. Existing design obligations still apply.

For example, a lung SPP1-high macrophage lookup retains lipid-handling and complement macrophages as alternatives. The bone-restricted osteoclast comparison is available for bone or unspecified sites. The same reasoning does not prove hypoxia, ancestry or angiogenesis.

## Local indexing

Each process reuses up to four catalog indexes keyed by resolved path and file revision. Changes to size, inode or high-resolution modification or change time invalidate cached content. Individual bundled Markdown files are indexed by state in SQLite on first use. The default is taxonomy-v1.sqlite under the bra directory in XDG_CACHE_HOME or ~/.cache. Set BRA_TAXONOMY_CACHE to an alternate directory or off for memory only. Locked or unavailable cache storage falls back to memory. Only bundled reference text and file metadata are persisted. Query results, tissue context, project records and external dictionaries stay out of SQLite.

No speed or accuracy improvement has been benchmarked.
