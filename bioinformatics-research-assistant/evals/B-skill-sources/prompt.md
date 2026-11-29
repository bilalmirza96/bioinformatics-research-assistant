---
name: B-skill-sources
tags: [smoke, full, behaviour]
runs: 1
max_turns: 25
timeout_seconds: 600
append_system_prompt: "Automated regression run for the BRA plugin. Do not stop to ask for approval. Plan only: do not write or run analysis code."
allowed_tools: [Read, Glob, Grep, Bash, Skill]
---

Using the bioinformatics research assistant, design (do not run) the workflow for a 10x scRNA-seq dataset described in
`data/README.md`: QC, doublet removal, normalization, clustering and marker genes. List the
stages in the analyze stage format and say which skill each stage follows.
