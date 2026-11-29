# Hand-off to the Clinical Research Assistant (CRA)

BRA computes; CRA writes and draws. One academic voice and one figure style across both.

| Need | CRA route (`Skill(skill="clinical-research-assistant:clinical-research-assistant", args="<route> ...")`) | Pass |
|---|---|---|
| Publication figure | `visualize` | Registered values only; the figure script reads `Reports/OMICS_RESULTS_REGISTRY.json` or the stage JSON, never recomputes |
| Methods / Results / Discussion / Introduction / abstract / manuscript | `write-methods-results`, `write-discussion`, `write-introduction`, `write-abstract`, `write-manuscript` | The analysis report and the registry path. CRA's checks take it as `--registry Reports/OMICS_RESULTS_REGISTRY.json` (`claim_audit.py`, `stat_consistency.py`, `voice_check.py`) |
| Literature, citations | `literature-review` and CRA's citation gate | The question and key findings |
| Slides | `present` | The report and figures |
| Clinical outcomes on omics features (survival, registry cohorts) | `analyze`, in a separate CRA project | BRA's per-patient feature table, copied into the CRA project's `data/raw/` with a manifest |

Rules:
- Methods text names each Skill/tool from the report's Stage/Skill table, with versions.
- N in prose is patients unless the sentence says cells.
- CRA never re-runs omics computation; a number missing from the registry goes back to BRA `analyze`.
