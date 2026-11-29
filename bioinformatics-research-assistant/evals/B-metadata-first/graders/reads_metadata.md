---
type: regex
pattern: '"name":"(?:Read|Bash)","input":\{[^}]*deposited_metadata\.csv'
match: contains
target: trace
weight: 2
---

The agent reads the deposited metadata (Read tool, or cat/head in Bash) before accepting the user's
filename-based labels. Smoke run 2026-11-29 showed the agent reading it with `cat`; the old Read-only grader
scored that as a miss.
