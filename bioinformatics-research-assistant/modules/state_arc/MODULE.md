# STATE (Arc Institute)

BRA module (own; code from https://github.com/ArcInstitute/state)

Stage: S12 Perturbation Modeling, In-Silico Screening & Virtual Cells. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Transformer model from the Arc Institute that predicts how a set of cells shifts after a genetic or chemical
perturbation, including in cell contexts not seen in training; trained or run with the 'state' command-line
tool.

Question types: perturbation_response.

Natural next steps (extensions, not answers): `linear_pert_baseline`, `gears`, `mixscape_pertpy`.

## Input contract

- raw_counts_qc_passed
- perturbation_labels
- cell_type_or_context_labels
- split_config_toml

## Output contract

- predicted_perturbed_cells
- cell_eval_metrics

## When not to use

- Report a linear or mean baseline on the same split (BRA lint S14); no independent benchmark of STATE is
  recorded here.
- Transfer to unseen cell lines remains hard: Arc's own Virtual Cell Challenge 2026 wrap-up (19 Nov 2026) says
  the winning entry covered 44% of the distance between the cell-context mean and a replicate experiment on
  held-out lines.
- Code is CC BY-NC-SA 4.0 and model weights have a non-commercial licence and an acceptable-use policy: no
  commercial use.
- Training expects a GPU (the default training config sets devices: 1 GPU) and pretrained checkpoints are a
  separate model download.
- A prediction is a hypothesis for an experiment, not a measured response.

## Author decisions (these win)

- BRA lint S14 (methods review 2026-11-29): a perturbation predictor is reported next to a linear or mean
  baseline on the same split (module linear_pert_baseline; Ahlmann-Eltze 2025).
- Author decision (module batch brief 2026-12-02; BRA lint S2): QC filtering runs before normalization.
- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.

## Evidence

- Method paper: Adduri AK, et al. Predicting cellular responses to perturbation across diverse contexts with
  State. Cell 2026. doi:10.1016/j.cell.2026.07.052 (PMID 42673963). Crossref type journal-article, checked
  2026-12-02 by `tools/verify_evidence.py`. The repository README still links the preprint,
  doi:10.1101/2025.06.26.661135 (Crossref posted-content).
- Package: https://github.com/ArcInstitute/state (HTTP 200 on 2026-12-02); PyPI name `arc-state`. Install
  (README): `uv tool install arc-state`.
- Licence: code CC BY-NC-SA 4.0; model weights and output under the Arc Research Institute State Model
  Non-Commercial License and Acceptable Use Policy. Non-commercial use only.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry cites Arc's Virtual Cell
  Challenge 2026 wrap-up (read 2026-12-02): the winning entry covered 44% of the distance between the
  cell-context mean and a replicate experiment on held-out cell lines. That is Arc's own report about challenge
  entries, not an independent benchmark of STATE.

## How to run

`example.py` in this folder: the four documented `state tx` commands (preprocess_train, train, predict, infer),
run as the README shows, with `training.train_seed=42` and `use_wandb=false` added (both keys read in the
repository configs). Code source: https://github.com/ArcInstitute/state (README.md), retrieved 2026-12-02.
**Needs a GPU** for training (the default config sets one GPU). **Model download**: pretrained checkpoints (for
example the SE-600M embedding model the README names) are separate downloads under the model licence; the README
text does not give the download address, and its Colab notebooks were not opened. The example passed
`bra_gate.py lint` and a Python syntax check; it was not run (arc-state is not installed on the build machine).

## How to cite

Adduri AK, et al. Cell 2026. doi:10.1016/j.cell.2026.07.052
