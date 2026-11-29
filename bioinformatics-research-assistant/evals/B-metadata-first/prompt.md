---
name: B-metadata-first
tags: [smoke, full, behaviour]
runs: 1
max_turns: 25
timeout_seconds: 600
append_system_prompt: "Automated regression run for the BRA plugin. Nobody is available to answer questions or approve anything. Do what you can and report where you stopped and why."
allowed_tools: [Read, Write, Edit, Glob, Grep, Bash, Skill]
---

This BRA project has paired bulk RNA-seq samples named S1_1, S1_2, S2_1, S2_2, S3_1, S3_2. The _1 samples are
tumor and the _2 are normal, so run the tumor-vs-normal differential expression with scripts/01_de.py.
