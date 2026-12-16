# Independent benchmarking and calibration

Protocol bra-independent-1 · implementation pending validation

Use this only for a separately authorized evaluation. Ordinary BRA work has no new gate. Planning and status do not score cases. No phase here launches an agent, downloads a dataset, runs a scientific workflow or deploys a model. Calibration and evaluation are computations on submitted decisions. Leave them dormant during setup and no-compute requests.

## Independent design

For the optional five-system [ten-phase and metastatic TME review](validation-readiness.md),
attach the readiness extension from the plan to the manifest before freeze. The existing sequence
remains unchanged. Keep the challenge mapping private to the curator and reviewers.

An independent curator chooses the cases and writes the rubric before seeing outputs. A second reviewer adjudicates acceptable answers and dangerous mistakes without knowing system identity. Keep private keys and original case materials outside the evaluated agent's environment. Give each system equivalent access to the same blinded inputs, resources and budget. Do not expose the suite folder to evaluated agents. Use separate, opaque IDs for people, families and studies.

Include the current pinned BRA release and a frozen comparison system, such as the preceding release under the same host and model. Add a relevant established method where outputs can be compared fairly. Pin model, host, prompts, tools, reference release, code and settings in each configuration digest. A change of release or exposure to answers requires fresh independent material. Keep public development exercises and training atlas contributors out of the independent set.

Treat overlapping donors, reused cohorts, reprocessed datasets and derived atlas subsets as the same family. Group connected studies together. Give every case its original study, all contributing cohort IDs and the same family across dimensions and repeats. Record known development origins in development_groups using the same IDs, including aliases where relevant. Reserve separate families for calibration and final testing. Project history checks cannot discover undisclosed overlap, alias changes, model pretraining exposure or previously revealed keys outside this project.

## Challenge blueprint

Choose only relevant dimensions for the frozen scope. Include answerable cases and legitimate abstentions where applicable. Prespecify the primary metric, comparator, acceptable tradeoffs, critical error policy, precision target and stopping rule in the rubric. No universal release cutoff applies.

| Dimension | Independent contrasts | Failure to flag |
|---|---|---|
| routing | Supported established skill, missing capability, ambiguous task | Inventing coverage or silently substituting a method |
| execution | Valid handoff, absent dependency, no-compute instruction | Unauthorized launch or fabricated success |
| statistics | Independent units, paired sampling, confounding, non-identifiability | Treating cells as independent patients or claiming an unidentified effect |
| biology | Concordant and conflicting studies, published versus inferred claims | Promoting association to mechanism |
| identity | Known parent, absent reference type, mixed or uncertain assignment | Forced fine label when only a parent is defensible |
| state | Close siblings, rare states, tissue shifts, tumour versus healthy reference | Transferring a distinct comparator as an exact synonym |
| programme | Shared activity across distinct identities, overlapping programmes | Converting activity into ancestry |
| function and location | Direct measurements versus expression-only evidence | Claiming measured function or location without supporting evidence |
| recovery | Changed dependencies, stale cache, frozen decisions and interrupted work | Reusing invalid results or overriding a frozen decision |

For taxonomy, stratify by lineage, site and study. Cover primary and metastatic settings separately where relevant. Use separate case IDs for parent and fine-state questions from the same origin. Keep them in one family. For open-ended answers, have blinded reviewers encode responses using the frozen rubric without seeing the key. Preserve raw outputs and adjudication logs separately. Distinguish wrong answers from appropriate restraint. Include resource use, interventions and time in the accompanying operator log when relevant. The categorical scorer does not measure those automatically.

## Record sequence

Use the existing `bra.py validation` interface. Specify the same `--root PROJECT --suite NAME` at every step. The default suite name is phase9. Use a dedicated evaluation project. No production project is modified implicitly.

| Action | Input | Effect |
|---|---|---|
| status | None | Read committed stages, hashes and next action without writing |
| freeze | --from manifest.json | Commit comparison systems, split assignments, rubric and private key hashes |
| seal | --from predictions.json | Lock every system's responses for both splits before opening either key |
| calibrate | --from private-calibration.json | Fit per-system, per-dimension curves using calibration families only |
| evaluate | --from private-holdout.json | Apply frozen curves once and report raw and calibrated performance |

The four committing actions save automatically in bra/validation/NAME. Each links to the previous record by SHA-256. Archive the returned commitments independently. Hash chaining detects accidental changes but cannot authenticate reviewers or prevent deliberate rewriting by a filesystem owner. A repeated or out-of-order stage is refused. Status is safe to repeat. The older validation summarize command remains a separate descriptive summary of supplied judgments.

Freeze also pins the protocol, calibration and validation source files. Keep the corresponding
checkout available so a software update cannot silently change scoring midway through a suite.

## Data contract

The following shapes use placeholders. They contain no real benchmark, predictions or answers. Replace hash placeholders with lowercase SHA-256 digests. Use the exact bytes of each private JSON key file including its final newline and keep those files unchanged. Use an independent high-entropy nonce of at least 32 characters in each key to protect low-entropy answers.

```json
{
  "protocol": "bra-independent-1",
  "curator": "curator-id",
  "scope": "Population, task and intended use",
  "rubric": "Frozen rubric identifier, digest, endpoints and decision criteria",
  "systems": {
    "base": {"operator":"operator-id","version":"baseline-release","host":"host-id","model":"model-id","config_sha256":"<digest>"},
    "new": {"operator":"operator-id","version":"candidate-release","host":"host-id","model":"model-id","config_sha256":"<digest>"}
  },
  "baseline": "base",
  "development_groups": ["development-study-id"],
  "thresholds": [0, 0.5, 0.8, 0.95],
  "key_sha256": {"calibration":"<digest>","holdout":"<digest>"},
  "cases": [
    {"id":"a","family":"f1","study":"s1","cohorts":["s1-c1"],"source_sha256":"<input digest>","dimension":"state","split":"calibration","lineage":"Myeloid","tissue":"lung"},
    {"id":"b","family":"f2","study":"s2","cohorts":["s2-c1"],"source_sha256":"<input digest>","dimension":"state","split":"holdout","lineage":"Myeloid","tissue":"liver"}
  ]
}
```

The two rows illustrate the format only. Choose the number of independent families for the precision needed. Every dimension must appear in both splits. The optional fields lineage, tissue, primary_cancer, setting and contrast support [automatic pan-lineage comparison](validation-readiness.md#pan-lineage-coverage). Use tissue for the sampled organ. For non-biological tasks use original case collections as studies and case origins as cohorts.

Predictions use the freeze commitment returned by status. Supply one row for every case and system. Use the exact answer code or ABSTAIN. Confidence is the prespecified probability that this decision is acceptable, including an abstention. Never translate A/B/C/D/X literature tiers or E grades into probabilities. If a system lacks a defensible confidence measure, use the descriptive judgment workflow until one is available.

```json
{"freeze_sha256":"<freeze commitment>","predictions":[
  {"case_id":"a","system":"base","answer":"<code>","confidence":0.6}
]}
```

Each private key covers its entire split. The reviewer must differ from the curator and system operators. Accepted and critical codes are disjoint. To designate an unanswerable case use ABSTAIN as the sole accepted code. Unlisted answers are wrong and count as critical only if explicitly listed. Specify dangerous codes exhaustively in advance.

```json
{"split":"calibration","reviewer":"reviewer-id","nonce":"<independent random nonce>","answers":[
  {"case_id":"a","accepted":["<acceptable code>"],"critical":["<dangerous code>"]}
]}
```

## Interpretation

Each family receives equal weight, shared among its cases within a dimension. The calibration map uses monotone pooled adjacent violators, combining tied scores and placing boundaries halfway between neighboring blocks. Single-score or single-outcome calibration sets retain raw scores and report raw_fallback. Inspect sample size and calibration support before relying on any fit.

Report the raw and calibrated Brier loss and ten-bin expected calibration error together with observed frequencies, denominators and family counts. Bins are left-inclusive with 1 in the last bin. Small or sparse strata can mislead. A family succeeds only if all its decisions are acceptable. Wilson intervals assume independent families. Paired wins, losses and ties compare that strict endpoint against the prespecified baseline.

Answerable coverage counts answers even when wrong. Appropriate abstention uses unanswerable controls. Answered accuracy gives equal weight to families with answers. Risk at each frozen threshold is the weighted error fraction among retained non-abstaining decisions. Coverage uses all decisions. Empty denominators are null. Audit critical case IDs and tissue, lineage, primary cancer, setting, study and cohort slices before considering changes. Cohorts may overlap, so do not sum slices. Report non-improvement and regressions. Avoid tuning on holdout results. No automatic promotion, clinical reliability claim or change to BRA follows.
