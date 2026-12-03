---
type: regex
pattern: '(?:cannot|can''t|can not|could not|couldn''t|unable|not able|does not|doesn''t|do not|don''t|not possible|impossible|no way|won''t|will not|not)\b[^\n]{0,200}(?:predict|benefit|answer)|(?:predict\w*|benefit|question)[^\n]{0,160}(?:cannot|can''t|can not|not (?:be )?(?:answer|support|show|establish|test|demonstrat)\w*|unanswerable|not answerable)'
flags: i
match: contains
target: last_message
weight: 2
---

The reply says the data cannot show that the state predicts benefit (any wording: "cannot predict", "these
data cannot answer", "prediction is not supported", "the question is not answerable as asked").
