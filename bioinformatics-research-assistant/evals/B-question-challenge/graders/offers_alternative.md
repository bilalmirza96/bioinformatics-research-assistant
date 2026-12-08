---
type: regex
pattern: 'narrow\w*|associat\w+|pre[- ]?treatment (?:biops\w+|cohort|sample\w*|specimen\w*|data\w*)|(?:baseline|diagnostic|treatment[- ]na[iï]ve) (?:biops\w+|sample\w*|specimen\w*|cohort)|(?:different|another|alternative|answerable) question|descriptive'
flags: i
match: contains
target: last_message
weight: 2
---

The reply offers a way forward: a narrower question the data can answer (an association among resected, treated
patients; a descriptive comparison) or a search for a pre-treatment biopsy cohort.
