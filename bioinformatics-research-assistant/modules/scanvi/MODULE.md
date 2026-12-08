# scANVI

BRA pointer module (code in pack skill scvi-tools)

Stage: S05 Batch Correction, Atlas Integration & Query-to-Reference Mapping. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Semi-supervised scVI: integrates batches and transfers cell-type labels when some cells carry reliable labels;
raw counts in, latent space and predicted labels out.

Question types: atlas_mapping.

Natural next steps (extensions, not answers): `scib_metrics`, `scarches`, `popv`.

## Input contract

- raw_counts
- batch_key
- partial_cell_labels

## Output contract

- integrated_latent_space
- predicted_cell_types

## When not to use

- Needs raw counts and reliable partial or reference labels; wrong reference labels propagate.

## Author decisions (these win)

- Author decision (module batch brief 2026-12-02; BRA lint S8): scVI-family models take raw counts, passed as
  layer="counts"; never log-normalized values.
- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.

## Evidence

- Method paper: Xu C, Lopez R, Mehlman E, et al. Probabilistic harmonization and annotation of single‐cell
  transcriptomics data with deep generative models. Molecular Systems Biology 2021. doi:10.15252/msb.20209620
  (PMID 33491336). Crossref type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/scvi-tools/ (HTTP 200 on 2026-12-02). Install: `pip install -U scvi-tools`.
- Benchmark (doi:10.1038/s41592-021-01336-8, opened on Crossref 2026-12-02): Luecken et al. 2022 (68 method and
  preprocessing combinations, 13 atlas-level tasks): scANVI, Scanorama, scVI and scGen perform well,
  particularly on complex integration tasks.
- Notes: GPU recommended for training. scvi-tools asks users to cite the library paper as well,
  doi:10.1038/s41587-021-01206-w (opened).

## How to run

The code lives in the pack skill `scvi-tools`. Invoke that skill; this page adds only the metadata BRA needs to
suggest the method. Read `references/models-scrna-seq.md` for scANVI. Raw counts in `layer="counts"`;
`scvi.settings.seed = 42`. A GPU is recommended. Design records a reason for every setting (D9).

## How to cite

Xu C, Lopez R, Mehlman E, et al. Molecular Systems Biology 2021;17(1):MSB20209620. doi:10.15252/msb.20209620
