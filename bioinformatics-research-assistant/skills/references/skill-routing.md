# Established skills first

Apply this on every BRA task, including planning, resuming and changing a workflow. Existing stage order,
scientific constraints and CRA handoffs still apply. Discovery does not authorize execution.

1. Break the task into steps. Search both full bioSkills and K-Dense indexes for each step, using the task,
   assay, method and library names and synonyms. Use `python3 <plugin>/tools/bra.py search TERM` or search
   `skills/references/skill-index.tsv` directly. Search terms separately: the CLI uses a literal substring,
   not semantic search or an OR query. Do not limit discovery to curated profiles, module pointers, the
   suggester, remembered workflows or the skills advertised in the current host's tool menu.
2. Resolve candidates through the portable interface and read their actual SKILL.md files and relevant
   referenced instructions before choosing. Respect BRA_BIOSKILLS_ROOT and BRA_KDENSE_ROOT when configured;
   otherwise use indexed paths. All indexed K-Dense skills are candidates, not only library API skills.
   Check task fit, inputs and limitations; a related name alone is insufficient. Use complementary skills
   when useful. Existing BRA scientific rules and handoff boundaries still win.
3. If index searches find no fit, search descriptions and relevant text in the configured installed pack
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

## Search output contract

`bra.py search TERM` returns a schema-2 JSON object, replacing the earlier bare list. Consumers must read
`matches` for candidates and display `message`, `gap`, `blocked_paths` and `next_action` to the user.
`status` is `matches_found`, `no_matches`, `access_blocked` or `partial_access`. A no-match result explicitly
reports an unresolved index-coverage gap; it does not prove no suitable skill exists anywhere. A readable
candidate is not a verified task match. `source: review` still requires source review. Search returns exit 0
for a completed lookup (including a gap), and exit 2 for an empty query. Always inspect the status.

Installed coverage can differ by host and date. Check readable files before claiming access; an index count
or source hash alone does not establish scientific suitability or successful execution.
