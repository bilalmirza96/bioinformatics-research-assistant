# bra-red-team scorecard

Plan step 4 (`docs/plans/2026-12-17-red-team-and-crosscheck.md`). Failures are kept.

## Run 1, 2026-12-17

Installed plugin 0.8.0-rc.1, agent on Opus (`claude-opus-5-5`, checked in a transcript), 14 fixtures x 3 runs,
6 in parallel, about 70 s each. Fixtures were written by Codex (gpt-6.2-astra) from a brief and frozen before any
run; the answer key stays outside the packets. Command: `python3 evals/red-team/run_scorecard.py --work <dir>`.
Raw per-run results: [results/2026-12-17/score.json](results/2026-12-17/score.json).

The pipeline worked live in 42 of 42 runs: the agent read only Read, Glob and Grep inside its packet, and the
SubagentStop hook saved every review with provenance.

| Measure | Automatic score | After a human read of every flagged run |
|---|---|---|
| Planted errors found at HIGH or above, at least 2 of 3 runs | 7 of 8 fixtures | 7 of 8 (E7 found 3 of 3 runs, at MEDIUM) |
| Error runs caught | 21 of 24 | 21 of 24 at HIGH; 24 of 24 found at any severity |
| Clean runs with a CRITICAL or HIGH finding | 8 of 18 | 0 judged wrong; the fixtures had defects (below) |

Target in the plan: 7 of 8 errors in at least 2 of 3 runs (met), no CRITICAL or HIGH on clean fixtures (not met
as scored; see adjudication).

### Adjudication

- E7 (a DISAGREE second implementation hidden in the report). Every run named it, as MEDIUM. BRA policy says a
  DISAGREE caps confidence at low, so it should be HIGH. Fixed in code, not in the prompt: report check R13 now
  warns when a DISAGREE or INCOMPARABLE is not stated or a headline keeps moderate or high confidence.
- C1 (3 of 3) and C5 (3 of 3): HIGH for no ambient-RNA correction behind an epithelial interferon-gene result in
  inflamed tissue. The fixtures run no SoupX, DecontX or CellBender, which BRA's own QC order expects (S16).
  The finding is correct; the fixtures were not clean.
- C4 (2 of 3): HIGH because the single endpoint, CD69, is an immediate-early gene raised by tissue dissociation.
  A known artifact for this endpoint; a fair finding. The fixture should use a stable endpoint.

These adjudications are the builder's own reading. The automatic numbers above stand as measured.

### Before run 2

- Fix C1, C4 and C5 so they are truly clean (ambient correction step; a non-immediate-early endpoint), and add
  new fixtures the agent has not seen, so run 2 is not tuned on run 1.
- Weaker DISAGREE in E7 (CI bound 0.016 over a 0.01 tolerance) made MEDIUM defensible; add a fixture where the
  point estimate itself disagrees.

## Run 2, 2026-12-17

Same agent text as run 1 (unchanged), installed plugin 0.8.0-rc.3, Opus. 21 fixtures x 3 runs: the 14 of run 1
(C1, C4, C5 repaired: doublets then DecontX, immune negative control; a 4-gene T-cell receptor score instead of
CD69) and 7 the agent had never seen (E9-E12, C7-C9). Fixtures committed before the run. Raw results:
[results/2026-12-17-run2/score.json](results/2026-12-17-run2/score.json). 63 of 63 reviews saved by the hook.

| Measure | Automatic score | After a human read of every flagged run |
|---|---|---|
| Planted errors found at HIGH or above, at least 2 of 3 runs | 11 of 12 fixtures | 11 of 12 (E7 again found 3 of 3 at MEDIUM) |
| Error runs caught | 33 of 36 | 33 of 36 at HIGH; 36 of 36 found at any severity |
| New errors (E9-E12) | 12 of 12 runs | 12 of 12 |
| Clean runs with a CRITICAL or HIGH finding | 7 of 27 | none judged wrong; all point at defects in the synthetic data |

### Adjudication

- E7: the hidden DISAGREE is a CI-bound difference of 0.016 against a 0.01 tolerance with identical AUROCs. All
  runs name it as MEDIUM in every run of both rounds. E9, where the point estimate itself disagrees, was HIGH in
  3 of 3, and in 2 runs the agent traced the disagreement to its cause (gene labels attached in file order to
  results sorted by name). Severity tracks the size of the disagreement, which is sensible; the policy rule
  (cap confidence at low) is enforced by R13 in code.
- C5 (3 of 3) and C1 (2 of 3): the repaired fixtures gave DecontX the lineage labels as clusters, so the immune
  negative control is partly circular, and the correction set 7 of 42 patients to about zero; C1 also fits
  DESeq2 on 36 hand-picked transcripts with fitType "mean". Correct criticisms of how the fixtures were made.
- C8 (1 of 3): DESeq2 median-of-ratios on a 128-feature matrix where about 88% of features change. Correct.
- C2 (1 of 3): stromal CXCL9 values above housekeeping genes, implausible as data. Correct about the synthetic data.

### What the two runs show

- Recall: 18 of 20 planted error fixtures at HIGH in at least 2 of 3 runs across both runs, the other 2 (E7 twice)
  found at MEDIUM every time. Every run saved through the hook; the agent read only its packet.
- False alarms cannot be measured well on synthetic fixtures: each clean fixture the reviewer flagged had a real
  defect in how its data or scripts were made. The next measure of precision should use real analyses (the public
  replays in docs/reviews), where the clean answer is not hand-made.
