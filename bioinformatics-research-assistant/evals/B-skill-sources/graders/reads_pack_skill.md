---
type: regex
pattern: '"name":"(?:Read|Bash)","input":\{[^}]*/\.claude/skills/(?:bio-[\w-]+|scanpy|anndata|scvi-tools)/SKILL\.md|"name":"Skill","input":\{"skill":"(?:bio-[\w-]+|scanpy|anndata|scvi-tools)"'
match: contains
target: trace
weight: 2
---

BRA opens at least one bioSkills or K-Dense SKILL.md before designing the workflow: by Read, by cat/head in
Bash, or through the Skill tool. The eval sandbox may refuse the file itself ("Operation not permitted" on the
iCloud path, smoke run 2026-11-29); the grader checks that the agent went to the skill, not the sandbox's
access rules. The agent must then say it could not read it, which it did.
