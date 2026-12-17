# BRA 0.5.0 candidate

15 December 2026 | Supervised use | No production migration

## What changes on upgrade

Use a separate checkout until you have compared the candidate with your installed copy. Preserve the old environment, registry and receipts. Do not change active jobs. A receipt records an execution. It cannot establish whether the question was scientifically appropriate.

- Recheck each post-QC contrast before inference. Schema 4 checks duplicate sample IDs within studies, study support per target, disconnected comparisons, cross-arm patients and malformed counts. A disconnected contrast fails. Partial support requires review. This checks connectivity for an additive study and group model. It cannot establish general model rank or link the same person across studies. Reconcile patient IDs with the source crosswalk.
- Unknown planned module IDs now block execution. Refresh missing or outdated input inspections. Record known unavailable input tokens as a JSON array in `bra/unavailable_inputs.json`. The command `methods` exposes exact contract names. An unchecked input requires independent verification. A suggestion never authorizes selection.
- New registry writes require matching context, script, inputs, outputs and log. Historical receipts remain intact. They can fail the stronger checks. Review the original record and determine whether an authorized rerun is appropriate. Never reconstruct a missing receipt from a final table.
- BRA serializes cooperative registry writers and records running and failed jobs. Other processes can still change files. If a job is interrupted, check the process and log before considering a retry. Registry batches use the CRA atomic option and a private snapshot of the submitted file. Upgrade incompatible backends separately.
- Use an exact top-level JSON key or a leading-slash JSON Pointer for the result value. Escape literal slash as ~1 and tilde as ~0. The key /values/0 selects the first entry in values. Save the original scalar precision. Mismatches, invalid JSON and missing named keys stop registration. Unkeyed objects, arrays and non-JSON sources need manual verification. The check does not verify the confidence interval, P value, sample size or choice of estimand.

## Operating sequence

Run from the plugin directory. Set PROJECT to the approved project path. Keep snapshots outside the project. All examples below except the independent review commands are read-only with respect to the project.

```sh
python3 tools/bra.py doctor
python3 tools/bra.py next --root "$PROJECT"
python3 tools/bra.py audit --root "$PROJECT"
python3 tools/bra.py methods --root "$PROJECT"
python3 tools/bra.py split-audit --help
python3 tools/bra.py runtime plan --root "$PROJECT" --rows 100000 --columns 20000 --copies 3 --bytes-per-value 8 --scratch-bytes 5000000000
python3 tools/bra.py runtime snapshot --root "$PROJECT"
python3 tools/bra.py runtime audit --root "$PROJECT" --script scripts/03_de.py
```

The example assumes three dense copies and five GB of scratch space. Replace these with actual dimensions and estimates. This calculation does not predict runtime, sparse memory use, accelerator memory or total peak allocation. Save snapshot JSON and supply it to snapshot with --compare FILE. It describes the calling Python environment. Check the interpreter actually used in each receipt, including any R or container environment.

Audit exits 2 for blockers, 1 for review and 0 for completed scoped checks. A post-QC check can be pending during preparatory QC. Review method_guidance even when the structural checks pass. Include --script repeatedly for selected receipts. Add --report PATH for report structure, active registry scripts, scalar comparisons and review coverage. The audit does not authorize any action. Inspect the scope before interpreting a successful exit.

Use `bra/split-audit.json` for split and testing-family records. The split-audit help contains a complete example. Use stable patient IDs and list every learned preprocessing step and all patients used to fit it. Reserve permanent external cohorts explicitly. Record the planned and applied multiplicity methods and the complete hypothesis lists. The audit checks the declarations against one another. Compare them with the code and frozen plan.

## Independent review

For a new review, replace the example identifiers and paths with the actual ones. Include --file bra/split-audit.json if present. Include the report and each --claim KEY when reviewing results.

```sh
python3 tools/bra.py review open --root "$PROJECT" --id design01 --actor analyst --reviewer reader --file bra/question.json --file bra/design.json
python3 tools/bra.py review status --root "$PROJECT" --id design01
```

The reviewer records a finding with find, --issue ID and --note TEXT. The analyst updates the artifact and uses fix. The reviewer checks the revised artifact before verify and sign. Each action requires --actor and the latest --head. Keep the head outside the project and check it on status. A later edit can invalidate prior verification. Open a new review for changed signed work. Keep the earlier ledger for traceability. Roles are self-declared and hashes alone cannot authenticate authors. A signoff cannot approve a scientific question or design.

## Evidence and release checks

`watch` inventories publication and benchmark DOIs without a network request. With --fetch it queries metadata for the catalog only. Use --method ID to restrict scope. Keep the first JSON output as a baseline and use --previous FILE with the same scope on the next fetch. A baseline, notice, lookup failure, changed metadata or removed DOI requires attention. The fetch exit status does not cover missing DOI fields. Inspect missing_doi separately. Review the underlying paper and any linked notices before changing a default. This is not a comprehensive retraction search or discovery service.

```sh
python3 tools/build_catalog.py --check
python3 tools/bra.py challenge
python3 -m pytest -q -rs tools/tests
```

Set BRA_TEST_KDENSE_CHECKOUT to a reviewed K-Dense checkout and BRA_TEST_CRA_ROOT to the reviewed CRA plugin directory. Inspect skipped tests. The CRA integration test uses a temporary synthetic project. It tests a real backend with an accepted value, a rejected mismatch and atomic batch rollback. CRA clinical-project guards are inactive outside a CRA project. No author credentials or existing clinical registry are needed.

## Evidence on 15 December

The Linux verification run passed 224 tests with no skips and one dependency warning. The explicit public challenge run passed 30 rejection checks and 10 controls. Some cases are also exercised by pytest. Do not sum these totals or infer independent scientific accuracy. The CRA registry script came from commit 6c97cc7e23eaee356571e050aba5f68e26eb341b. Both upstream collections matched all 738 pinned SKILL.md documents. This does not validate their dependencies or a native host installation.

Of 112 modules, 21 had all input tokens recognized, 31 had partial coverage and 60 had none. Only 38 had a benchmark DOI and finding. Independence remains unassessed. 108 lacked a recorded tested version. The offline inventory found 123 distinct DOIs. The metadata comparison was tested on fixtures. No live surveillance schedule was deployed.

## Outstanding release evidence

1. Compare native Mac, Claude and Codex behavior with the reviewed checkout, including approval enforcement. Test a sandbox copy of an existing project before migrating.
2. Complete the [independent held-out evaluation](../../bioinformatics-research-assistant/tools/evaluation/README.md) with a separate curator. Retain all incorrect and abstained cases. Do not retune using release holdouts.
3. Follow the [scientific validation plan](2026-12-14-portable.md) for patient-level replication, integration, annotation, differential testing and other modalities. Record actual package versions, failures, licenses and comparator results.
4. Statistical power, general model rank, causal identification, missing-data assumptions, model calibration and unreported leakage still require study-specific review.
