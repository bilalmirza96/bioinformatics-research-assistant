# BRA research-system implementation map

This maps the eight-part roadmap to concrete interfaces and the validation still needed. The implementation
is not a claim that BRA is now an independently validated biologist or unattended bioinformatics service.

| Roadmap | Implementation | Remaining evidence |
|---|---|---|
| Experiment understanding | Persistent context, sourced observations, sample relationships, source drift/conflicts | Accurate metadata extraction and cross-study identity resolution on held-out projects |
| Method selection | Ranked full-skill retrieval, synonyms, optional references, explicit gaps, advisory eligibility and scoped standards | Retrieval recall/precision and scientific suitability across modalities |
| Dependable workflows | Five versioned skill-backed recipes, explicit bindings and dependency order | Published-workflow reproduction, environment locks and assay-specific output checks |
| Bounded automation | Local preview/explicit execution, existing design approval, approved workflow digest, budget, attempts and recorded recovery | Runtime tests, crash supervision, host-level isolation and independent operational review |
| Biological reasoning | Source/claim records, evidence type/context, alternatives, contradictions, overlap review and literature questions | Independent biological judgment and reliable source-grounded interpretation |
| Falsification | Targeted uncertainty-to-check planning with stop conditions and no universal new checklist | Relevant sensitivity/control performance, retained unfavorable results |
| Traceable conclusions | Receipt-to-result-to-claim graph, change-impact traversal, conservative cache signatures and downstream invalidation | Complete declared dependencies, real replay and correct invalidation on realistic projects |
| Reliability and maintenance | Evaluation specifications/summarizer, public challenge inventory, source drift and dated review windows | Independent held-out evaluation, calibrated reliability, maintained coverage and approved update adoption |

## Operating principles

- The agent maintains records; the author does not fill a second set of forms.
- Routine automation stays within the existing approved question, design and operating budget.
- Requirements from published methods, workflow-specific necessities, recommendations and BRA preferences
  remain distinct. Unknown evidence stays unknown. Do not call local thresholds universal field standards.
- Use the minimum adequate published workflow. Add checks only for uncertainty that could change a decision.
- No code/schema score automatically establishes biological truth, independent replication or trust in a host.
- Optional source updates are proposed and archived; ongoing research environments are not silently upgraded.

## No-compute boundary for this implementation

Only source files, tests, fixtures/specifications and documentation are edited and statically reviewed.
No new tests, analysis scripts, benchmarks, package installations, environment probes, data hashes or
background schedules are executed. Run-authorizing flags are implemented for later use, not invoked.
Earlier 0.5.0 software checks do not validate these additional changes.
