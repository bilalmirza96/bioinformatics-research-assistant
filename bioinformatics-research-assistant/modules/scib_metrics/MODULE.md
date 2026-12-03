# scib-metrics (GPU-accelerated)

BRA module (own; code from https://scib-metrics.readthedocs.io/en/stable/notebooks/lung_example.html)

Stage: S05 Batch Correction, Atlas Integration & Query-to-Reference Mapping. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Scores every integration embedding for batch removal and biological conservation (scIB metrics, JAX-accelerated)
against the unintegrated PCA baseline; run it on each integration before choosing one.

Question types: atlas_mapping.

Natural next steps (extensions, not answers): `leiden`.

## Input contract

- integrated_latent_space
- batch_key
- cell_type_labels

## Output contract

- batch_bio_scorecard

## When not to use

- Needs cell-type labels (at least coarse) for the biological conservation metrics.
- Values from scib-metrics should not be compared with values from the original scIB package (scib-metrics
  README).
- Scores embeddings only; graph-output integration methods are not covered by the tutorial workflow.

## Author decisions (these win)

- Author decision (module batch brief 2026-12-02; BRA lint S8): scVI-family models take raw counts, passed as
  layer="counts"; never log-normalized values.
- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.
- Author decision (research-protocol.md; restated in the module batch brief 2026-12-02; BRA lint S2): QC
  filtering runs before normalization.

## Evidence

- Method paper: Luecken MD, Büttner M, Chaichoompu K, et al. Benchmarking atlas-level data integration in
  single-cell genomics. Nature Methods 2022 (online 2021). doi:10.1038/s41592-021-01336-8 (PMID 34949812).
  Crossref type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/scib-metrics/ (HTTP 200 on 2026-12-02). Install: `pip install scib-metrics`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's citation is a lead only:
  Luecken et al. Nat Methods 2022;19(1):41-50 (doi:10.1038/s41592-021-01336-8); Kassab et al. bioRxiv
  2026.02.10.705093.
- Notes: The scib-metrics package has no paper of its own. Its README asks users to cite the software release
  (Zenodo, doi:10.5281/zenodo.18504367; a DataCite DOI, not opened on Crossref) and the scIB paper recorded here
  (Luecken et al.; Crossref dates it 2021-12-23 online, issue Nat Methods 19(1):41-50, 2022). benchmark is left
  empty because the paper is itself the benchmark that defines the metrics. Notebook source:
  https://github.com/YosefLab/scib-metrics/blob/main/docs/notebooks/lung_example.ipynb. README: Python 3.12 or
  newer; GPU optional, through a separately installed JAX build. Example parsed with Python but not run
  (version_tested empty).

## How to run

`example.py` in this folder: the unintegrated PCA baseline, one scVI embedding (raw counts, `layer="counts"`),
then `Benchmarker(...).benchmark()` and `get_results(min_max_scale=False)`. Seed: `scvi.settings.seed = 42`.
Parsed with Python and linted (0 hard, 0 warnings) but not run. The README asks for Python 3.12 or newer. GPU
optional: the metrics use JAX, and a GPU build of JAX is installed separately. No model download.

Code source: https://scib-metrics.readthedocs.io/en/stable/notebooks/lung_example.html, retrieved 2026-12-02.
Upstream licence: BSD-3-Clause (scib-metrics LICENSE). Design records a reason for every setting (D9).

## How to cite

Luecken MD, Büttner M, Chaichoompu K, et al. Nature Methods 2022;19(1):41-50. doi:10.1038/s41592-021-01336-8
