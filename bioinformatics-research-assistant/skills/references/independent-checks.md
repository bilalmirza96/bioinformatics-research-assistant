# Independent checks before a report is delivered

Added with the 0.5.0 assurance work (ported 2026-12-17).

Run `python3 <plugin>/tools/bra.py audit --root <project> --report <report>`. Check active registry scripts, claims and independent review coverage. Resolve remaining source checks for tables, arrays, non-JSON formats, confidence intervals, P values and denominators against the original output. The scalar check covers only the registered value. For independent review use `bra.py review --help`. Bind each claim with --claim and the report with --file. Record the returned head outside the ledger. A reviewer signoff cannot create scientific approval.

## Red team (advisory, added 0.8.0)

A fresh-context reviewer, the `bra-red-team` agent, attacks the work for what code cannot check: unit of
inference, confounding, leakage, biology, alternative explanations, overclaiming and fragility. It never
blocks anything (author decision 2026-12-17); its open findings go in the report's limitations.

1. `python3 <plugin>/tools/bra.py red-team packet --root <project> --mode results --report <report>`
   (or `--mode design` after the design stage, optional). The packet holds text records only: no matrices,
   raw data or controlled-access paths.
2. Dispatch the `bra-red-team` agent with the mode and the packet path it printed. Give it nothing else:
   no summary of the analysis and no view of what is right.
3. The SubagentStop hook saves its findings in `bra/red-team/<mode>/reviews/`. Do not copy or edit them.
4. Show the author each CRITICAL or HIGH finding. Fix it and run a new review, or record their response in
   their own words: `bra.py red-team respond --root <project> --mode results --finding <id> --quote "<their words>"`.
5. `bra.py red-team status --root <project> --report <report>` lists what is missing, stale or open. A review
   goes stale when the design, scripts, receipts, outputs, registry, crosscheck records or headline tables
   change, not when only the prose changes.
