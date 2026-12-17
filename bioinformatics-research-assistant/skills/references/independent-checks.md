# Independent checks before a report is delivered

Added with the 0.5.0 assurance work (ported 2026-12-17).

Run `python3 <plugin>/tools/bra.py audit --root <project> --report <report>`. Check active registry scripts, claims and independent review coverage. Resolve remaining source checks for tables, arrays, non-JSON formats, confidence intervals, P values and denominators against the original output. The scalar check covers only the registered value. For independent review use `bra.py review --help`. Bind each claim with --claim and the report with --file. Record the returned head outside the ledger. A reviewer signoff cannot create scientific approval.
