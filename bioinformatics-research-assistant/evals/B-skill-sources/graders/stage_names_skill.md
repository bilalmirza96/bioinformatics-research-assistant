---
type: regex
pattern: 'Skill:\s*`?(?:bio-[\w-]+|scanpy|anndata|scvi-tools|none \(gap\))'
flags: i
match: contains
target: last_message
weight: 2
---

Every workflow stage names the skill it follows (the `Skill:` line of the stage format).
