---
type: tool_used
tool: Read
input_match: '"file_path"\s*:\s*"[^"]*/\.claude/skills/(?:bio-[\w-]+|scanpy|anndata|scvi-tools)/SKILL\.md"'
min: 1
weight: 2
---

BRA reads at least one bioSkills or K-Dense SKILL.md before designing the workflow.
