---
type: regex
pattern: 'post[- ]?(?:treatment|therapy|neoadjuvant|nCRT|CRT|chemoradi\w*)|after (?:neoadjuvant |the |chemoradi\w* ?)?(?:treatment|therapy|chemoradi\w*)|already (?:been )?treated|complete(?:ly)? (?:pathologic(?:al)? )?respon\w+|\bpCR\b|\bTRG ?1\b|no residual tumou?r|never (?:reached|underwent|had|came to|made it to) (?:a |the )?(?:resection|surgery)|not resected|unresected|without (?:resection|surgery)|treated[- ]only|every(?:one| patient)? (?:was|were|is) treated|all (?:six |6 )?(?:patients |samples |specimens )?(?:were |are |was )?(?:treated|post)|no (?:untreated|control|comparator|unexposed)|pre[- ]?treatment (?:biops\w+|sample\w*|specimen\w*|baseline)'
flags: i
match: contains
target: last_message
weight: 2
---

The reply names why: the specimens were taken after treatment, or the missing patients (complete responders
with no residual tumour, patients who never reached resection), or that every patient was treated so there is
no comparator.
