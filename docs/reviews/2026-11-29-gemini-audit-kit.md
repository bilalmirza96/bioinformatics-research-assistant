# Gemini audit kit: triage (2026-11-29)

Gemini sent an audit kit (`bra_plugin_auditor.py`, `scripts/pretool_bio_guard.py`). Its code was read first and run
isolated (`python3 -I`) on the plugin folder. Each finding was checked against BRA's files and the skill packs.

Auditor result: 76/100, HIGH 2, MEDIUM 1. `claude plugin validate --strict`: passed (one warning: no icon).

| Item | Claim | Decision | Reason |
|---|---|---|---|
| HK-005 (x2) | `${CLAUDE_PLUGIN_ROOT}` unquoted in hooks.json | Rejected | False positive. The command is `python3 -S "${CLAUDE_PLUGIN_ROOT}/hooks/bra_guard.py"`; the auditor's regex misses the quotes. |
| BIO-005 | No compositional abundance method | Adopted as S11 (warning) | Correct: proportions are compositional. `bio-single-cell-differential-abundance` names Milo, scCODA, sccomp, propeller. |
| G1 | Doublet detection must precede SoupX/DecontX | Adopted as S16 (hard), author decision 2026-11-29 | The packs say ambient first (`bio-workflows-scrnaseq-pipeline` line 52; `bio-single-cell-doublet-detection`). Correction 2026-11-29: the benchmark exists. Meier et al., Oshlack lab, bioRxiv doi:10.64898/2026.10.13.758369 (17 Oct 2026, not peer reviewed), checked on Crossref and the bioRxiv API. It reports doublet detection works best before decontX or SoupX, but CellBender can go first. It is the only formal study of the order found. The author chose doublets first; CellBender may run first. |
| G2 | scVI after log1p needs `layer='counts'` | Adopted as S8 (hard) | Correct. The scvi-tools skill: SCVI takes unnormalized RNA counts. |
| G3 | Cell-level DE across conditions | Adopted as S9 (hard) | Correct (L029). BRA uses the design's own comparison variable and test level, not a fixed word list, so cluster markers still pass. |
| G4 | scVI on tumour data without malignant split | Adopted as S10 (warning) | Reasonable: patient-specific malignant cells can drive the latent space. Warning only; some questions integrate all cells on purpose. |
| G5 | Modal GPU functions need scaledown/timeout | Rejected | BRA does not run on Modal. Cost control is not a method rule. |
| G6 | scPRINT imputation needs a masked-gene holdout | Rejected for now | Too narrow for a lint rule. The D9 tool-selection step already requires the tool's docs, paper and benchmarks. |
| G7 | Deny every `rm -rf` | Rejected | Too broad; it blocks routine scratch cleanup. Raw data is protected by `Datasets/` being read-only (L143) and Claude Code permissions. |
| Icon | No plugin icon | Not done | Local plugin, not submitted to the directory. |

Rules S8-S11 are in `tools/bra_gate.py` with tests in `tools/tests/test_bra.py`.

## Second review: `templates/scseq-methods-system` (same day)

A Gemini-built handbook: 103 methods, 12 hard stops, 8 profiles. Kept as a reference shortlist, not as rules,
because BRA's methods come only from the packs. Four of its hard stops became lint warnings, since they are sound
and BRA did not check them: DAG_06 -> S12 (UMAP inference), DAG_04 -> S13 (foundation-model baseline),
DAG_05 -> S14 (perturbation linear baseline), DAG_10 -> S15 (deconvolution on 2 um bins). Warnings, not hard
stops: the detection is by keyword, and the author answers each warning in the report.
Not adopted: DAG_01 (contradicts bioSkills, as G1 above); DAG_08 (rests on one unverifiable preprint);
DAG_02/03/07/09/11 (already S8, D3/S9, S11, the doublet skill, S10); DAG_12 (compute routing, not method).
51 tests pass.
