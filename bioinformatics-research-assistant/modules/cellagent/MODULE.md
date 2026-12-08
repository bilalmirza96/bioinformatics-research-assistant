# CellAgent

BRA module (own; code from not yet recorded)

Stage: S15 Autonomous AI Agents & Reproducible Workflow Orchestration. Ecosystem: Python. Evidence level: unverified.

## What it answers

LLM multi-agent framework (planner, executor, evaluator) for scRNA-seq and spatial analysis from a
natural-language request. Stub: no official code was found, so BRA does not suggest or run it.

CellAgent: planner, executor and evaluator roles driven by a language model, with a toolkit the paper calls
sc-Omni.

Question types: any (supporting step).

## Input contract

- An .h5ad dataset and a request in plain words (per the paper).

## Output contract

- An executed pipeline and self-evaluated outputs (per the paper).

## When not to use

- No official code repository or licence was found; only a web platform is published, and no patient-level data
  may be uploaded to it.
- Requires deterministic tool-contract & anti-pattern guardrails (like this registry) to prevent silent
  statistical errors.

## BRA rules for AI agents (these win)

- Assistant only. BRA may use this agent to draft code, plans or hypotheses. Nothing it returns is a result.
- Every output passes BRA's own gates before it is used or reported: intake, question, design (the author
  approves), script lint (`bra_gate.py lint`), the contrast check and the report gate. Code the agent wrote is
  read and rerun by BRA; numbers are never copied from the agent's log or notebook.
- No patient-level data may leave the machine. Use a model that runs on this machine, or give the agent public
  or fully de-identified data only. Cloud model keys mean the data context is sent off the machine.
- The agent is never the source of a method choice: methods come from the BRA catalog and the design stage.

## Author decisions (these win)

- Author rule 2026-12-02 (build brief): BRA may use an AI agent only as an assistant; every output passes BRA's
  own gates (intake, question, design, lint, contrast, report) before it is used or reported.
- Author rule 2026-12-02 (build brief): no patient-level data may leave the machine. Use a local model endpoint,
  or public or fully de-identified data only.

## Evidence

Not yet verified (`evidence_level` is `unverified`). Leads opened on 2026-12-02: the bioRxiv preprint
doi:10.1101/2024.05.13.593861 (Crossref type posted-content, no PubMed record) and the ICLR 2026 proceedings
page (peer-reviewed conference paper, no DOI). `tools/verify_evidence.py` was not run because the module is a
stub.

## How to run

Stub. BRA does not suggest or run this module. Reason: no official code repository or licence could be found on
2026-12-02 (the ICLR page and the arXiv record link no code; only a web platform, http://cell.agent4science.cn/,
is published, and no patient-level data may be uploaded to it). To finish: record `code_source` (official
repository) and its licence in `module.json`, add `example.py` from the official README, then run
`tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded as verified. Lead: Xiao Y, et al. CellAgent: LLM-Driven Multi-Agent Framework for Natural
Language-Based Single-Cell Analysis. ICLR 2026 (no DOI); bioRxiv 2024, doi:10.1101/2024.05.13.593861.
