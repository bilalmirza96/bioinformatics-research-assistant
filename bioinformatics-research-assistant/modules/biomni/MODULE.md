# Biomni

BRA module (own; code from https://github.com/snap-stanford/Biomni)

Stage: S15 Autonomous AI Agents & Reproducible Workflow Orchestration. Ecosystem: Python. Evidence level: preprint.

## What it answers

General biomedical AI agent that plans a task, retrieves tools and runs code. In BRA it is an assistant only: it
may draft code or ideas, and nothing it returns is used until it passes BRA's gates.

Biomni: a general biomedical agent (class `A1`) that plans with a language model, retrieves tools and databases,
and executes code.

Question types: any (supporting step).

## Input contract

- A task in plain words.
- A language model: local OpenAI-compatible endpoint in BRA's example, or a cloud key for public data only.
- Optional data lake (about 11 GB, off in the example).

## Output contract

- Draft code, a plan and a conversation log (PDF). These are drafts, not results.

## When not to use

- Never give it patient-level data unless the language model runs on this machine (README: source="Custom" with
  a local base_url); a cloud model receives what the agent reads.
- Its outputs are drafts: no result enters a registry or report before BRA's gates (design, lint, contrast,
  report) pass on the code it wrote.
- The agent executes generated code with full system privileges; run it in an isolated environment.
- The default data lake download is about 11 GB and parts of it are licensed for non-commercial use only
  (license_info.md).
- The method paper is a preprint; agent answers are not reproducible run to run.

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

- Method paper: Huang K, et al. Biomni: A General-Purpose Biomedical AI Agent. bioRxiv 2025 (preprint; Crossref
  shows no journal version on 2026-12-02). doi:10.1101/2025.05.30.656746 (PMID 40501924). Crossref type
  posted-content, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/biomni/ (HTTP 200 on 2026-12-02). Install: `pip install biomni --upgrade  #
  inside the biomni_e1 conda environment (biomni_env/README.md)`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's own citation, kept as a lead
  only: Huang et al. Stanford bioRxiv 2025.
- Notes: Crossref shows no journal version of the preprint (relation field empty, 2026-12-02). Example follows
  the README 'Basic Usage', 'Controlling Datalake Loading' and 'Biomni-R0' (local endpoint) sections; parsed
  with Python but not run. The README carries a security warning: Biomni executes LLM-generated code with full
  system privileges and should run in an isolated or sandboxed environment.

## How to run

`example.py` in this folder follows the README (Basic Usage, Controlling Datalake Loading, Biomni-R0 local
endpoint) and `docs/configuration.md`. It points both agent reasoning and database queries at a local endpoint
and refuses a remote endpoint unless the data are declared public. GPU and model download: a locally served
model needs GPUs (the README serves Biomni-R0-32B with SGLang); the software environment is large
(`biomni_env/README.md`). README security warning: the agent executes generated code with full system
privileges, so run it in an isolated environment. The example was parsed with Python and passes `bra_gate.py
lint`; it was not run. Code source: https://github.com/snap-stanford/Biomni, retrieved 2026-12-02. Upstream
licence: Apache-2.0 (LICENSE file; GitHub licence field). Bundled data sources carry their own licences
(license_info.md).

## How to cite

Huang K, et al. Biomni: A General-Purpose Biomedical AI Agent. bioRxiv 2025. doi:10.1101/2025.05.30.656746
(preprint)
