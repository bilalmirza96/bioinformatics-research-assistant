# BRA module (own; code from https://github.com/theislab/nicheformer)
#
# Nicheformer: extract cell embeddings from the pretrained model, next to a simple PCA baseline.
#
# Source URL:       https://github.com/theislab/nicheformer
#                   notebooks/experiments/get_embeddings.ipynb ("Extract Embeddings from Pre-trained Nicheformer
#                   Model"); README.md (installation, pretraining weights); data/README.md
# Retrieved:        2026-12-02
# Upstream licence: BSD-3-Clause (repository LICENSE). Short documented usage only.
# Paper DOI:        10.1038/s41592-025-02814-z (Nature Methods 2025)
#
# Only calls to the published packages (nicheformer, pytorch_lightning, torch, anndata, scanpy); no new algorithm.
# Adapted from the notebook:
#   - the authors' cluster paths are replaced by placeholders. The checkpoint, model.h5ad and the technology
#     mean vectors come from the Mendeley Data link in the README; put them in the repository's data folder.
#   - the notebook's demo line that keeps the first 1000 cells (adata = adata[:1000, :]) is left out.
#   - the unused pl.Trainer block is left out; device selection is kept.
#   - a baseline (scanpy log-normalize + PCA, random_state=42) on the same cells is added, because BRA compares
#     every foundation-model embedding with a simple baseline (BRA lint S13). The QC filter comes first (S2).
#   - the notebook loads model.h5ad into a variable called `model` and later reuses that name for the network;
#     here the AnnData is called `reference_adata` and only the network is called `model`.
# Seed: pl.seed_everything(42), as in the notebook.
# GPU: needed for practical run times. Model download: needed (pretrained weights, not on PyPI).
# Input: raw counts of cells (dissociated or spatial at cell resolution). For Visium HD, segment or aggregate
# the 2 um bins into cells first.

import anndata as ad
import numpy as np
import pytorch_lightning as pl
import scanpy as sc
import torch
from torch.utils.data import DataLoader
from tqdm import tqdm

from nicheformer.data import NicheformerDataset
from nicheformer.models import Nicheformer

# ---- Configuration (notebook "Configuration") ---------------------------------------------------------------
config = {
    'data_path': 'path/to/your/data.h5ad',                     # Path to your AnnData file (raw counts in .X)
    'technology_mean_path': 'path/to/technology_mean.npy',     # Path to technology mean file
    'reference_path': 'path/to/model.h5ad',                    # gene-ordering reference object
    'checkpoint_path': 'path/to/nicheformer.ckpt',             # Path to model checkpoint
    'output_path': 'data_with_embeddings.h5ad',                # Where to save the result, it is a new h5ad
    'batch_size': 32,
    'max_seq_len': 1500,
    'aux_tokens': 30,
    'chunk_size': 1000,                                        # to prevent OOM
    'num_workers': 4,
    'embedding_layer': -1,                                     # Which layer to extract embeddings from (-1 for last layer)
    'embedding_name': 'embeddings'                             # Name suffix for the embedding key in adata.obsm
}

# Set random seed for reproducibility
pl.seed_everything(42)

# ---- Load data (notebook "Load Data and Create Dataset") -----------------------------------------------------
reference_adata = ad.read_h5ad(config['reference_path'])
adata = ad.read_h5ad(config['data_path'])
technology_mean = np.load(config['technology_mean_path'])

# ---- Simple baseline on the same cells (added; BRA lint S13) -------------------------------------------------
baseline = adata.copy()
sc.pp.filter_genes(baseline, min_cells=3)                      # QC filter before normalization
baseline.layers["counts"] = baseline.X.copy()
sc.pp.normalize_total(baseline)
sc.pp.log1p(baseline)
sc.pp.pca(baseline, random_state=42)
baseline_pca = baseline.obsm["X_pca"]

# format data properly with the model
adata = ad.concat([reference_adata, adata], join='outer', axis=0)
# dropping the first observation
adata = adata[1:].copy()

# Metadata tokens (notebook): modality dissociated 3, spatial 4; species human 5, mouse 6;
# technology merfish 7, cosmx 8, visium 9, 10x 5' v2 10, 10x 3' v3 11, 10x 3' v2 12, ... (full list in the notebook)
# Change accordingly
adata.obs['modality'] = 4   # spatial
adata.obs['specie'] = 5     # human
adata.obs['assay'] = 8      # cosmx

if 'nicheformer_split' not in adata.obs.columns:
    adata.obs['nicheformer_split'] = 'train'

# Create dataset
dataset = NicheformerDataset(
    adata=adata,
    technology_mean=technology_mean,
    split='train',
    max_seq_len=1500,
    aux_tokens=config.get('aux_tokens', 30),
    chunk_size=config.get('chunk_size', 1000),
    metadata_fields={'obs': ['modality', 'specie', 'assay']}
)

# Create dataloader
dataloader = DataLoader(
    dataset,
    batch_size=config['batch_size'],
    shuffle=False,
    num_workers=config.get('num_workers', 4),
    pin_memory=True
)

# ---- Load the pre-trained model (notebook "Load Model and Set Up Trainer") -----------------------------------
model = Nicheformer.load_from_checkpoint(checkpoint_path=config['checkpoint_path'], strict=False)
model.eval()  # Set to evaluation mode

# ---- Extract embeddings (notebook "Extract Embeddings") ------------------------------------------------------
print("Extracting embeddings...")
embeddings = []
device = model.embeddings.weight.device

with torch.no_grad():
    for batch in tqdm(dataloader):
        # Move batch to device
        batch = {k: v.to(device) if isinstance(v, torch.Tensor) else v
                 for k, v in batch.items()}

        # Get embeddings from the model
        emb = model.get_embeddings(
            batch=batch,
            layer=config.get('embedding_layer', -1)  # Default to last layer
        )
        embeddings.append(emb.cpu().numpy())

# Concatenate all embeddings
embeddings = np.concatenate(embeddings, axis=0)

# ---- Save results (notebook "Save Results") ------------------------------------------------------------------
embedding_key = f"X_niche_{config.get('embedding_name', 'embeddings')}"
adata.obsm[embedding_key] = embeddings
adata.obsm["X_pca_baseline"] = baseline_pca     # same cells, same order: compare both in every downstream task

adata.write_h5ad(config['output_path'])
print(f"Embeddings saved to {config['output_path']} in obsm['{embedding_key}']")
