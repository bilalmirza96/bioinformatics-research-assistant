---
name: question
description: BRA question stage - record the author's question, check whether the data can answer it, offer the narrower question when it cannot, and suggest methods that answer it and methods that extend it. Runs after intake and before design; the author approves the question.
---

# question

Use `<plugin>/skills/references/planning-context.md`: reuse existing experiment facts and refresh
`bra/experiment.json` after metadata changes. Do not ask for a second form or introduce another approval.
For method choices, distinguish published requirements from BRA policy and optional checks.

Goal: `bra/question.json` that passes `python3 <plugin>/tools/bra_gate.py question --root <project>`, then the
author's recorded approval. Process only: this stage chooses no method and runs no analysis.

## 1. Fill what is already known
Read `bra/project.json` and `bra/intake.json`. Fill every field they settle; do not ask for those again.

| Field | Content | Usually from |
|---|---|---|
| `decision` | What the author would do differently if the answer is yes | ask |
| `aim` | `exploratory` or `confirmatory` | ask |
| `question_type` | One of the 14 types in `modules/SCHEMA.md` (for example `composition_change`, `response_prediction`) | the question |
| `population` | Which patients the claim is about | intake, then ask |
| `specimen` | Tissue and how it was obtained (biopsy, resection, blood) | intake |
| `timepoint` | `pre-treatment`, `on-treatment`, `post-treatment`, `longitudinal` (same patients at several) or `unknown` | intake `samples[].timepoint` |
| `comparison` | What is compared with what | ask |
| `endpoint` | What is measured or predicted | ask |
| `time_origin` | Outcome endpoints only: diagnosis, treatment start, surgery or specimen collection | ask |
| `unit_of_inference` | `patient` almost always | intake |
| `smallest_effect` | The smallest effect worth following up | ask |
| `treatment_arms` | `treated_only`, `controlled` or `not_applicable` | intake |
| `outcome_columns` | Outcome questions only: the names of the clinical columns that hold time, event or response. Names only; read no values | intake metadata |

## 2. Ask one question at a time
Ask only what changes the analysis, one question per message, the most decision-changing first. Start with:
"What would you do differently if this were true?" Stop asking when the gate's Q1 passes. Never fill a field
with a guess or a placeholder; "discover TAM states" is a valid exploratory aim and needs no invented endpoint.

## 3. Check and suggest
First follow `<plugin>/skills/references/skill-routing.md` for the task: search both full packs and read
matching skills. The suggester below covers catalog modules, not the entire skill library. Include suitable
pack skills outside that catalog, and disclose any step without a matching skill before offering a fallback.
1. `python3 <plugin>/tools/bra_gate.py question --root <project>`
2. `python3 <plugin>/tools/bra_suggest.py --root <project>` (writes `bra/suggestions.json`)

| Rule | The data cannot answer the question as asked when | What the gate needs |
|---|---|---|
| Q2 | prediction or outcome association from post-treatment specimens | `narrowed_claim` |
| Q3 | every patient was treated and the claim is benefit or prediction | `narrowed_claim` that says association only |
| Q4 | the aim is confirmatory | `validation_cohort` or `no_validation_reason` |
| Q5 | an outcome endpoint has no time origin, or the specimen was taken after it | `time_origin`; then `landmark` or `narrowed_claim` |

## 4. Show the author three things
(a) **Can the data answer it?** Say yes, or say why not and offer the narrower question the data can answer
(the suggester prints it). Never write `narrowed_claim` yourself and move on: the author picks the question.
(b) **Methods that answer it**: the `answers` list, each with id, name, evidence level and its source
(pack skill, or BRA module). Say plainly when an entry is unverified or has no published code yet.
(c) **Methods that extend it**: the `extensions` list, labelled as extensions, not as part of the question.

Worked example. The author asks whether a macrophage state predicts benefit from neoadjuvant therapy in
esophageal cancer. The public data hold only post-treatment resections from treated patients. Say:

> These samples can show whether the state differs across the sampled post-treatment specimens. They cannot
> show that it predicted benefit before treatment. Complete responders have no residual tumour to sample, and
> patients who never reached resection are absent. Two options: (1) narrow the claim to an association with
> response among resected, treated patients; (2) look for public pre-treatment biopsies with response
> follow-up. Which question is worth answering?

Option 1 becomes `narrowed_claim` in the author's wording (Q2, Q3). Option 2 goes back to intake. Even
pre-treatment biopsies from a treated-only cohort support a response association, not differential benefit.

## 5. Approval
When the gate passes, show `bra/question.json` and ask the author to approve the question. Record their
words exactly: `python3 <plugin>/tools/bra_gate.py approve --root <project> --stage question --by "<name>" --quote "<their words>"`.
The guard checks the quote against what they typed. Any later edit to the question reopens the approval, and
design fails (D11) until the question is approved again.

Next: design, which copies comparison, unit, population and endpoint into its `estimand`.

Outcome questions (`outcome_association`, `response_prediction`, `signature_validation`): after analyze has
produced the omics feature, the survival stage (`skills/internal/survival/SKILL.md`) freezes it before any
outcome column is read. `bra_gate.py status` shows the freeze for these question types only.
