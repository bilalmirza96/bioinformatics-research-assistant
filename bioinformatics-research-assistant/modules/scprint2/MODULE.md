# scPRINT-2

BRA module (own; code from https://github.com/cantinilab/scPRINT-2)

Stage: S06 Cell Type Annotation & Foundation Model Representations. Ecosystem: Python. Evidence level: preprint.

## What it answers

scPRINT-2 is a single-cell foundation model pretrained on about 350 million cells from 16 species. In zero-shot mode
it gives cell embeddings, label predictions (cell type, disease, tissue and more), denoised expression and gene
networks.

Use it as an exploratory embedding or draft annotation; the paper is a preprint. A foundation-model result is never
reported alone. `example.py` scores the model embedding and an HVG+PCA baseline on the same cells with the same
classifier (k-nearest neighbours, 5 folds split by donor) and prints both. If the model does not beat the baseline,
the report says so and uses the baseline.

Question types: cell_state_discovery, atlas_mapping.

Natural next steps (extensions): `scib_metrics`, `scvi`, `pca`, `celltypist`, `popv`, `pyscenic`.

## Input contract

- One `.h5ad` after QC and doublet removal, raw counts in `.X`, Ensembl IDs or HUGO symbols in `var_names`.
- The species as an ontology id (for example `NCBITaxon:9606`).
- `obs` columns for a reference label, the donor and the sample (used to score the embeddings).

## Output contract

- Cell embeddings (`obsm['scprint_emb']`) and predicted labels in `obs` of the output file.
- Macro-F1 of the model embedding and of the HVG+PCA baseline, side by side.
- Denoised counts and gene networks with other subcommands (`denoise`, `gninfer`; not in the example).

## When not to use

- Preprint only; no independent benchmark recorded.
- Never deploy zero-shot without comparing against HVG+PCA or scVI on the target cohort (BRA lint S13).
- Needs a lamin.ai (LaminDB) instance set up locally for ontologies, and a checkpoint download from Hugging Face.
- Runs without a GPU but slowly (README); the embed command also runs PCA and UMAP and can need a lot of RAM
  (README).
- GPL-3 code: call it, do not copy it into BRA.

## Author decisions (these win)

- BRA lint S13 (methods review 2026-11-29, restated in the build brief 2026-12-02): foundation-model embeddings are
  compared with a simple baseline (HVG+PCA, Harmony or scVI) on the same cells with the same downstream classifier;
  both results are reported.
- BRA rule S2 (research protocol minimum): QC filtering and doublet calls come before any normalization.
- Between-condition differential expression on the resulting labels or embeddings uses pseudobulk or donor-level
  mixed models (L029, BRA lint S9), never cells as replicates.

## Evidence

- Method paper (preprint): Kalfon J, Peyre G, Cantini L. scPRINT-2: Towards the next-generation of cell foundation
  models and benchmarks. bioRxiv 2025. doi:10.64898/2025.12.11.693702. Crossref type posted-content, checked
  2026-12-02 by `tools/verify_evidence.py`. The bioRxiv API lists three versions and no journal version on
  2026-12-02. No PMID found.
- Package: https://github.com/cantinilab/scPRINT-2 (HTTP 200 on 2026-12-02); `uv pip install scprint2`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's citation is the method preprint
  itself.

## How to run

`example.py`: baseline first, then the documented command `scprint2 embed --adata ... --ckpt_path ... --species ...
--output_filename ...`. The example was parsed and linted (`bra_gate.py lint`: 0 hard findings) but not run on the
build machine.

Needs a local LaminDB instance (`lamin init`, then `scprint2 easy_setup`) and a checkpoint from Hugging Face (`hf
download jkobject/scPRINT small-v2.ckpt`). It runs without a GPU but slowly; a GPU is highly recommended, and the
embed command can need a lot of RAM (README).

Code source: https://github.com/cantinilab/scPRINT-2 (README; `scprint2/cli.py`; `scprint2/tasks/cell_emb.py`),
retrieved 2026-12-02. Upstream licence: GPL-3.0-or-later (repository); the PyPI record says MIT, which disagrees.
The code is called, not copied.

## How to cite

Kalfon J, Peyre G, Cantini L. bioRxiv 2025. doi:10.64898/2025.12.11.693702 (preprint)
