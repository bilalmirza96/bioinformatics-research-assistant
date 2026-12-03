# CPA / Biolord / PerturbNet

BRA pointer module (code in pack skill bio-gene-regulatory-networks-perturbation-simulation)

Stage: S12 Perturbation Modeling, In-Silico Screening & Virtual Cells. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Deep generative models that split a cell's expression into basal state, perturbation and covariates, to predict
responses to drug doses, combinations or contexts not measured (CPA; biolord and PerturbNet are related models).

Question types: perturbation_response.

Natural next steps (extensions, not answers): `linear_pert_baseline`, `gears`, `state_arc`.

## Tools in this module

- **CPA** (primary; Compositional Perturbation Autoencoder): learns separate latent parts for basal state,
  perturbation with dose, and covariates; predicts unseen doses, combinations and contexts. Python (PyTorch,
  built on scvi-tools), https://github.com/theislab/cpa. Licence: the LICENSE file is BSD 3-Clause;
  pyproject.toml says MIT.
- **biolord**: disentangles known attributes (for example drug, dose, cell type) into separate latent spaces for
  counterfactual prediction. Python, BSD 3-Clause, https://pypi.org/project/biolord/ (`pip install biolord`).
  Paper: Piran et al., Nature Biotechnology 2024, doi:10.1038/s41587-023-02079-x.
- **PerturbNet**: predicts the distribution of cell states for unseen chemical or genetic perturbations from a
  perturbation representation. Python, GPL-3, https://github.com/welch-lab/PerturbNet (`pip install --upgrade
  PerturbNet`). Paper: Yu et al., Molecular Systems Biology 2025, doi:10.1038/s44320-025-00131-3.

## Input contract

- raw_counts
- perturbation_dose_covariates

## Output contract

- disentangled_counterfactuals

## When not to use

- In an independent benchmark CPA did not beat simple baselines for double perturbations (Ahlmann-Eltze 2025);
  always report a linear or mean baseline on the same split.
- Evaluate on held-out perturbations or held-out contexts, never on cells from the training conditions.
- A prediction is a hypothesis for an experiment, not a measured response.
- Training needs PyTorch and in practice a GPU.

## Author decisions (these win)

- BRA lint S14 (methods review 2026-11-29): a perturbation predictor is reported next to a linear or mean
  baseline on the same split (module linear_pert_baseline; Ahlmann-Eltze 2025).
- Author decision (module batch brief 2026-12-02; BRA lint S8): scVI-family models take raw counts, passed as
  layer="counts"; never log-normalized values.
- Author decision (module batch brief 2026-12-02; BRA lint S2): QC filtering runs before normalization.
- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.

## Evidence

- Method paper (CPA): Lotfollahi M, et al. Predicting cellular responses to complex perturbations in
  high-throughput screens. Molecular Systems Biology 2023. doi:10.15252/msb.202211517 (PMID 37154091). Crossref
  type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- biolord and PerturbNet papers: DOIs above, both Crossref journal-article, opened 2026-12-02.
- Packages: the three package pages returned HTTP 200 on 2026-12-02. CPA install (its documentation): PyTorch
  1.13.1 or later, then `pip install git+https://github.com/theislab/cpa`.
- Independent benchmark: Ahlmann-Eltze C, Huber W, Anders S. Deep-learning-based gene perturbation effect
  prediction does not yet outperform simple linear baselines. Nature Methods 2025;22:1657-1661.
  doi:10.1038/s41592-025-02772-6 (PMID 40759747). Five foundation models and two other deep-learning models
  (GEARS and CPA) were compared with simple baselines for single and double perturbations; none outperformed the
  baselines. The benchmark tested CPA only (double perturbations); biolord and PerturbNet have no independent
  benchmark recorded here.

## How to run

The code lives in the pack skill `bio-gene-regulatory-networks-perturbation-simulation` (CellOracle, Dynamo,
GEARS, scGen, CPA). Invoke that skill for CPA. The pack skill does not name biolord or PerturbNet; for those
follow the packages' own tutorials. Training needs PyTorch and in practice a GPU; CPA also offers pretrained
models and datasets as a download (README). The CPA README recipe filters cells, saves raw counts in
`adata.layers['counts']`, then normalizes.

## How to cite

Lotfollahi M, et al. Molecular Systems Biology 2023. doi:10.15252/msb.202211517. For biolord: Piran Z, et al.
Nature Biotechnology 2024. doi:10.1038/s41587-023-02079-x. For PerturbNet: Yu H, et al. Molecular Systems
Biology 2025. doi:10.1038/s44320-025-00131-3
