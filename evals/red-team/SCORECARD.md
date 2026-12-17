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
