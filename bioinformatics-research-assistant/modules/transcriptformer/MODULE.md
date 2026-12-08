# TranscriptFormer (CZI)

BRA module (own; code from https://github.com/czi-ai/transcriptformer)

Stage: S06 Cell Type Annotation & Foundation Model Representations. Ecosystem: Python. Evidence level:
peer_reviewed.

## What it answers

TranscriptFormer (Chan Zuckerberg Initiative) is a family of generative models trained on up to 112 million cells
from 12 species. It returns cell embeddings and contextual gene embeddings from raw counts, and supports species
outside its training set through protein embeddings.

Use it as an exploratory embedding, above all for cross-species work. A foundation-model result is never reported
alone. `example.py` scores the model embedding and an HVG+PCA baseline on the same cells with the same classifier
(k-nearest neighbours, 5 folds split by donor) and prints both. If the model does not beat the baseline, the report
says so and uses the baseline.

Question types: cell_state_discovery, atlas_mapping.

Natural next steps (extensions): `scib_metrics`, `scvi`, `pca`, `celltypist`, `popv`.

## Input contract

- One `.h5ad` after QC and doublet removal, raw counts in `.X` (or `.raw.X`), Ensembl IDs in `var['ensembl_id']`.
- No normalization: the model does its own transformations and clips counts at 30 by default.
- `obs` columns for a reference label, the donor and the sample (used to score the embeddings).

## Output contract

- `embeddings.h5ad` with cell embeddings in `obsm['embeddings']` and the cell metadata kept in `obs`.
- Macro-F1 of the model embedding and of the HVG+PCA baseline, side by side.

## When not to use

- Needs a GPU (A100 40 GB recommended; 16 GB works with batch size 1 to 4) and a weights download from AWS S3
  (README).
- Needs Python 3.11 or later and PyTorch 2.5.1 or earlier (README); use a separate environment.
- Genes need Ensembl IDs in var['ensembl_id']; input is raw counts, clipped at 30 by default.
- Always validate zero-shot embeddings against a simple baseline on the same cells (BRA lint S13).

## Author decisions (these win)

- BRA lint S13 (methods review 2026-11-29, restated in the build brief 2026-12-02): foundation-model embeddings are
  compared with a simple baseline (HVG+PCA, Harmony or scVI) on the same cells with the same downstream classifier;
  both results are reported.
- BRA rule S2 (research protocol minimum): QC filtering and doublet calls come before any normalization.
- Between-condition differential expression on the resulting labels or embeddings uses pseudobulk or donor-level
  mixed models (L029, BRA lint S9), never cells as replicates.

## Evidence

- Method paper: Pearce JD, Simmonds SE, Mahmoudabadi G, et al. TranscriptFormer: A generative cell atlas across 1.5
  billion years of evolution. Science 2026;393(6806):aec8514. doi:10.1126/science.aec8514 (PMID 42096520). Crossref
  type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`. The bioRxiv API names it as the published
  version of preprint 10.1101/2025.04.25.650731, which the README still cites.
- Package: https://github.com/czi-ai/transcriptformer (HTTP 200 on 2026-12-02); `uv pip install transcriptformer`.
- Independent benchmark: none recorded (`benchmark.doi` is empty).

## How to run

`example.py`: baseline first, then `transcriptformer download tf-sapiens` and `transcriptformer inference ...` as
the README shows. The example was parsed and linted (`bra_gate.py lint`: 0 hard findings) but not run on the build
machine.

Needs a GPU (A100 40 GB recommended; 16 GB works with batch size 1 to 4), Python 3.11 or later, PyTorch 2.5.1 or
earlier, and a weights download from AWS S3.

Code source: https://github.com/czi-ai/transcriptformer (README), retrieved 2026-12-02. Upstream licence: MIT.

## How to cite

Pearce JD, et al. Science 2026;393(6806):aec8514. doi:10.1126/science.aec8514
