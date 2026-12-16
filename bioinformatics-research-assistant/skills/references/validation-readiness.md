# Ten-phase validation and metastatic TME readiness

Independent validation is pending. This is an optional evaluation project. Never use the production
project as the evaluation root. During setup or a no-compute request leave runners, scoring,
literature scans and scientific workflows dormant. No new approvals apply to ordinary BRA work.

## Local release checks

From the plugin directory, preview with `python3 tools/release_check.py`. For an authorized local
run, use `python3 tools/release_check.py --execute --report /path/to/new-report.json`.
Choose a new output file. The runner checks the portable skill index, module catalog, Python suite, external skill pins,
ten top-five retrieval probes, two gap probes, synthetic clustering and programme weights, and
the R trajectory adapters. It returns a nonzero exit for skipped tests, unavailable tools, failed
checks or changed sources. It never starts a paid agent run or changes the research project.

Use a clean checkout and isolated environment. The tested setup uses Python 3.12 with pytest,
Scanpy, igraph, statsmodels, scikit-learn, Zarr and CellHint 1.0.0, and R 4.6 with slingshot and tradeSeq.
Configure BRA_BIOSKILLS_ROOT and BRA_KDENSE_ROOT to the respective repository roots.
Set BRA_TEST_KDENSE_CHECKOUT only to a reviewed K-Dense checkout. The test verifies two
script digests before importing their code. Review third-party dependencies separately.

The report fingerprints local tools, modules, instructions, hooks and plugin manifests.
External skill document pins are reported separately. The deliberately separated synthetic
populations are a positive control. Their adjusted Rand score cannot predict performance on real
tumours. Routing probes are public development examples. Review skipped coverage and failures
before considering a release. The independent protocol below remains separate.

## One specification

After authorization, use `bra.py validation plan --root EVALUATION` to obtain the specification,
proposed thresholds, public scenario library and manifest extension. Saving is optional. BRA
generates these from tools/bra_readiness.py. Reuse the plan rather than transcribing the rules.
Keep the exact checkout for any frozen suite.

| Level | Evidence to collect | Decision |
|---|---|---|
| Software | Existing pytest tests, regression failures and skipped cases | Resolve defects in the affected code |
| Integration | Synthetic project from blind resume to an unresolved claim, source alert and sealed evaluation | Verify handoffs and provenance |
| Judgment | Independent case decisions with acceptable alternatives and abstention controls | Identify failure modes by task |
| Expert comparison | Blinded review across five systems, with discordance retained | Assess errors, calibration and human effort |
| Pilot | Separately authorized end-to-end pilot on independent material | Review suitability for a specific intended use |

The first two levels use public development material. They provide no independent biological evidence.
The last three require independent curation and separate authorization. A passing test suite never
authorizes a pilot or deployment.

## Software fixtures

`python3 tools/bra_readiness.py` prints a preview. Add `--phase 7` to restrict the selection.
Only after explicit test authorization, add `--execute` to run the selected pytest cases.
Run from the plugin directory with pytest available. The suite uses synthetic local records and
bundled references. Inspect failures, skips and missing dependencies. Keep the runner output with
the checkout ID. Repeat relevant regressions after fixes. Keep spent holdouts out of development.

## Preparing a blinded comparison

Use the [independent protocol](independent-validation.md) in an isolated evaluation project.
The independent curator adds the generated manifest_extension as the top-level `readiness`
field in the freeze manifest. The anonymous systems use the plan's five stable keys.
The general assistant is the baseline. Use identical models, prompts, access and budgets except
for the capability being compared. Record all differences in each pinned configuration.
Run systems separately without sharing histories or allowing access to reviewer records.

1. Preserve spec_sha256. Prespecify max_interval_width on a 0–1 scale from the precision needed
   for the intended use. No sample size or interval width is a universal field standard.
2. Fill excluded.development, excluded.atlases and excluded.production with opaque origin IDs.
   Include original cohorts, aliases, connected studies, derivatives and development fixtures.
   List prior disclosures in excluded.exposed or use an empty list if none are known.
   Retain the usual development_groups. BRA compares declared identifiers without accessing the
   production project. The curator must reconcile overlaps and unknown provenance independently.
3. Map every opaque case ID to one challenge in case_tasks. Use the matching axis as dimension.
   Provide separate cases for separate decisions. Keep related cases in one family and split.
   Include all challenges on holdout and both splits for every dimension. Missing challenges
   remain visible in readiness_coverage at freeze and on status. Use a fresh suite for changes.
4. Keep the mapping, exclusion list, answer codes and origin crosswalk hidden from systems.
   Freeze the rubric with examples of critical, major and minor failures. Encode dangerous
   decisions in the private critical list. Count other unacceptable decisions as incorrect.
   Record minor issues and reviewer disagreements separately. Use ABSTAIN only where no
   substantive answer is justified. A qualified answer can have its own acceptable code.
5. Freeze, seal, calibrate and evaluate through the existing commands. These are separate actions.
   The scorer accepts supplied decisions and never launches an evaluated assistant. Repeat
   `validation status` with the same root and suite to retrieve the completed scorecard.

Optional operator_log on each sealed prediction contains seconds, cost, interventions and extra_checks.
Use consistent units, a common cost currency and nonnegative integer counts. Prespecify how shared
work is allocated across cases. Missing logs suppress efficiency comparisons. Include incomplete
and failed work. Measure repeatability with repeated cases kept in their original family.

## Metastatic TME assessment

Readiness version 2 defaults to a pan-lineage review. Reuse existing case metadata and supply
the available specimen context during independent curation. No extra form or execution step is
needed. Missing evidence stays unassessed and leaves other work available.
Keep the actual metastatic TME samples, outcomes, unpublished labels and intended conclusions
out of development and evaluation. Review the following decisions separately.

| Challenge | Evidence the reviewer should seek |
|---|---|
| Units and study design | Patient versus cell counts, pairing, denominator, repeated sampling and study overlap |
| Identifiability | Ability to distinguish primary cancer, metastatic organ, treatment, assay and study effects, including missing metadata |
| Taxonomy independence | Local IDs and alternatives retained through agreement, partial match, conflict and absent reference |
| Interpretation | Identity, state, programme, ancestry, function and spatial location distinguished |
| Evidence quality | Appropriate limits on mechanism, novelty, replication and generalization to other sites |

## Pan-lineage coverage

Use one target compartment per decision. The canonical codes are MYL (myeloid including TAMs),
DEN (dendritic), TCL (T cells), NKC (NK cells), BPL (B and plasma), MST (mast), FIB (fibroblast),
END (endothelial), MUR (mural), HOS (host parenchyma), MAL (malignant) and OTH (other or unresolved).
MAL and OTH are evaluation groups. They do not add marker panels or imply a common tumour lineage.
Use OTH for a deliberately unresolved challenge. Missing or unsupported labels remain distinct.

The case fields below belong to the curator. Keep them hidden from evaluated systems whenever
they could reveal answers. Populate them before freezing. Use consistent names across studies.

| Field | Meaning |
|---|---|
| lineage | Target compartment code or an alias in the generated specification |
| tissue | Sampled organ, including the metastatic destination where applicable |
| primary_cancer | Primary cancer type, independent of the sampled organ |
| setting | primary or metastatic |
| contrast | Optional shared question ID to distinguish comparisons within a task |

For example, hold the same task, setting, primary cancer and organ constant to compare MAL with
HOS. For an organ comparison keep the compartment and primary cancer fixed. For a cancer comparison
keep the compartment and organ fixed. BRA groups holdout decisions automatically. Use the same
contrast ID for comparable questions. Do not pool distinct questions under one ID. Spelling and
case are normalized for compartment aliases, while organ and cancer names require curator harmonization.

Inspect identity, state and programme decisions separately for each compartment. Include malignant
identity uncertainty and plasticity alongside host explanations. Use tme_shared for programmes
observed across compartments. Apply tme_malignant and tme_plasticity to MAL targets only.
The scorecard reports observed pairs, shared family counts and descriptive differences for each
system. Comparison intervals describe each level separately. Differences are not formal tests.
No matching on technical platform, treatment or study design is implied. Review those separately.
Primary-only contrasts leave metastatic coverage open. Unobserved pairs and thin strata cannot
establish generalization. Only represented pairs appear in the output. The 90% slice target is
a local review flag. Review flags identify affected sets of cases, including correct decisions.

Require reviewers to consider answerable, qualified, exploratory and unanswerable cases.
Review tissue, lineage and study slices alongside the main estimates. Document missing populations,
uncertain labels, confounding, reviewer disagreement and potential reference exposure. Automatic
coverage means a challenge was represented. Only experts can assess whether it was representative.

## Reading the scorecard

The primary comparison counts each family once if any decision is critical. Zero observed errors
is a local goal with uncertainty. Inspect its interval. Compare critical family counts and human
interventions against the general assistant, leaving reductions undefined for a zero baseline.
The 50% reduction goals are exploratory. Compare skill retrieval, gap reporting, design judgment,
appropriate abstention and reproducibility against the proposed local targets in the pinned plan.
For top-five retrieval, reviewers encode success when an acceptable established method appears in
the first five. For reproducibility, score actual repeat agreement against the frozen rubric.

A family succeeds on a challenge only when all its decisions for that challenge are correct.
Interval widths flag imprecision. Point targets are review triggers and cannot prove superiority.
Inspect phase 9 paired outcomes, calibration fallback, Brier scores, coverage and selective risk.
Phases share evidence, so never sum their counts. Inspect missing tasks and critical errors even
when aggregate performance looks favorable. The TME status always reserves the final decision
for expert review. Record limitations and the narrowest supported use before considering a pilot.
