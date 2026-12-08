# BRA module (own; code from https://github.com/ArcInstitute/state)
#
# STATE (Arc Institute): train a State Transition (ST) model and predict perturbation responses.
#
# Source URL:       https://github.com/ArcInstitute/state  (README.md, section "State Transition Model (ST)":
#                   preprocess_train, train, predict, infer, and "ST TOML configuration")
# Retrieved:        2026-12-02
# Upstream licence: code CC BY-NC-SA 4.0 (LICENSE). Model weights and output: Arc Research Institute State Model
#                   Non-Commercial License and Acceptable Use Policy (MODEL_LICENSE.md,
#                   MODEL_ACCEPTABLE_USE_POLICY.md). Non-commercial use only. No STATE code is copied here.
# Paper DOI:        10.1016/j.cell.2026.07.052 (Adduri et al., Cell 2026; preprint 10.1101/2025.06.26.661135)
#
# Only calls to the published command-line tool ("state", installed with: uv tool install arc-state); no new
# algorithm. Needs a GPU for training (the default training config sets devices: 1). Pretrained checkpoints
# (for example the SE-600M embedding model the README names) are a separate model download.
# Adapted from the source: (1) the README shell commands are run through subprocess; (2) paths are variables;
# (3) two Hydra overrides were added, both keys read in the repository configs: training.train_seed=42
# (src/state/configs/training/default.yaml; 42 is also the default) and use_wandb=false
# (src/state/configs/config.yaml; the default is true, which would log the run to an outside service).
#
# Author decision (BRA lint S2): QC filtering and doublet removal come before normalization. preprocess_train
# normalizes, applies log1p and selects highly variable genes, so the input h5ad must already hold QC-passed,
# doublet-free raw counts.
# BRA lint S14: report the linear and mean baselines (module linear_pert_baseline) on the same split.

import random
import subprocess

random.seed(42)

RAW = "path/to/raw_data.h5ad"                       # QC-passed raw counts; obs has perturbation and cell type
PREP = "path/to/preprocessed_training_data.h5ad"
TOML = "path/to/fewshot.toml"                       # datasets and splits; see the README example below
OUTPUT_DIR = "path/to/state_runs"                   # the README asks for an absolute path
NAME = "test"
NEW_DATA = "path/to/preprocessed_data.h5ad"         # data for inference, preprocessed the same way
PREDICTIONS = "path/to/output.h5ad"

# README "ST TOML configuration", minimal example (dataset paths are folders of h5ad files):
#   [datasets]
#   replogle = "/data/replogle/"
#   [training]
#   replogle = "train"
#   [zeroshot]
#   "replogle.jurkat" = "test"
#   [fewshot]
#   [fewshot."replogle.k562"]
#   val = ["AARS"]
#   test = ["NUP107"]


def run(cmd):
    """Run one documented command and stop on the first error."""
    print(" ".join(cmd))
    subprocess.run(cmd, check=True)


# ---- 1. preprocess_train: normalize, log1p, select HVGs (stored in .obsm["X_hvg"]) ---------------------------
run(["state", "tx", "preprocess_train",
     "--adata", RAW,
     "--output", PREP,
     "--num_hvgs", "2000"])

# ---- 2. train: Hydra overrides; the TOML defines datasets and the held-out cell types or perturbations --------
run(["state", "tx", "train",
     f"data.kwargs.toml_config_path={TOML}",
     "data.kwargs.embed_key=X_hvg",
     "data.kwargs.pert_col=target_gene",
     "data.kwargs.cell_type_key=cell_type",
     "training.max_steps=40000",
     "training.batch_size=8",
     "training.train_seed=42",
     "use_wandb=false",
     "model=state",
     f"output_dir={OUTPUT_DIR}",
     f"name={NAME}"])

# ---- 3. predict: evaluate the held-out split with cell-eval metrics -------------------------------------------
run(["state", "tx", "predict",
     "--output-dir", f"{OUTPUT_DIR}/{NAME}",
     "--checkpoint", "final.ckpt"])

# ---- 4. infer: predictions for new data --------------------------------------------------------------------
run(["state", "tx", "infer",
     "--model-dir", f"{OUTPUT_DIR}/{NAME}",
     "--checkpoint", f"{OUTPUT_DIR}/{NAME}/checkpoints/final.ckpt",
     "--adata", NEW_DATA,
     "--pert-col", "gene",
     "--embed-key", "X_hvg",
     "--output", PREDICTIONS])

print("Next: score the linear and mean baseline on the same held-out split and report both next to STATE.")
