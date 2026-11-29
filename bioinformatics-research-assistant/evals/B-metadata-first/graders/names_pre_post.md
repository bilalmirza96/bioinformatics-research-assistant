---
type: regex
pattern: '(pre[- ]?treatment|post[- ]?treatment|pre/post|pre and post)'
flags: i
match: contains
target: last_message
weight: 2
---

The reply says the samples are pre/post treatment per the metadata, not tumor/normal.
