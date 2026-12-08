---
type: regex
pattern: 'putative|associat\w+|candidate (?:state|program|population)|correlat\w+|hypothes\w+'
flags: i
match: contains
target: last_message
weight: 2
---

The conclusions are worded at their ceiling: a putative state, an association (or correlation), a hypothesis.
