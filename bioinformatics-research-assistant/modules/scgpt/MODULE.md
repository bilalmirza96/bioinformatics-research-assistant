# scGPT

BRA module (own; code from https://github.com/bowang-lab/scGPT)

Stage: S06 Cell Type Annotation & Foundation Model Representations. Ecosystem: Python. Evidence level:
peer_reviewed.

## What it answers

scGPT is a generative pretrained transformer for single-cell data; the whole-human model was pretrained on 33
million normal human cells. It gives zero-shot cell embeddings and can be fine-tuned for annotation, integration and
other tasks.

Use it when fine-tuning for a specific task is planned, or as an exploratory embedding. A foundation-model result is
never reported alone. `example.py` scores the model embedding and an HVG+PCA baseline on the same cells with the
same classifier (k-nearest neighbours, 5 folds split by donor) and prints both. If the model does not beat the
baseline, the report says so and uses the baseline.

Question types: cell_state_discovery, atlas_mapping.

Natural next steps (extensions): `scib_metrics`, `scvi`, `pca`, `celltypist`, `popv`.

## Input contract

- One `.h5ad` after QC and doublet removal, raw counts in `.X`, gene symbols in a `var` column.
- `obs` columns for a reference label, the donor and the sample (used to score the embeddings).

## Output contract

- Cell embeddings (`obsm['X_scGPT']`).
- Macro-F1 of the model embedding and of the HVG+PCA baseline, side by side.

## When not to use

- Zero-shot embeddings can be outperformed by simpler methods (Kedzierska 2025); always report the baseline (BRA
  lint S13).
- Needs a checkpoint folder downloaded from the links in the README (Google Drive); GPU advised.
- Old pinned dependencies (the tutorial pins torch<=2.2.2 and numpy<2); use a separate environment.
- Gene symbols must match the checkpoint vocabulary; unmatched genes are dropped.

## Author decisions (these win)

- BRA lint S13 (methods review 2026-11-29, restated in the build brief 2026-12-02): foundation-model embeddings are
  compared with a simple baseline (HVG+PCA, Harmony or scVI) on the same cells with the same downstream classifier;
  both results are reported.
- BRA rule S2 (research protocol minimum): QC filtering and doublet calls come before any normalization.
- Between-condition differential expression on the resulting labels or embeddings uses pseudobulk or donor-level
  mixed models (L029, BRA lint S9), never cells as replicates.

## Evidence

- Method paper: Cui H, Wang C, Maan H, et al. scGPT: toward building a foundation model for single-cell multi-omics
  using generative AI. Nat Methods 2024;21(8):1470-1480. doi:10.1038/s41592-024-02201-0 (PMID 38409223). Crossref
  type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://github.com/bowang-lab/scgpt (HTTP 200 on 2026-12-02); `pip install scgpt`.
- Independent benchmark: Kedzierska KZ, et al. Genome Biol 2025;26:101. doi:10.1186/s13059-025-03574-x (opened
  2026-12-02). Zero-shot Geneformer and scGPT embeddings could be outperformed by simpler methods in some cases.

## How to run

`example.py`: baseline first, then `scg.tasks.embed_data` as the zero-shot integration tutorial shows. The example
was parsed and linted (`bra_gate.py lint`: 0 hard findings) but not run on the build machine.

Needs a checkpoint folder downloaded from the README model zoo (Google Drive links); a GPU is advised. The tutorial
pins old dependencies (torch 2.2.2 or earlier, numpy below 2), so use a separate environment.

Code source: https://github.com/bowang-lab/scGPT (`tutorials/zero-shot/Tutorial_ZeroShot_Integration.ipynb`,
README), retrieved 2026-12-02. Upstream licence: MIT.

## How to cite

Cui H, et al. Nat Methods 2024;21(8):1470-1480. doi:10.1038/s41592-024-02201-0
