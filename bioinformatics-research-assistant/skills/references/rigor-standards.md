# BRA rigor standards

These override any bioSkills or K-Dense default. Codes match `tools/bra_gate.py`; lessons ids match
`lessons-log.json` (most were learned in CRA projects and keep their CRA ids).

| Code | Rule | Enforced by | Source |
|---|---|---|---|
| I1-I6 | Sample identity, pairing and provenance come from the deposited metadata and are recorded in `bra/intake.json` before any analysis script | `bra_gate.py intake`, guard | GSE195832 pre/post misread as tumor/normal; L143 |
| D1 | Seed 42 | `design`, lint S1 | L033 |
| D2 | A multiple-testing method for every family of tests (BH by default) | `design`, lint S3 | L032 |
| D3 | Group comparisons test the independent unit (pseudobulk or mixed model), not cells | `design` | L029 |
| D5 | At least 2 independent units per group; fewer than 3 is exploratory | `design` | L029 |
| D6 | Paired design matches intake pairing | `design`, lint S5 | L029 |
| D7 | Six or fewer patients: leave-one-patient-out and per-patient dominance check | `design`, report | L030 |
| D9 | Each tool is chosen from its authors' docs, its paper and the benchmarks; every setting, defaults included, has a reason for these data; the author sees the benchmark table and selects the tool | `design` | BRA-L002 |
| D10 | Every decision goes in `bra/decisions.md`, with reviewer fields for an independent bioinformatician to fill before submission | `design` | BRA-L002 |
| A1-A2 | The author approves intake and design in their own words; any later edit reopens approval | `approve`, guard G3 | CRA HALT lesson: an assistant must never sign for the author |
| S1 | `random_state=42` on every stochastic call (PCA, neighbors, UMAP, Leiden, splits, models); `set.seed(42)` in R | lint, guard | L033 |
| S2 | QC and doublet filtering before normalization | lint, guard | research-protocol.md |
| S3 | P-values are adjusted (BH-FDR) | lint, guard | L032 |
| S4 | Bootstrap (BCa) 95% CI on every AUROC | lint, guard | L031 |
| S5 | Paired tests for paired designs | lint (with the project design) | L029 |
| S6 | Myeloid/TAM states only via `~/Library/Mobile Documents/com~apple~CloudDocs/Claude/Claude_Research/templates/tam-taxonomy/tam_taxonomy.py`; at least 3 genes per state; no M1/M2 | lint (M1/M2 hard, missing module warn) | L059, L107 |
| S7 | GENIE: an off-panel gene is NaN (not tested), never wild-type | lint | L061 |
| S8 | scVI-family models get raw counts (`layer='counts'`), never normalized values | lint | scvi-tools skill |
| S9 | No cell-level DE on the design comparison when the design says pseudobulk or mixed model | lint | L029 |
| S10 | Tumour integration says where malignant cells are handled (CNV split) | lint (warning) | external review 2026-11-29 |
| S11 | Cell-type proportions use a compositional method (Milo, scCODA, sccomp, propeller) | lint (warning) | bio-single-cell-differential-abundance |
| S12 | No clusters, distances or tests on UMAP/t-SNE coordinates | lint (warning) | scseq-methods-system DAG_06 |
| S13 | Foundation-model embeddings are compared with a simple baseline (HVG+PCA, Harmony, scVI) | lint (warning) | DAG_04; Kedzierska 2025 Genome Biol |
| S14 | Perturbation predictors are compared with a linear baseline | lint (warning) | DAG_05; Ahlmann-Eltze 2025 Nat Methods |
| S15 | No spot deconvolution on raw 2 um bins; aggregate or segment into cells first | lint (warning) | DAG_10 |
| S16 | Doublet detection on uncorrected counts before SoupX or DecontX; CellBender may run first. Overrides the bioSkills order | lint | Author decision 2026-11-29; Meier et al., bioRxiv 2026, doi:10.64898/2026.10.13.758369 |
| R7 | Every step neither pack covers is reported: to the author when found, and in the report's Pack gaps table (stage, need, what was searched, closest skill) | `bra_gate.py report` | Author directive 2026-11-28 |
| R1-R6 | Dated 14-section report; Stage/Skill table; seed and versions; every registry key from a lint-clean script; every p has a sibling `<id>.q` key | `bra_gate.py report`, `bra_registry.py` | L026, L045, L071 |

Not mechanically enforced (the report and red team must cover them):
- Genomic platform and units are stated and never mixed silently (L093).
- Claims of absence ("no difference", "not tested") are checked against the registry, never written from memory (L073).
- Batch and patient are not confounded with condition; if they are, say so and do not claim a condition effect.
- External validation uses a dataset that played no part in discovery.
