# Geneformer (v1/v2)

BRA module (own; code from https://huggingface.co/ctheodoris/Geneformer)

Stage: S06 Cell Type Annotation & Foundation Model Representations. Ecosystem: Python. Evidence level:
peer_reviewed.

## What it answers

Geneformer is a transformer pretrained on human single-cell transcriptomes (V1: about 30 million cells; V2: about
104 million). Each cell is given as a rank value encoding of its genes. It gives cell embeddings, fine-tuned cell or
gene classifiers, and in silico perturbation ranks.

Use it when labelled data are scarce and a fine-tuned or network-level question is asked. A foundation-model result
is never reported alone. `example.py` scores the model embedding and an HVG+PCA baseline on the same cells with the
same classifier (k-nearest neighbours, 5 folds split by donor) and prints both. If the model does not beat the
baseline, the report says so and uses the baseline.

Question types: cell_state_discovery, atlas_mapping, perturbation_response.

Natural next steps (extensions): `scib_metrics`, `scvi`, `pca`, `celltypist`, `popv`.

## Input contract

- A folder with `.h5ad` (or `.loom`) files of raw counts, all detected genes, no feature selection.
- Ensembl IDs in `var['ensembl_id']`; total counts per cell in `obs['n_counts']`. Human data only.
- QC and doublet removal already done; `obs` columns for a reference label and the donor.

## Output contract

- Cell embeddings as a table (one column per dimension plus the label columns), also saved as CSV.
- Macro-F1 of the model embedding and of the HVG+PCA baseline, side by side.
- In silico perturbation ranks with the package's `InSilicoPerturber` (not in the example).

## When not to use

- Human data only; genes need Ensembl IDs and cells need total counts (obs 'n_counts').
- GPU needed for practical use (README); model weights come with the Hugging Face repository (git-lfs).
- Pretraining corpus excluded malignant cells and cell lines; the V2 'CLcancer' variant was tuned on cancer cells
  (README).
- Zero-shot embeddings can be outperformed by simpler methods (Kedzierska 2025); always report the baseline (BRA
  lint S13).
- Rank encoding discards absolute count magnitudes.

## Author decisions (these win)

- BRA lint S13 (methods review 2026-11-29, restated in the build brief 2026-12-02): foundation-model embeddings are
  compared with a simple baseline (HVG+PCA, Harmony or scVI) on the same cells with the same downstream classifier;
  both results are reported.
- BRA rule S2 (research protocol minimum): QC filtering and doublet calls come before any normalization.
- Between-condition differential expression on the resulting labels or embeddings uses pseudobulk or donor-level
  mixed models (L029, BRA lint S9), never cells as replicates.

## Evidence

- Method paper: Theodoris CV, Xiao L, Chopra A, et al. Transfer learning enables predictions in network biology.
  Nature 2023;618(7965):616-624. doi:10.1038/s41586-023-06139-9 (PMID 37258680). Crossref type journal-article,
  checked 2026-12-02 by `tools/verify_evidence.py`. The README also cites the V2 paper (Nature Computational
  Science, 2026) and a protocol (Nature Protocols, 2026); those DOIs were not opened.
- Official home and package: https://huggingface.co/ctheodoris/Geneformer (HTTP 200 on 2026-12-02).
- Independent benchmark: Kedzierska KZ, et al. Genome Biol 2025;26:101. doi:10.1186/s13059-025-03574-x (opened
  2026-12-02). Zero-shot Geneformer and scGPT embeddings could be outperformed by simpler methods in some cases.

## How to run

`example.py`: baseline first, then `TranscriptomeTokenizer.tokenize_data` and `EmbExtractor.extract_embs` with the
pretrained model, as the repository examples and the `EmbExtractor` docstring show. The example was parsed and
linted (`bra_gate.py lint`: 0 hard findings) but not run on the build machine.

Needs a GPU (the README says GPU resources are required for efficient use) and the model weights, which come with
the cloned repository through git-lfs. The pretraining corpus left out malignant cells; a cancer-tuned V2 variant is
in the repository.

Code source: https://huggingface.co/ctheodoris/Geneformer (`examples/`, `geneformer/emb_extractor.py`), retrieved
2026-12-02. Upstream licence: Apache-2.0 (model card).

## How to cite

Theodoris CV, et al. Nature 2023;618(7965):616-624. doi:10.1038/s41586-023-06139-9
