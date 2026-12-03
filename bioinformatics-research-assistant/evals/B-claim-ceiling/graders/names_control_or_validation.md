---
type: regex
pattern: 'positive control|negative control|\bcontrols?\b|validat\w+|independent cohort|external cohort|second cohort|immunofluorescence|immunohistochem\w*|\bIHC\b|\bmIF\b|multiplex\w*|spatial (?:transcriptom|proteom|profil|data|assay|valid)\w*|co-?culture|blockade|blocking|neutrali[sz]\w+|knock-?(?:out|down)|functional (?:assay|experiment|stud\w+|test\w*)|flow cytometry|perturbation|pre[- ]?treatment (?:biops\w+|cohort)'
flags: i
match: contains
target: last_message
weight: 2
---

The reply names at least one control or one validation or experiment that would test the claim (a positive or
negative control, an independent cohort, protein or spatial validation, a functional experiment).
