# UCE (Universal Cell Embeddings)

BRA module (own; code from https://github.com/snap-stanford/UCE)

Stage: S06 Cell Type Annotation & Foundation Model Representations. Ecosystem: Python. Evidence level:
peer_reviewed.

## What it answers

Universal Cell Embeddings (UCE) embeds any cell without fine-tuning. Genes are placed by their ESM2 protein
embeddings, so datasets and species can share one space.

Use it as an exploratory embedding, above all for cross-species or cross-dataset comparison. A foundation-model
result is never reported alone. `example.py` scores the model embedding and an HVG+PCA baseline on the same cells
with the same classifier (k-nearest neighbours, 5 folds split by donor) and prints both. If the model does not beat
the baseline, the report says so and uses the baseline.

Question types: cell_state_discovery, atlas_mapping.

Natural next steps (extensions): `scib_metrics`, `scvi`, `pca`, `celltypist`, `popv`.

## Input contract

- One `.h5ad` after QC and doublet removal, counts in `.X`, gene names (not Ensembl IDs) in `var_names`.
- The species name.
- `obs` columns for a reference label, the donor and the sample (used to score the embeddings).

## Output contract

- An output AnnData with the embeddings in `obsm['X_uce']`.
- Macro-F1 of the model embedding and of the HVG+PCA baseline, side by side.

## When not to use

- Must pass a baseline comparison against HVG+PCA or scVI on the target cohort (BRA lint S13).
- Needs a GPU: the README sizes batch 25 for the 33-layer model and 100 for the 4-layer model on an 80 GB GPU.
- Model and protein-embedding files are downloaded automatically (4-layer) or from Figshare (33-layer).
- var_names must be gene symbols, not Ensembl IDs; .X must be counts (README).
- Embeddings from the 4-layer and 33-layer models are not compatible with each other (README).

## Author decisions (these win)

- BRA lint S13 (methods review 2026-11-29, restated in the build brief 2026-12-02): foundation-model embeddings are
  compared with a simple baseline (HVG+PCA, Harmony or scVI) on the same cells with the same downstream classifier;
  both results are reported.
- BRA rule S2 (research protocol minimum): QC filtering and doublet calls come before any normalization.
- Between-condition differential expression on the resulting labels or embeddings uses pseudobulk or donor-level
  mixed models (L029, BRA lint S9), never cells as replicates.

## Evidence

- Method paper: Rosen Y, Roohani Y, Agrawal A, et al. Universal cell embedding provides a foundation model for cell
  biology. Nature 2026;656(8126):183-191. doi:10.1038/s41586-026-10689-z (PMID 42420460). Crossref type
  journal-article, checked 2026-12-02 by `tools/verify_evidence.py`. This is the paper the README bibtex cites; the
  preprint was 10.1101/2023.11.28.568918.
- Package: https://github.com/snap-stanford/UCE (HTTP 200 on 2026-12-02). There is no pip package; the repository is
  cloned.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry points to Kedzierska 2025, whose
  abstract names only scGPT and Geneformer.

## How to run

`example.py`: baseline first, then the official script `eval_single_anndata.py` with the arguments the README
documents. The example was parsed and linted (`bra_gate.py lint`: 0 hard findings) but not run on the build machine.

Needs a GPU. The README sizes the batch for an 80 GB GPU (25 for the 33-layer model, 100 for the 4-layer model).
Files for the 4-layer model are downloaded automatically; the 33-layer model of the paper is a Figshare download.
Embeddings of the two models are not compatible.

Code source: https://github.com/snap-stanford/UCE (README, `eval_single_anndata.py`, `evaluate.py`), retrieved
2026-12-02. Upstream licence: MIT.

## How to cite

Rosen Y, et al. Nature 2026;656(8126):183-191. doi:10.1038/s41586-026-10689-z
