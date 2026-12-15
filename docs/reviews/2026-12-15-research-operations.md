# Research operations implementation review

Scope: complete the remaining eight-part research-assistant architecture after the 0.5.0 context,
retrieval and eligibility changes. See `docs/plans/2026-12-15-complete-architecture.md` for the mapping.

## Delivered source

- Five versioned, skill-backed workflow planning recipes and explicit project bindings.
- Preview-first local execution controller using existing question/design approvals and registry runner,
  cumulative wall-time budget, bounded declared transient retries, checkpoints and dependency signatures.
- Source/claim evidence records with biological context, contradictions, cohort overlap and result links.
- Decision-specific optional robustness plans with stopping conditions.
- Recorded provenance graph and downstream impact reporting without implicit data reads or reruns.
- Independent-evaluation specifications, supplied-judgment summaries and public development cases.
- Dated source-maintenance plans and archived proposals without automatic installation or adoption.
- Portable CLI integration, stage guidance and a project brief; the assistant maintains the records.

## Verification boundary

Source reviewed manually and patch whitespace checked with `git diff --check`. Eleven software test cases
were authored using text fixtures/mocks, including preview-only behavior, approval refusal, unknown running
attempt recovery, dependency changes, evidence gaps, targeted checks and repeat-aware evaluation summaries.
These tests were NOT run. No analysis, benchmark, package installation, environment probe, scientific data
hashing, evaluation scoring or scheduled job was performed. Prior 0.5.0 checks do not validate this release.

## Remaining limitations

This is implementation pending validation, not established unattended reliability. The recipes require
real published-skill bindings and reproduction. The local POSIX executor is not a sandbox or a crash-proof
supervisor and cannot enforce network, RAM, GPU or spending limits. Environment immutability and complete
input dependencies remain declarations that need verification on an authorized host. Recorded evidence
structure cannot certify biological truth, independence or causality. Source maintenance has no armed
scheduler. The public development cases are not independent held-out evidence.

Published requirements, recommendations and BRA policies remain distinct. No additional general scientific
gate or author form is introduced. Optional checks require a concrete decision-changing uncertainty.
