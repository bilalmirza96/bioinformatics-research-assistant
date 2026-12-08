# GEARS

BRA pointer module (code in pack skill bio-gene-regulatory-networks-perturbation-simulation)

Stage: S12 Perturbation Modeling, In-Silico Screening & Virtual Cells. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Graph neural network that uses gene-ontology and co-expression graphs to predict the expression change after
single-gene or multi-gene perturbations, including gene combinations not measured.

Question types: perturbation_response.

Natural next steps (extensions, not answers): `linear_pert_baseline`, `cpa_biolord`, `state_arc`, `celloracle`.

## Input contract

- log1p_matrix
- perturbation_labels
- go_coexpression_graph

## Output contract

- predicted_perturbation_effects

## When not to use

- In an independent benchmark GEARS did not beat simple additive or linear baselines (Ahlmann-Eltze 2025);
  always report the baseline on the same split.
- Not designed for training across cell types or for transfer between cell types (GEARS README).
- Trained on single-gene data alone it cannot reliably predict combinations (GEARS README).
- Too few cells per perturbation or too few perturbations may not work (GEARS README).
- A prediction is a hypothesis for an experiment, not a measured response.

## Author decisions (these win)

- BRA lint S14 (methods review 2026-11-29): a perturbation predictor is reported next to a linear or mean
  baseline on the same split (module linear_pert_baseline; Ahlmann-Eltze 2025).
- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.

## Evidence

- Method paper: Roohani Y, Huang K, Leskovec J. Predicting transcriptional outcomes of novel multigene
  perturbations with GEARS. Nature Biotechnology 2024. doi:10.1038/s41587-023-01905-6 (PMID 37592036). Crossref
  type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/cell-gears/ (HTTP 200 on 2026-12-02; MIT). Install (README): install PyTorch
  Geometric, then `pip install cell-gears`.
- Independent benchmark: Ahlmann-Eltze C, Huber W, Anders S. Deep-learning-based gene perturbation effect
  prediction does not yet outperform simple linear baselines. Nature Methods 2025;22:1657-1661.
  doi:10.1038/s41592-025-02772-6 (PMID 40759747). Five foundation models and two other deep-learning models
  (GEARS and CPA) were compared with simple baselines for single and double perturbations; none outperformed the
  baselines.

## How to run

The code lives in the pack skill `bio-gene-regulatory-networks-perturbation-simulation`. Invoke that skill; this
page adds only the metadata BRA needs to suggest the method. The README example trains on a CUDA GPU; the
benchmark authors note GEARS can also run on a CPU. Its data loader fetches the published datasets by name
(README). Always run module `linear_pert_baseline` on the same split and report both.

## How to cite

Roohani Y, Huang K, Leskovec J. Nature Biotechnology 2024. doi:10.1038/s41587-023-01905-6
