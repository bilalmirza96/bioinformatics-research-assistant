# scVI (Single-Cell Variational Inference)

BRA pointer module (code in pack skill scvi-tools)

Stage: S05 Batch Correction, Atlas Integration & Query-to-Reference Mapping. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Unsupervised deep generative integration of raw counts across batches, studies and protocols; returns a
batch-corrected latent space and a model reusable for scANVI and scArches.

Question types: atlas_mapping.

Natural next steps (extensions, not answers): `scanvi`, `scib_metrics`, `scarches`, `mrvi`.

## Input contract

- raw_counts
- batch_key

## Output contract

- integrated_latent_space
- scvi_model

## When not to use

- Needs raw counts (never log1p values).
- For two samples of one chemistry a simpler method such as Harmony may be enough; always compare with the PCA
  baseline.

## Author decisions (these win)

- Author decision (module batch brief 2026-12-02; BRA lint S8): scVI-family models take raw counts, passed as
  layer="counts"; never log-normalized values.
- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.

## Evidence

- Method paper: Lopez R, Regier J, Cole MB, et al. Deep generative modeling for single-cell transcriptomics.
  Nature Methods 2018. doi:10.1038/s41592-018-0229-2 (PMID 30504886). Crossref type journal-article, checked
  2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/scvi-tools/ (HTTP 200 on 2026-12-02). Install: `pip install -U scvi-tools`.
- Benchmark (doi:10.1038/s41592-021-01336-8, opened on Crossref 2026-12-02): Luecken et al. 2022 (68 method and
  preprocessing combinations, 13 atlas-level tasks): scANVI, Scanorama, scVI and scGen perform well,
  particularly on complex integration tasks.
- Notes: GPU recommended for training. A second benchmark, Kassab et al. 2026 (preprint,
  doi:10.64898/2026.02.10.705093, Crossref posted-content, opened; one author is an scvi-tools co-author),
  reports that scVI performs best overall among scVI, MrVI and LDVAE and that HVG-only training generally beats
  full-gene training. scvi-tools asks users to cite the library paper as well, doi:10.1038/s41587-021-01206-w
  (opened).

## How to run

The code lives in the pack skill `scvi-tools`. Invoke that skill; this page adds only the metadata BRA needs to
suggest the method. Read `references/models-scrna-seq.md` and `references/workflows.md` for scVI. Raw counts in
`layer="counts"`; `scvi.settings.seed = 42`. A GPU is recommended. Design records a reason for every setting
(D9).

## How to cite

Lopez R, Regier J, Cole MB, et al. Nature Methods 2018;15(12):1053-1058. doi:10.1038/s41592-018-0229-2
