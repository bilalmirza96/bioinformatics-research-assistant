# BRA module (own; code from https://github.com/theislab/scRatio)
#
# scRatio: per-cell log density ratio between two conditions from one conditional flow-matching model.
#
# Source URL:       https://github.com/theislab/scRatio  (README.md, "Usage Examples", "1) Standard workflow with
#                   AnnData"; notebooks/pbmc10m/scRatio_pbmc10m.ipynb, cells "General tests" and "Perturbation
#                   effects across donors" for the density-ratio call)
# Retrieved:        2026-12-02
# Upstream licence: stated two ways upstream. The LICENSE file is Apache License 2.0; README.md and pyproject.toml
#                   say MIT. Short documented usage only.
# Paper DOI:        10.48550/arXiv.2602.24201 (Antipov et al., arXiv 2026; preprint, registered with DataCite)
#
# Exploratory method. The output is a log density ratio per cell. It is not a donor-level test and has no error
# control, so BRA reports it as description only and checks it against Milo or sccomp (see MODULE.md).
# The model is conditioned on donor as well as condition, and the ratio is computed inside each donor, as the
# upstream notebook does. Needs a GPU in practice (100,000 training steps).
#
# Only calls to the published package; no new algorithm.
# Adapted from the sources:
#   1. Seed 42 (BRA rule): L.seed_everything(42) added, and seed=42 in the data module (the README uses 22).
#   2. Paths and the labels ("Donor1", "IFN-beta", "PBS") are placeholders for the user's data; the notebook loops
#      over 12 donors and 6 cytokines, here one donor and one contrast are shown.
#   3. Plotting and model save/load cells of the notebook are left out.

import lightning as L
import numpy as np
import torch

from scRatio.datamodules import AnnDataDataModule
from scRatio.models import ConditionalFlowMatchingWithScore

L.seed_everything(42)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
batch_size = 512
dim = 50

# ---- Data module (README): a stored low-dimensional representation and two condition columns ---------------------
datamodule = AnnDataDataModule(
    adata_path="./data/pbmc10m.h5ad",
    conditions=["donor", "cytokine"],
    num_features=dim,
    train_batch_size=batch_size,
    val_batch_size=batch_size,
    test_batch_size=batch_size,
    val_split=0,
    test_split=0.1,
    num_workers=5,
    seed=42,
    representation_key="X_pca",
)
datamodule.setup()

cond_dims = datamodule.condition_dims
n_steps = 100_000
sigma = 0
sigma_min = 1e-3

lambda_t = lambda t: torch.sqrt((1 - (1 - sigma_min) * t) ** 2 + sigma * t * (1 - t))
lambda_sp_t = lambda t: (sigma * (1 - 2 * t) - 2 * (1 - sigma_min) * (1 - (1 - sigma_min) * t)) / 2

# ---- Train (README) -------------------------------------------------------------------------------------------
model = ConditionalFlowMatchingWithScore(
    input_dim=dim,
    cond_dims=cond_dims,
    hidden_dims=[1024, 1024, 1024],
    encoder_hidden_dims=[256],
    encoder_out_dim=64,
    lambda_t=lambda_t,
    lambda_sp_t=lambda_sp_t,
    betas=[0, 0],
    lr=1e-4,
    time_feature_dim=32,
    encoder_out_dim_cond=32,
)

trainer = L.Trainer(
    accelerator="gpu" if torch.cuda.is_available() else "cpu",
    devices=1,
    max_steps=n_steps,
    logger=False,
    enable_checkpointing=False,
    enable_progress_bar=True,
    val_check_interval=None,
    limit_val_batches=0,
)
trainer.fit(model, datamodule=datamodule)
model = model.to(device)

# ---- Log density ratio, condition against control inside one donor (notebook) ---------------------------------
x1, cond = datamodule.test_dataset[:]
x1 = x1.float().to(device)
cond = cond.float().to(device)

donor, label, reference = "Donor1", "IFN-beta", "PBS"
condition = np.concatenate(
    [datamodule.encoders[0].transform([[donor]]), datamodule.encoders[1].transform([[label]])], axis=1
)
control = np.concatenate(
    [datamodule.encoders[0].transform([[donor]]), datamodule.encoders[1].transform([[reference]])], axis=1
)
condition = torch.from_numpy(condition).float().expand(cond.shape).to(device)
control = torch.from_numpy(control).float().expand(cond.shape).to(device)

mask = np.all((cond == condition).cpu().numpy(), axis=1) | np.all((cond == control).cpu().numpy(), axis=1)
log_density_ratio = model.estimate_log_density_ratio(
    data_samples=x1[mask], condition=condition[mask], control=control[mask], point=cond[mask]
).reshape(-1)
