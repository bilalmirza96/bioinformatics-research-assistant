# totalVI (scvi-tools)

BRA pointer module (code in pack skill scvi-tools)

Stage: S13 Single-Cell Multi-Omics (ATAC, CITE-seq, TCR/BCR, Long-Read). Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Models CITE-seq RNA and surface-protein counts together, giving a joint latent space and protein values with
antibody background removed; use for batch-aware CITE-seq integration.

totalVI (scvi-tools): joint generative model of RNA counts and protein (ADT) counts.

Question types: multiomic_regulation.

Natural next steps (extensions): `seurat_wnn`, `scarches`, `mofa_plus`.

## Input contract

- Raw RNA counts (`layer="counts"`) and raw ADT counts for the same cells.
- A batch key.

## Output contract

- Joint latent space, denoised protein values (foreground probability), normalized expression, differential
  expression across both modalities.

## When not to use

- Requires paired CITE-seq RNA + ADT raw counts.

## Author decisions (these win)

- Author decision 2026-12-02 (brief; scvi-tools docs): scVI-family models take raw counts (layer="counts").
  Enforced by BRA lint S8.

## Evidence

- Method paper: Gayoso A, et al. Joint probabilistic modeling of single-cell multi-omic data with totalVI.
  Nature Methods 2021. doi:10.1038/s41592-020-01050-x (PMID 33589839). Crossref type journal-article, checked
  2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/scvi-tools/ (HTTP 200 on 2026-12-02). Install: `pip install -U scvi-tools`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's own citation, kept as a lead
  only: Gayoso et al. Nat Methods 2021; Heumos et al. 2023.
- Notes: GPU recommended. Official tutorial: scverse/scvi-tutorials multimodal/totalVI.ipynb. Lead only: Liu et
  al., Nat Methods 2025, doi:10.1038/s41592-025-02856-3; its abstract names no ranking.

## How to run

The code lives in the pack skill `scvi-tools`. Invoke that skill; this page adds only the metadata BRA needs to
suggest the method. Design records a reason for every setting (D9). GPU recommended. Seed with
`scvi.settings.seed = 42`.

## How to cite

Gayoso A, Steier Z, et al. Nat Methods 2021. doi:10.1038/s41592-020-01050-x
