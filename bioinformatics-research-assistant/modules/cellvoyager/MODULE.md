# CellVoyager

BRA module (own; code from https://github.com/zou-group/CellVoyager)

Stage: S15 Autonomous AI Agents & Reproducible Workflow Orchestration. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

AI agent that reads an .h5ad dataset and a paper summary, proposes new hypotheses and tests them in a Jupyter
notebook. In BRA it is an assistant for exploratory ideas only; its notebooks pass BRA's gates before any result
is used.

CellVoyager: an agent that reads an .h5ad dataset and a summary of the paper, proposes hypotheses that go beyond
the paper, and tests them step by step in a Jupyter notebook.

Question types: any (supporting step).

## Input contract

- A public or fully de-identified .h5ad dataset.
- A text summary of the paper or biological context.
- API keys for the language models (cloud).

## Output contract

- A Jupyter notebook of exploratory analyses in the `outputs/` folder. These are ideas, not results.

## When not to use

- It sends dataset context to cloud models (OpenAI, Anthropic keys in .env): never give it patient-level data;
  public or fully de-identified data only.
- Never trust autonomous agent outputs without human/statistical gate verification (pseudobulk, FDR, negative
  controls).
- Every hypothesis it generates is exploratory; confirmatory claims need a pre-specified design and an
  independent cohort.
- Not a pip package: it runs from a clone of the repository in its own conda environment.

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
- Author decision (L029; BRA lint S9): between-condition differential expression uses pseudobulk or donor-level
  mixed models, never cells as replicates.

## Evidence

- Method paper: Alber S, et al. CellVoyager: AI CompBio agent generates new insights by autonomously analyzing
  biological data. Nature Methods 2026. doi:10.1038/s41592-026-03029-6 (PMID 41845065). Crossref type
  journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://github.com/zou-group/CellVoyager (HTTP 200 on 2026-12-02). Install: `git clone
  https://github.com/zou-group/CellVoyager.git && cd CellVoyager && conda env create -f environment.yml && conda
  activate CellVoyager`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's own citation, kept as a lead
  only: Alber, Chen, Sun, Isakova, Wilk & Zou, Nat Methods 2026 Apr;23(4):749-759 (PMID:41845065,
  doi:10.1038/s41592-026-03029-6).
- Notes: Example follows the README 'Terminal' and 'Example' sections; the README gives a shell command, which
  example.py passes unchanged to subprocess. Parsed with Python but not run. The registry's benchmark citation
  is the method paper itself, not an independent benchmark.

## How to run

`example.py` in this folder runs the README's terminal command (`python run_cellvoyager.py --h5ad-path ...
--paper-path ... --analysis-name ...`) on the README's public COVID-19 example, with `--interactive` on, and
refuses to start unless the data are declared public. GPU: not needed locally. Model download: none; it calls
cloud models, which is why patient-level data are barred. The example was parsed with Python and passes
`bra_gate.py lint`; it was not run. Code source: https://github.com/zou-group/CellVoyager, retrieved 2026-12-02.
Upstream licence: MIT (LICENSE file; GitHub licence field).

## How to cite

Alber S, et al. Nat Methods 2026. doi:10.1038/s41592-026-03029-6
