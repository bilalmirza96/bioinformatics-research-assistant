# Hand-off to the Clinical Research Assistant (CRA)

BRA computes on omics data; CRA writes and draws. One academic voice and one figure style across both.

## Who fits which model (author directive A1, 2026-12-02)

Both plugins can fit survival and response models.

| Work | Plugin | How |
|---|---|---|
| Survival, response or signature-validation model on an omics-derived patient feature | BRA | Survival stage (`skills/internal/survival/SKILL.md`), in the BRA project |
| Registry or clinical-cohort survival with no omics feature (NCDB, SEER, NSQIP, institutional cohorts) | CRA | `analyze`, in a CRA project |
| A clinical model that takes a BRA feature as one covariate among many (full analysis ladder, IPTW, mediation) | CRA | `analyze`, in a separate CRA project, on the feature table BRA exports |
| Prose, publication figures, literature, slides | CRA | Routes below |

## The frozen-feature contract

It applies whichever plugin fits the model.

1. The feature is frozen before any outcome is read: definition, units, denominator (fraction of recovered
   cells or density per tissue area), aggregation rule, QC exclusions, discovery status, cutoff type.
2. The time origin is stated. A feature from a specimen taken after it enters a landmark analysis or a
   narrower claim. It is never treated as known at diagnosis.
3. An outcome-optimised cutoff is exploratory. It is never handed over as prespecified.
4. For validation, the signature, its direction, the preprocessing and the success criterion are frozen
   before validation outcomes are read. Patient overlap between cohorts is checked by patient id.
5. The model reports events, events per variable and the proportional-hazards check.

BRA exports two files, and nothing else defines the feature:
- the frozen patient-level feature table (`feature_table.path` in the freeze; patient id and feature only);
- `bra/feature_freeze.json` (with the table's SHA-256).

When CRA fits the model, copy both into the CRA project's `data/raw/` with a manifest. CRA does not change the
feature, its cutoff or its exclusions; a change goes back to BRA as a new freeze.

## Routes

| Need | CRA route (`Skill(skill="clinical-research-assistant:clinical-research-assistant", args="<route> ...")`) | Pass |
|---|---|---|
| Publication figure | `visualize` | Registered values only; the figure script reads `Reports/OMICS_RESULTS_REGISTRY.json` or the stage JSON, never recomputes |
| Methods / Results / Discussion / Introduction / abstract / manuscript | `write-methods-results`, `write-discussion`, `write-introduction`, `write-abstract`, `write-manuscript` | The analysis report and the registry path. CRA's checks take it as `--registry Reports/OMICS_RESULTS_REGISTRY.json` (`claim_audit.py`, `stat_consistency.py`, `voice_check.py`) |
| Literature, citations | `literature-review` and CRA's citation gate | The question and key findings |
| Slides | `present` | The report and figures |
| Clinical model with a BRA feature as a covariate | `analyze`, in a separate CRA project | The frozen feature table and `bra/feature_freeze.json` |

Rules:
- Methods text names each Skill/tool from the report's Stage/Skill table, with versions, and states the
  freeze: what the feature is, its denominator, and that it was fixed before outcomes were read.
- N in prose is patients unless the sentence says cells. Survival prose gives events as well.
- CRA never re-runs omics computation; a number missing from the registry goes back to BRA.
- A survival number fitted in BRA is registered in BRA's registry; one fitted in CRA is registered in the CRA
  project. The same estimate is never registered in both.
