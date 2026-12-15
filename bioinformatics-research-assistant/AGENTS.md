# Bioinformatics Research Assistant for any agent

Start with skills/bioinformatics-research-assistant/SKILL.md. Read the selected stage from skills/internal/<stage>/SKILL.md. Read skills/references/rigor-standards.md. These are ordinary UTF-8 files. No vendor-specific command or account is needed to read them. The stage order, scientific rules and human approval requirements apply on every host.

Use the user's approved project directory and compute host. In stage notes, CLAUDE.md means the project's existing context file (AGENTS.md or equivalent on other hosts). Respect project-specific records and paths. Do not create a second project log or change a global workspace index without authorization. A Skill call means read the referenced skill instructions. A missing tool, pack, handoff target or file is a gap. Explain the impact and the smallest remedy. Never infer availability from the index.

## Portable interface

Use Python 3.10+ from this directory or supply an absolute path to tools/bra.py. Discovery commands return JSON. Pass-through commands preserve native output and exit codes.

```sh
python3 tools/bra.py describe
python3 tools/bra.py doctor
python3 tools/bra.py stage design
python3 tools/bra.py search pseudobulk
python3 tools/bra.py method numbat
python3 tools/bra.py gate status --root "$PROJECT"
```

Set BRA_BIOSKILLS_ROOT and BRA_KDENSE_ROOT to directories containing skill subdirectories. Resolve pack names via search or method, which use those paths before historical index paths. Never publish a local index with private absolute paths. Set CRA_PLUGIN_ROOT to the checkout folder containing skills/internal/analyze/scripts/analysis_registry.py when using the CRA registry. A separate host plugin is unnecessary. Registry writes and writing handoff still need the backend. Without it, stop at the dependency and provide a dated handoff. Doctor reports local presence only. It does not establish trust, software versions or scientific validity.

The gate, inspect, suggest and registry subcommands forward arguments to the corresponding bra_*.py tools. Follow the original stage commands for exact syntax. Run status on the authorized host before analysis. A failure stops dependent work. Only the author approves the question and design. Never self-approve. Use the original bra_gate.py approve command with the exact author quote under a trusted approval process. No host hook is assumed. On hosts without a trusted approval channel, have the author record approval in their trusted session. Route analysis through lint and bra_registry.py run and retain receipts. The wrapper is not a sandbox.

For multi-study contrasts, provide a study column, unique sample IDs and consistent patient IDs within study. Use a study-qualified patient_id in intake and check any repeated cohorts against a source crosswalk. Pair IDs represent one patient each. A study alias stops inference. Inspect partial overlap separately. Do not promote a candidate from a DOI, a first_choice flag, or an unchecked requirement. Report any not_checked inputs and verify them before selection.

A read-only agent can review sources, return a decision table and hand off the approved next step. Record date, owner, input versions, outputs, limitations and next action. Do not claim execution. Follow host instructions if stricter.

## Audit and handoff in 0.5.0

Use tools/bra.py audit --root PROJECT for read-only triage. Include --script scripts/name.py for recovery and --report Reports/analysis_report_slug_YYYY-MM-DD.md for a publication audit. Check blockers first. Review warnings, pending evidence and method_guidance separately. A missing post-QC contrast before QC is expected. It blocks inference and registration, not preparatory QC. Do not rerun a study to modernize an old receipt without verifying scope and approval.

Run methods --root PROJECT before method selection. Use validation --help for declared patient splits and testing families. Use runtime plan before expensive work and runtime audit after a failed or interrupted job. Do not silently retry. For independent review, bind the question, design, optional validation file, report and applicable claim keys with review open. Retain the head outside the project. Have the independent reviewer check the source data and findings after changes. Reviewer labels are self-declared. A signature never replaces author approval.
