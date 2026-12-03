# Linear perturbation baseline (Ahlmann-Eltze, Huber, Anders)

BRA module (own; code from https://github.com/const-ae/linear_perturbation_prediction-Paper)

Stage: S12 Perturbation Modeling, In-Silico Screening & Virtual Cells. Ecosystem: Hybrid. Evidence level: peer_reviewed.

## What it answers

The simple reference every perturbation predictor is compared with: a ridge-regularized linear model on PCA
embeddings of genes and perturbations, plus the mean and additive predictions, fitted on pseudobulk expression.

Question types: perturbation_response.

Natural next steps (extensions, not answers): `gears`, `cpa_biolord`, `state_arc`, `scgpt`.

## Input contract

- gears_format_h5ad
- perturbation_labels_with_ctrl
- train_test_split_of_perturbations

## Output contract

- baseline_perturbation_predictions
- per_perturbation_error_table

## When not to use

- It is a calibration bar, not a mechanistic model; it does not model non-additive gene interactions.
- With embeddings from the training data it can only predict perturbations that have an embedding; unseen
  perturbations need an embedding from another source (the paper used other datasets or model embeddings).
- The published scripts expect data in the GEARS format (perturb_processed.h5ad with a 'condition' column and a
  'ctrl' group).
- The published scripts set BASILISK_EXTERNAL_CONDA to a path on the authors' cluster; change or remove that
  line on another machine.

## Author decisions (these win)

- BRA lint S14 (methods review 2026-11-29): a perturbation predictor is reported next to a linear or mean
  baseline on the same split (module linear_pert_baseline; Ahlmann-Eltze 2025).
- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.

## Evidence

- Method paper (it proposed the baseline and is itself the benchmark): Ahlmann-Eltze C, Huber W, Anders S.
  Deep-learning-based gene perturbation effect prediction does not yet outperform simple linear baselines.
  Nature Methods 2025;22:1657-1661. doi:10.1038/s41592-025-02772-6 (PMID 40759747). Crossref type
  journal-article, checked 2026-12-02 by `tools/verify_evidence.py`. Finding: five foundation models and two
  other deep-learning models (GEARS and CPA) did not outperform the simple baselines.
- Code: https://github.com/const-ae/linear_perturbation_prediction-Paper (HTTP 200 on 2026-12-02; MIT). Archived
  copy: doi:10.5281/zenodo.14832393 (HTTP 200).
- Independent benchmark: `benchmark.doi` is empty, because the paper's own authors proposed the baseline. No
  independent replication was looked up in this pass.

## How to run

`example.R` in this folder. There is no package: the method is the benchmark code of the paper. The example
calls the published scripts unchanged, as `benchmark/README.md` ("Reproduce some results") shows: split the
perturbations, fit the linear model (pseudobulk per condition, PCA embeddings of genes and perturbations from
the training data, ridge-regularized linear map), compute the mean prediction and the observed values, then
score the held-out perturbations. Seed 42 replaces the README's seed 1. Code source:
https://github.com/const-ae/linear_perturbation_prediction-Paper, retrieved 2026-12-02. CPU only; no model
download; the first step downloads the Adamson data set. Set-up: R 4.4.1 with `renv::restore()` in `benchmark/`,
and the conda environment `gears_env2` for the two Python steps. The example passed `bra_gate.py lint` and an R
parse check; it was not run (the repository and its R library are not installed on the build machine).

## How to cite

Ahlmann-Eltze C, Huber W, Anders S. Nature Methods 2025;22:1657-1661. doi:10.1038/s41592-025-02772-6
