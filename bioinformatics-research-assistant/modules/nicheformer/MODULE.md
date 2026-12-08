# Nicheformer

BRA module (own; code from https://github.com/theislab/nicheformer)

Stage: S14 Spatial Transcriptomics & Cross-Modal Tissue Architecture. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Transformer foundation model pretrained on dissociated and spatial single-cell data; gives cell embeddings that
carry spatial context, for label or niche transfer. Use as an extra embedding next to a simple baseline.

Nicheformer: transformer pretrained on SpatialCorpus-110M (dissociated and spatial cells, human and mouse).
Cells are tokenized by gene rank with modality, species and technology tokens.

Question types: spatial_niche, atlas_mapping.

Natural next steps (extensions): `banksy_stagate_graphst`, `squidpy`, `scgpt`.

## Input contract

- Raw counts of cells, with the modality, species and assay of the data known.
- The pretrained checkpoint, `model.h5ad` (gene order) and the technology mean vector, downloaded from the
  Mendeley Data link in the README.
- Visium HD: segment or aggregate the 2 um bins first.

## Output contract

- A cell embedding in `obsm["X_niche_embeddings"]`, and a PCA baseline on the same cells for comparison.

## When not to use

- Needs a GPU for practical run times and a download of the pretrained weights, model.h5ad and the technology
  mean vectors (Mendeley Data link in the README).
- Always compare with a simple baseline (HVG+PCA, BANKSY or Squidpy features) on the same tissue (BRA lint S13).
- Zero-shot embeddings are not validated for every tissue or platform; treat predicted niches as hypotheses.
- The repository is research code (version 0.0.1, no PyPI release); pin the commit.

## Author decisions (these win)

- BRA lint S13 (review 2026-11-29): foundation-model embeddings are compared with a simple baseline (HVG+PCA,
  Harmony or scVI) on the same data.
- Author decision 2026-12-02 (brief; scvi-tools docs): the model input is the raw count matrix (the tokenizer
  normalizes internally).
- BRA lint S15 (review 2026-11-29; restated in the 2026-12-02 build brief): spot deconvolution never runs on raw
  2 um Visium HD bins; aggregate bins (8 or 16 um) or segment them into cells first.

## Evidence

- Method paper: Nicheformer: a foundation model for single-cell and spatial omics. Nature Methods 2025 (Crossref
  lists Tejada-Lapuerta first; the registry and README cite Schaar et al.). doi:10.1038/s41592-025-02814-z (PMID
  41168487). Crossref type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://github.com/theislab/nicheformer (HTTP 200 on 2026-12-02). Install: `git clone
  https://github.com/theislab/nicheformer.git && cd nicheformer && pip install -e .`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's own citation, kept as a lead
  only: Schaar et al. Nat Methods 2025 Dec;22(12):2525-2538.
- Notes: Crossref lists Tejada-Lapuerta as first author of the journal version; the registry and the README cite
  Schaar et al. (bioRxiv doi:10.1101/2024.04.15.589472, not opened). The README still cites the preprint.
  Example follows notebooks/experiments/get_embeddings.ipynb; parsed with Python but not run. No independent
  benchmark found.

## How to run

`example.py` in this folder follows the official notebook `notebooks/experiments/get_embeddings.ipynb` and adds
a scanpy PCA baseline. Seed 42 (`pl.seed_everything(42)`). GPU: needed for practical run times. Model download:
needed (pretrained weights; the package is installed from a git clone, not from PyPI). The example was parsed
with Python and passes `bra_gate.py lint`; it was not run. Code source: https://github.com/theislab/nicheformer,
retrieved 2026-12-02. Upstream licence: BSD-3-Clause (LICENSE file; GitHub licence field).

## How to cite

Tejada-Lapuerta A, Schaar AC, et al. Nat Methods 2025. doi:10.1038/s41592-025-02814-z
