# Cell2Sentence-Scale (C2S-Scale 27B)

BRA module (own; code from https://github.com/vandijklab/cell2sentence)

Stage: S06 Cell Type Annotation & Foundation Model Representations. Ecosystem: Python. Evidence level: preprint.

## What it answers

Cell2Sentence turns each cell into a 'cell sentence': gene names ordered by falling expression. A language model
then reads it. The package gives cell embeddings, cell-type prediction, cell generation and text tasks. C2S-Scale is
the newer model family, up to 27 billion parameters.

Use it as an exploratory embedding or draft annotation. A foundation-model result is never reported alone.
`example.py` scores the model embedding and an HVG+PCA baseline on the same cells with the same classifier
(k-nearest neighbours, 5 folds split by donor) and prints both. If the model does not beat the baseline, the report
says so and uses the baseline.

Question types: cell_state_discovery, atlas_mapping, perturbation_response.

Natural next steps (extensions): `scib_metrics`, `scvi`, `pca`, `celltypist`, `popv`.

## Input contract

- One `.h5ad` after QC and doublet removal, raw counts in `.X`, gene names in `var_names`.
- The example normalizes and applies log10(1+x) as tutorial 0 asks; natural-log data is not what the model expects.
- `obs` columns for a reference label, the donor and the sample (used to score the embeddings).

## Output contract

- Cell embeddings (`obsm['c2s_cell_embeddings']`).
- Macro-F1 of the model embedding and of the HVG+PCA baseline, side by side.
- Predicted cell types and text answers are possible with other functions of the package; they are drafts.

## When not to use

- Needs a GPU and a model download from Hugging Face; the 27B Gemma-2 checkpoint needs multi-GPU memory.
- Input must be normalized and log10(1+x) transformed as in tutorial 0, not natural-log data.
- Embeddings and predicted labels need a simple-baseline comparison on the same cells before any claim (BRA lint
  S13).
- Perturbation or drug predictions from the model are hypotheses; they need experimental validation.

## Author decisions (these win)

- BRA lint S13 (methods review 2026-11-29, restated in the build brief 2026-12-02): foundation-model embeddings are
  compared with a simple baseline (HVG+PCA, Harmony or scVI) on the same cells with the same downstream classifier;
  both results are reported.
- BRA rule S2 (research protocol minimum): QC filtering and doublet calls come before any normalization.
- Between-condition differential expression on the resulting labels or embeddings uses pseudobulk or donor-level
  mixed models (L029, BRA lint S9), never cells as replicates.

## Evidence

- Method paper (preprint): Rizvi SA, Levine D, Patel A, et al. Scaling Large Language Models for Next-Generation
  Single-Cell Analysis. bioRxiv 2025. doi:10.1101/2025.04.14.648850 (PMID 41279114). Crossref type posted-content,
  checked 2026-12-02 by `tools/verify_evidence.py`. The bioRxiv API lists four versions and no journal version on
  2026-12-02.
- Package: https://github.com/vandijklab/cell2sentence (HTTP 200 on 2026-12-02).
- Independent benchmark: none recorded (`benchmark.doi` is empty).

## How to run

`example.py`: baseline first, then tutorial 0 normalization, `cs.CSData.adata_to_arrow`,
`cs.CSData.csdata_from_arrow`, `cs.CSModel` and `embed_cells` as tutorial 2 shows. The example was parsed and linted
(`bra_gate.py lint`: 0 hard findings) but not run on the build machine.

Needs a GPU and a model download from Hugging Face. The example uses the C2S-Pythia-410M cell-type-prediction model,
the one the embedding tutorial uses. The C2S-Scale Gemma-2 2B and 27B checkpoints are loaded as their model cards
show; the 27B model needs multi-GPU memory and is not in the example.

Code source: https://github.com/vandijklab/cell2sentence (tutorials 0 and 2, README), retrieved 2026-12-02. Licence:
the repository LICENSE and README say Apache-2.0; the package `setup.cfg` (and PyPI) says 'BY-NC-ND'. The two
disagree; settle this before any redistribution. Model weights on Hugging Face are CC-BY-4.0. The README also
carries a patent notice (Yale; CellType Inc.).

## How to cite

Rizvi SA, et al. bioRxiv 2025. doi:10.1101/2025.04.14.648850 (preprint)
