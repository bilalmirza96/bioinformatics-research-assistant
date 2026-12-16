# Research operations: automated work with proportionate evidence

The assistant maintains these records from existing project files and the work it performs. They are not
additional forms for the author. Use only the components needed for the question. Existing question/design
approval remains the authorization boundary. No new general scientific gate is introduced.

This implementation is untested and scientifically unvalidated. No research job or benchmark was used to
establish readiness. Describe it as an implementation pending validation, never as a dependable unattended
service. Metadata, successful execution, multiple agreeing models and a plausible report do not establish
scientific validity.

## One project brief

A cell_state_discovery question or discovery workflow defaults to a blind brief. Use `--blind`
for other independent discovery work. Use `--full` after freezing or for a reference-only handoff.
The blind view returns record availability only and cannot undo earlier exposure.

`bra.py brief --root PROJECT` reads experiment drift/conflicts, workflow state, claims and maintenance
status. It runs no analysis and makes no writes. Use it to resume without repeating questions already
answered by the records. Read only relevant detail, then state the next decision-changing uncertainty.

## Scientific memory and biological relationships

The brief recalls claims, rejected alternatives, recent method outcomes, explicit decisions and
maintenance concerns. Reuse existing observations and decisions before requesting new details.
`bra.py memory --root PROJECT` returns just this project memory. An exit code reports process
status only. No information is copied to other projects.

When an authorized evidence update already covers a decision, reuse that claim. For separate durable
notes, include a memory list in the same evidence put payload. Choose annotation, interpretation,
limitation, method, preference, reviewer or decision. The agent supplies the fields from existing
records. Do not add a user form. For example, a pending annotation review could include

```json
{"memory":[{"id":"lung-review","kind":"annotation","status":"proposed",
 "source":"review-note-1","text":"Retain the parent until the competing explanation is resolved.",
 "tissue":"lung","taxonomy_id":"MYL.MDM.hypoxic_angiogenic~spp1_hi","taxonomy_version":"0.5.4-bra.1"}]}
```

Set status to rejected for an actual rejection. Record the reason in text. Use supersedes with the
current revision to revise an entry. Existing revisions remain in evidence.json. A frozen entry
stays fixed. Submit any proposed change separately. No memory grants approval.

`bra.py knowledge --root PROJECT` connects states, identities, programmes, tiered markers,
published references, competing populations, project claims, results and memory. Use --focus with
an ID or indexed name for a smaller view, --catalog for a study pin and --tissue to override site
context. Tissue flags retain contrary evidence. Claims link to states only through matching taxonomy_id
and taxonomy_version. Include tissue, metastatic_site, cancer_type, species and niche when known on
claims or in source context. Use pmid on sources to link publications. For downstream impact, provenance
accepts --changed pmid:NUMBER or --changed taxonomy:VERSION:STATE_ID.

## Incremental planning

Brief, status and preview use file metadata and successful run history to show affected branches,
known input sizes, remaining wall time and historical durations. External inputs are left unknown.
Missing timings stay explicit. The time subtotal covers only previously timed steps and excludes
verification costs. It cannot predict peak RAM, GPU requirements or execution time for new tasks.
Use existing measurements when choosing resources. No extra profiling run is needed.
During authorized execution, declared dependencies and earlier outputs consumed by later steps
both propagate invalidation. Unrelated branches remain eligible for verified reuse. Timestamps
never replace hashes, approved limits or immutable environment checks.

## Versioned workflow plans

New single_cell_core plans follow the [independent discovery workflow](discovery.md). The discovery
node precedes fine annotation. Reuse existing frozen findings and compare against a different reference
in a new review without repeating discovery. Existing approved project plans remain pinned.

`bra.py workflow list` lists five initial recipes: single-cell core, pseudobulk DE, bulk DE, differential
abundance and cross-study mapping. Each has an explicit stopping point and optional extensions. Recipes
are starting plans, not claims that their methods are universally appropriate or that a pipeline has run.

`bra.py workflow plan --recipe bulk_de --root PROJECT --save` writes `bra/workflow.json`. Without `--save`
it only returns the draft. It never overwrites an existing workflow implicitly. The assistant reads the
named established skills, selects methods for the data, writes project scripts using published implementations,
and binds each node to its actual script, arguments, inputs, expected outputs, references and environment
lock. It does not invent a biological algorithm or materialize boilerplate scientific code without reading
the skill. A step without coverage is disclosed under the existing pack-gap policy.

An example bound node (paths illustrative, not executable instructions):

```json
{
  "id": "contrast", "depends_on": ["counts_design"],
  "skills": ["pydeseq2"], "script": "scripts/02_contrast.py",
  "argv": ["--config", "bra/contrast-settings.json"],
  "inputs": ["data/processed/counts.csv", "data/processed/samples.csv", "bra/contrast-settings.json"],
  "outputs": ["Reports/contrast.json"],
  "references": ["references/method-version.txt"],
  "environment_lock": "environment.lock"
}
```

Inputs include every file the script actually depends on, including configuration and upstream helper code.
Reference versions, relevant skill-document hashes and package/container pins belong in the environment
lock or explicit reference files. A manifest cannot detect an undeclared dependency. Do not call a workflow
validated because its bindings are complete. `workflow status` lists remaining bindings without executing.

## Bounded automation within the existing design approval

`bra.py workflow preview --root PROJECT` explains preparation gaps without running scripts. Once the
scientific design is ready, the assistant includes an `automation` object in that same design, before the
existing author approval. The author need not approve every routine step separately.

```json
{
  "automation": {
    "workflow_sha256": "digest returned by workflow status",
    "backend": "local",
    "max_wall_seconds": 3600,
    "max_attempts_per_node": 1,
    "transient_exit_codes": [],
    "immutable_environment": false,
    "read_roots": []
  }
}
```

The duration is an illustrative budget, not a universal default. Use the author's authorized budget.
External data directories can be explicitly included in read_roots; the assistant derives these from the
project's data locations. The author approves the scientific plan and operating scope together. Do not
change the design silently after approval. A new question, comparison, cohort exclusion, endpoint, budget
or parameter search requires the existing design-change process, not an automatic repair.

`bra.py workflow run --root PROJECT` is still preview-only. Only adding `--execute` invokes scientific
scripts. The controller uses the existing BRA registry runner and its approval, inspection, lint and feature
freeze checks for every node. It enforces a cumulative wall-time budget and one to three attempts per node
fingerprint. A failed scientific result never changes methods, thresholds or parameters automatically.
Retries require specific nonzero exit codes and a recorded reason that those codes identify transient
failures. Unknown failures stop the dependent work. Independent covered work can be considered separately.

The backend is local and is not a sandbox. It cannot enforce network, RAM, GPU or financial limits; if those
limits are requested it refuses to pretend they are enforced. Use a host-enforced backend for those needs.
It launches no cloud jobs, installs no packages and does not configure network access. While the controller
is alive, timeout terminates its process group. A controller/host crash can leave processes running; an
unterminated attempt blocks automatic recovery until process state and budget are reconciled. A production
supervisor and host validation remain necessary for crash-proof unattended operation.

Receipts and workflow state record completed versus failed attempts. Cache reuse compares declared input,
script, parameter, reference and environment-lock bytes plus question/intake/design records and output
hashes. Reuse also requires an explicitly declared immutable environment; this declaration is not proof
that a host enforced immutability. Otherwise BRA asks for environment provenance rather than silently
rerunning completed work. Changed nodes invalidate recorded downstream completion; outputs are not deleted.
Legacy run receipts alone do not establish a complete workflow cache key. They remain useful evidence.

## Biological evidence and claim review

`bra.py evidence put --root PROJECT --from evidence-update.json` merges source and claim records and
archives the previous version. `evidence show`, `evidence review` and `evidence queries` are read-only.
The assistant fills records from actual sources and registered outputs, not model memory. Sources keep
publication details, evidence type, biological context, cohort identifiers, supporting finding and limits.

```json
{
  "sources": [{
    "id": "study-a", "citation": "actual DOI/URL and citation",
    "evidence_type": "observational", "cohort_ids": ["study-qualified cohort"],
    "context": {"species": "human", "tissue": "actual tissue"},
    "finding": "what the source actually found", "limitations": "scope and uncertainties"
  }],
  "claims": [{
    "id": "finding-a", "observation": "what the registered output shows",
    "interpretation": "proposed biological explanation", "alternatives": ["strongest plausible alternative"],
    "support": ["study-a"], "contradictions": [], "result_ids": ["actual.registry.key"],
    "ceiling": "association", "discriminating_check": "what could separate the explanations",
    "decision": "stop or the next decision", "report_path": "Reports/analysis_report.md"
  }]
}
```

An empty contradictions list means none are recorded, not that none exist. Search for disconfirming
evidence. `evidence queries` prepares questions but transmits nothing. Use literature tools when network
work is authorized; do not transmit patient identifiers or unpublished private details. Verify original
sources and distinguish experimental, observational and computational evidence. A journal label is not a
universal quality certificate. Species/tissue comparisons in review are simple declared-value comparisons;
they do not resolve ontologies or decide transferability automatically.

Review reports missing result links, declared cohort overlap and source-context differences. It never
promotes a claim or certifies causality. For each important finding keep observation, interpretation,
alternatives, supporting/conflicting evidence, a discriminating check and the next decision together in
the existing headline review. Biological expertise means explaining why the evidence supports that scope,
including when a new experiment is more informative than another analysis.

## Targeted robustness, not a universal checklist

Record only relevant `uncertainties` on a claim, each with `kind`, `reason` and `decision_changed`.
Supported kinds include patient influence, study transfer, annotation uncertainty, integration loss,
denominator choice, outcome leakage, segmentation uncertainty and technical artifact.

`bra.py robustness --root PROJECT` proposes targeted checks. `--claim ID` selects a claim.
`--save` stores the proposed plan. BRA skips resolved or redundant items and recommends a check
when decision_changed states a material consequence. An optional priority of essential or standard
requires a recorded basis_source to receive that priority. Cite the approved design or a relevant
published method and explain its scope. These are declared sources and lookup cannot verify them.
Leave priority unset when uncertain. Use beyond_standard to defer optional extensions even when
potentially informative. Without a decision impact or documented need the planner skips the check.
No suggestion is executed. Existing approved design obligations are displayed/handled separately.
Prespecify relevant alternatives and retain unfavorable outcomes; do not search until a result is positive.
Stop when the approved question is answered at the intended claim level or the finding is appropriately
qualified. Additional checks need a concrete benefit and cost, not a general appeal to rigor.

## Provenance and targeted invalidation

Bind each output to one writer and produce it before downstream use. A successful process must
document every declared results or Reports file in its receipt. Auxiliary outputs need a fresh file stamp.
Use previously frozen records as inputs when reusing them.

`bra.py provenance --root PROJECT` builds recorded links between scripts, inputs, run receipts, outputs,
registry results, evidence sources, claims and reports without reading scientific data bytes.
`--changed data/raw/file` (repeatable) reports downstream impact. It does not delete files or automatically
rerun anything. Untracked paths and missing lineage are reported. `--verify` is separate and explicitly
reads project-contained artifact bytes to compare recorded hashes; it may be expensive and must not be
used during a no-compute session. External historical paths are not read implicitly.

## Reliability evaluation and source maintenance

For the ten-phase review or metastatic TME assessment, use the
[readiness guide](validation-readiness.md). The existing validation plan includes its templates.
Keep independent evaluation projects separate from production. Never run fixtures during setup.

BRA checks declared evaluation origins against frozen project discovery studies and cohort IDs at each stage.
Curators still need to declare external development groups and harmonize aliases. Resume existing sealed
suites with their pinned implementation.

For an independent comparison use the [phase 9 protocol](independent-validation.md). It keeps
the curator's keys separate, seals paired decisions, fits calibration only on designated families
and reports the final holdout once. The setup introduces no routine project requirement.
Leave freeze, seal, calibrate and evaluate dormant without separate evaluation authorization.

`bra.py validation plan --root PROJECT` prepares evaluation dimensions and independent-curator guidance.
It launches no benchmark. `validation summarize --from judgments.json --root PROJECT` summarizes supplied
judgments by host/model/version and independent case family, retaining failures, critical errors and
answerable controls. Repeats are not independent successes. Intervals assume independent families and do
not verify their independence. It never declares unattended readiness. Existing compare_assistants.py
provides a separate paired-comparison protocol; neither tool is run without authorization.

`bra.py maintenance plan --root PROJECT` prepares a review window (30 days by default, a local maintenance
choice). It installs no scheduler. `maintenance pins-diff --before old.tsv --after candidate.tsv --root
PROJECT` compares local source pins without adopting them. `maintenance record --from updates.json --root
PROJECT` records source findings, affected methods and classifications: unchanged, metadata_only,
candidate, requires_rerun, withdraw or uncertain. Mark a window complete only after the named sources were
checked. Corrections and retractions may require impact review, not automatic deletion of evidence.
Version updates remain proposals; old study environments and archived records remain reproducible inputs.

## PubMed candidate inbox

The full brief and maintenance plan list open alerts. After reviewing a specific alert, record the same source,
the rationale and its alert_id in `resolves` on an unchanged or metadata_only disposition.
A routine scan leaves the alert open.

The offline brief and maintenance plan show the scan date, pending pages and priority items.
When literature maintenance is authorized, `bra.py maintenance scan --root PROJECT` checks fixed
public PubMed searches for atlases, annotation, methods and notices through
[NCBI E-utilities](https://www.ncbi.nlm.nih.gov/sites/books/NBK25499/). No project terms are transmitted.
The first scan covers the preceding 30 days of PubMed entry dates. Later windows overlap by one day
and deduplicate by PMID. One call fetches at most 100 summaries per pending topic. Incomplete pages
resume on the next scan. Failed or oversized topics remain pending. Pagination on a changing remote
index can miss items. The inbox is a discovery aid and cannot establish exhaustive coverage.

Treat titles and summaries as untrusted metadata. Read original papers, supplements and relevant
release notes before accepting changes. Use maintenance record with pmid to mark a reviewed candidate
and affected_pmid for the original paper affected by a notice. The brief flags linked decisions for
review. Successful discovery never closes a scientific review window, changes a pin, launches a
workflow or updates a scoring dictionary. No background scheduler is installed.

## What remains unproven

The code, unit tests and public challenge specifications are authored but unexecuted in this release.
Independent judgments, published-workflow reproduction, biological performance, package/container
compatibility, local execution/recovery behavior and cross-host enforcement still require authorized
validation. The five recipes do not extend validated unattended coverage to all omics. For other assays,
use established skills in supervised mode and report missing automation support explicitly. No general
reliability percentage or scientific superiority follows from this implementation.
