# scFoundation

BRA module (own; code from https://github.com/biomap-research/scFoundation)

Stage: S06 Cell Type Annotation & Foundation Model Representations. Ecosystem: Python. Evidence level:
peer_reviewed.

## What it answers

scFoundation is a pretrained transformer for human single-cell data over a fixed list of 19,264 genes. It returns
cell embeddings, gene-context embeddings and read-depth-enhanced embeddings.

Use it as an exploratory embedding. A foundation-model result is never reported alone. `example.py` scores the model
embedding and an HVG+PCA baseline on the same cells with the same classifier (k-nearest neighbours, 5 folds split by
donor) and prints both. If the model does not beat the baseline, the report says so and uses the baseline.

Question types: cell_state_discovery, atlas_mapping.

Natural next steps (extensions): `scib_metrics`, `scvi`, `pca`, `celltypist`, `popv`.

## Input contract

- One `.h5ad` after QC and doublet removal, raw counts in `.X`, human gene symbols in `var_names` or
  `var['gene_name']`.
- `obs` columns for a reference label, the donor and the sample (used to score the embeddings).

## Output contract

- Cell embeddings as a `.npy` file, one row per cell in input order.
- Macro-F1 of the model embedding and of the HVG+PCA baseline, side by side.

## When not to use

- Human gene symbols only; input is aligned to the model's 19,264-gene list.
- Model weights are a separate download and fall under a separate 'Model License' (README); read it before use.
- GPU strongly advised; the script holds the dense matrix in memory.
- Dataset-sensitive in low-supervision benchmarks (registry lead, CellBench-LS 2026, unchecked); validate against an
  HVG+PCA or scVI baseline (BRA lint S13).

## Author decisions (these win)

- BRA lint S13 (methods review 2026-11-29, restated in the build brief 2026-12-02): foundation-model embeddings are
  compared with a simple baseline (HVG+PCA, Harmony or scVI) on the same cells with the same downstream classifier;
  both results are reported.
- BRA rule S2 (research protocol minimum): QC filtering and doublet calls come before any normalization.
- Between-condition differential expression on the resulting labels or embeddings uses pseudobulk or donor-level
  mixed models (L029, BRA lint S9), never cells as replicates.

## Evidence

- Method paper: Hao M, Gong J, Zeng X, et al. Large-scale foundation model on single-cell transcriptomics. Nat
  Methods 2024;21(8):1481-1491. doi:10.1038/s41592-024-02305-7 (PMID 38844628). Crossref type journal-article,
  checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://github.com/biomap-research/scFoundation (HTTP 200 on 2026-12-02). There is no pip package; the
  repository is cloned.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's lead (CellBench-LS, bioRxiv 2026)
  was not opened.

## How to run

`example.py`: baseline first, then the official script `model/get_embedding.py`, called with the arguments that
`model/README.md` and `model/demo.sh` document. The example was parsed and linted (`bra_gate.py lint`: 0 hard
findings) but not run on the build machine.

Needs a GPU for practical use and a manual download of the model weights (link in `model/README.md`) into
`model/models/`. The weights fall under a separate Model License named in the README; read it before use.

Code source: https://github.com/biomap-research/scFoundation (`model/README.md`, `model/demo.sh`,
`model/get_embedding.py`), retrieved 2026-12-02. Upstream licence: Apache-2.0 for the code.

## How to cite

Hao M, et al. Nat Methods 2024;21(8):1481-1491. doi:10.1038/s41592-024-02305-7
