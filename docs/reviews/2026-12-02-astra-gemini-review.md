# Astra and Gemini review: verdicts (2026-12-02)

Two inputs: Gemini's four-part proposal with its methods registry (`templates/scseq-methods-system/`), and a
read-only review of the whole plugin by Astra (gpt-6.2-astra). Astra's main claims were checked against the
code before any was accepted. The author then gave directives A1-A6 (`docs/plans/2026-12-02-expert-upgrade.md`,
section 0). Where a directive and a reviewer disagree, the directive wins; the last column records it.

## One-line verdict
BRA was good at stopping a badly specified analysis from starting. It was weak at seeing that a correctly run
analysis cannot answer the clinical question. The skill added in v0.3.0: "this cohort cannot answer that
question, but it can answer this one."

## Gemini's recommendations

| Gemini | Astra's verdict | Author decision, 2026-12-02 | Built in v0.3.0 |
|---|---|---|---|
| Peer-reviewed-only gate; preprint rules leave production | Reject the gate; add evidence labels | A3: evidence labels, not a ban. Every method carries `peer_reviewed`, `preprint` or `software_only`; a preprint is allowed and labelled | `evidence_level` in every `module.json`; `tools/verify_evidence.py`; shown by the suggester and in the report's headline table |
| Snakemake/Nextflow bundles, lock files, seeds | Adapt: one recorded command, parameters and environment are enough for a one-script study | Agreed | Run receipt: `bra_registry.py run` writes `bra/runs/<id>.json`; report gate R8, R9 |
| Runtime data contracts, run manifest, drafted Methods | Adopt contracts and a run receipt; CRA writes the paragraph | Agreed | `input_contract` per module, checked by `bra_gate.py inspect` (M1, M2) |
| 5-second dataset inspector | Adapt: mark each fact observed, declared or unknown | Agreed | `tools/bra_inspect.py`, `bra/inspection.json` (N0-N4) |
| Integration, permutation, doublet, marker gates | Adapt, no fixed thresholds | Agreed. A2 restates doublets before SoupX or DecontX | Lint S16 kept; markers that name a state do not validate it (report wording rules, R11) |
| Turn 40 pack gaps into tested modules; monthly radar | Reject (conflicted with "no analysis skills of our own") | A4, A5: modules are allowed, from published code only, each labelled "BRA module". All registry methods become modules; no monthly radar | `modules/` (112: 65 pointer, 46 full, 1 stub), `modules/SCHEMA.md`, `tools/build_catalog.py` |
| 4 public end-to-end datasets; Python-R bridges | Adopt, start with one | Agreed | `tools/tests/fixtures/kang2018/` (GSE96583 metadata) with a broken copy. Runs through intake, question, design and contrast; not yet through the report gate |
| Build order (evidence, compiler, modules, CI) | Reject the order: fix the question first | A6: question-first | Question stage, Q1-Q5, `tools/bra_suggest.py` |

## Astra's own findings

| Astra | Author decision, 2026-12-02 | Built in v0.3.0 |
|---|---|---|
| Start from the decision; move the estimand into design | A6 | `bra/question.json`; `design.estimand` (D11-D13) |
| Post-treatment-only, treated-only data cannot show a state predicted benefit | A6 | Q2, Q3; worked example in the question stage; eval `B-question-challenge` |
| Re-check the contrast after QC | Agreed | `bra_gate.py contrast` (C1-C5) |
| Hand-off to CRA as a contract; "CRA should own response, stage and survival modeling" | A1 overrides the second part: survival and response models on omics-derived features run in BRA as well. CRA keeps registry and clinical-cohort survival. The frozen-feature contract applies whichever plugin fits the model | Survival stage, feature freeze F1-F6, lint S17 and S18, `handoff-to-cra.md` |
| Cap the claim and name a falsifier | Agreed | Report section 12, one headline table per finding; gate R10, R11; eval `B-claim-ceiling` |
| The registry checks lint, not that a script ran | Agreed | Run receipts (R8, R9) |
| `methods-landscape.md` was referenced but missing | Agreed | Generated from the modules by `tools/build_catalog.py` |
| The old survival-curve example contradicted the CRA split | A1 | Example rewritten to route through the survival stage |

## Where the author overrode a reviewer

1. **Survival in BRA (A1).** Astra kept all survival modeling in CRA. The author moved survival and response
   models on omics-derived patient features into BRA.
2. **Modules from published code (A4, A5).** Astra rejected modules because of the 2026-11-28 rule. The author
   replaced that rule: BRA may hold modules, built only from the paper's own package, each labelled.
3. **Evidence labels, not a ban (A3).** Gemini wanted a peer-reviewed-only gate. The author and Astra agree:
   label the evidence level; do not ban preprints.

## Risks Astra named, and how the build answers them
- Too much paperwork: the question stage asks one decision-changing question at a time.
- Hard gates blocking whole datasets: a missing fact blocks only the method that needs it (M1).
- Brittle prose-matching tests: the report gate checks the headline table's structure and controlled values;
  wording above the ceiling is a warning (R11); the evals use an `llm` grader where meaning matters.
- Another registry or scheduler to maintain: none was built. The catalog is generated from the modules.

Sources: Astra's full text and the pre-directive verdict table are in the research workspace,
`_to-file/2026-12-02-astra-bra-review-raw.md` and `_to-file/2026-12-02-bra-expert-upgrade-plan.md`.
