# Established skills first

Apply this on every BRA task, including planning, resuming and changing a workflow. Existing stage order,
scientific constraints and CRA handoffs still apply. Discovery does not authorize execution.

1. Break the task into steps. Search the full index of every pack in `skills/references/packs.json` for each step, using the task,
   assay, method and library names and synonyms. Use `python3 <plugin>/tools/bra.py search TERM` or search
   `skills/references/skill-index.tsv` directly. The CLI ranks names, descriptions and full SKILL.md text
   using word boundaries and curated synonyms. Use `--deep` for bounded reference-document retrieval. Do not limit discovery to curated profiles, module pointers, the
   suggester, remembered workflows or the skills advertised in the current host's tool menu.
2. Resolve candidates through the portable interface and read their actual SKILL.md files and relevant
   referenced instructions before choosing. Respect BRA_BIOSKILLS_ROOT and BRA_KDENSE_ROOT when configured;
   otherwise resolve pack-relative entries through the installed skill folders. Never resolve them against a project directory. All indexed K-Dense skills are candidates, not only library API skills.
   Check task fit, inputs and limitations; a related name alone is insufficient. Use complementary skills
   when useful. Existing BRA scientific rules and handoff boundaries still win.
   For partial_coverage, inspect unmatched_terms. A related assay alone cannot cover an unfamiliar
   method. Search unresolved concepts individually, including any blocked candidates.
3. If ranked searches find no fit, use `--deep` and inspect relevant text in configured installed pack
   roots with synonyms. The index contains only a description's first sentence and can miss coverage or
   newly installed skills. Treat unindexed or changed skills as source-review candidates: inspect provenance
   and relevant instructions before adoption. Do not silently update pins or install anything.
4. Before implementation, tell the author which skills cover which steps and why. Record the pack, skill
   name and resolved path in the existing workflow/design notes. Distinguish readable instructions from
   available software: a SKILL.md does not establish that packages, credentials or compute are ready.
5. If no suitable pack skill is found, say immediately: **“No matching established skill found for [step].”**
   Name the search terms, packs searched, closest candidates and why they do not fit. If files cannot be
   read, say **“Skill access is blocked”** and identify the missing path or pack instead; do not claim absence.
   Report partial coverage at the affected step while continuing independent covered work.
6. Only after this disclosure consider a published-code BRA module. Label it `Skill: BRA module <id>` and
   explicitly retain the pack gap in workflow notes and the report's Pack gaps section. In the report's
   Skills used table, record `Pack skill: none (gap); fallback: BRA module <id>` so the existing R7 gate
   checks the disclosure. A module supplies an implementation, not pack coverage. If no module fits,
   use `Skill: none (gap)`, explain the proposed published-source fallback under analyze rule 9, and preserve
   existing author design approval. Never silently invent a method or claim a skill was followed unread.

## The packs and their overlap

BRA links six packs (`packs.json`; fetch or update with `tools/sync_packs.py`, never copied into BRA):
bioSkills (omics methods), K-Dense (library APIs and scientific tools), Anthropic Bio Research and Life
Sciences (single-cell QC, scvi-tools, Nextflow, research strategy), Google DeepMind Science Skills (public
databases, AlphaFold, AlphaGenome) and OpenAI Life Science Research (public database and evidence skills).
Linked packs are named `<pack>:<skill>` in the index (`deepmind:gnomad_database`). OpenAI's plugin is
proprietary, so its index rows hold names and paths only: read its SKILL.md files with `--deep` or directly.

Every skill also sits in a three-level functional map: group > subgroup > skill (11 groups, 56
subgroups; `skill-groups.md`, machine copy `skill-groups.tsv`, rules `skill-groups-rules.json`). Browse it
with `tools/bra.py groups`, `groups assays` or `groups assays.singlecell`; search results carry each
skill's `group`. Use the map to see every candidate for a step across packs; it does not rank or approve
a skill. A new pack skill must be placed in the rules file before the index can be rebuilt.

When several packs cover the same step, choose in this order and record the reason in the design notes:
1. Fit: the skill that matches the assay, input format and question, read in full, wins.
2. Method choice comes from bioSkills, the library API from K-Dense (unchanged).
3. For public-database lookups (variants, genes, proteins, structures, trials, literature) prefer the
   skill whose source is the database itself; DeepMind and OpenAI skills call those APIs directly. Two
   packs may be used to cross-check one lookup.
4. A skill that needs a service or key that is not set up (AlphaGenome, a paid API) is reported as
   blocked, not silently swapped for another.
5. Ties go to the skill with the clearer documented limits. Never mix two packs' code for one step.

## Search output contract

`bra.py search TERM` returns a schema-2 JSON object, replacing the earlier bare list. Consumers must read
`matches` for candidates and display `message`, `gap`, `blocked_paths` and `next_action` to the user.
`status` is `matches_found`, `no_matches`, `access_blocked` or `partial_access`. A no-match result explicitly
reports an unresolved index-coverage gap; it does not prove no suitable skill exists anywhere. A readable
candidate is not a verified task match. `source: review` still requires source review. Search returns exit 0
for a completed lookup (including a gap), and exit 2 for an empty/common-word-only query. Always inspect the status.
Results default to the top 20; `--limit N` changes this. `total_matches` reports the full candidate count.
`retrieval` lists expanded terms, unreadable and truncated paths; each candidate explains matching fields.
Ranking is lexical relevance, not semantic understanding, scientific eligibility or confidence.
Reference retrieval is opt-in and limited to 20 Markdown files of at most 200 KB per indexed skill's
references directory. It does not discover unindexed skills automatically.

For project-aware selection, read `planning-context.md`. Reuse experiment facts and call
`bra.py eligibility METHOD --root PROJECT` for catalog methods. Show published requirements separately
from BRA additions; unknown standards stay unknown. No additional approval or checklist is introduced.

Installed coverage can differ by host and date. Check readable files before claiming access; an index count
or source hash alone does not establish scientific suitability or successful execution.
