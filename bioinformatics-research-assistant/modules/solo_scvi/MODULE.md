# SOLO (scvi-tools)

BRA module (own; code from https://github.com/scverse/scvi-tools)

Stage: S02 Quality Control, Ambient RNA Removal & Doublet Detection. Ecosystem: Python. Evidence level:
peer_reviewed.

## What it answers

Solo simulates doublets, encodes them with a trained scVI model and trains a classifier on the latent space; the
doublet score of a cell is the classifier's probability. Use it when scVI is already being trained on the data.
Training uses a GPU when one is available and is slow without one; no pretrained model is downloaded. It is a
doublet step, so in BRA it runs before SoupX or DecontX.

Question types: any (supporting step).

Natural next steps (extensions): `scvi`, `soupx`, `decontx`.

## Input contract

- raw_counts
- scvi_model

## Output contract

- doublet_calls

## When not to use

- Slower than other doublet detectors when doublet detection is the only goal (scvi-tools user guide).
- Train and run Solo one capture (lane) at a time (scvi-tools docstring).
- The scVI model may be set up only with counts and, optionally, a batch key; extra covariates are not supported
  (docstring).
- Run on raw uncorrected counts, before SoupX or DecontX.

## Author decisions (these win)

- Author decision 2026-11-29 (restated 2026-12-02, A2): doublet detection runs before SoupX or DecontX;
  CellBender may run first on the raw droplet matrix. Enforced by BRA lint S16. This overrides the pack order
  and any registry text that calls the order an open conflict.
- Author decision: scVI-family models get raw counts (layer="counts"; BRA lint S8).

## Evidence

- Method paper: Bernstein NJ, Fong NL, Lam I, et al. Solo: Doublet Identification in Single-Cell RNA-Seq via
  Semi-Supervised Deep Learning. Cell Systems 2020. doi:10.1016/j.cels.2020.05.010 (PMID 32592658). Crossref
  type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/scvi-tools/ (HTTP 200 on 2026-12-02). Install: `pip install scvi-tools`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's own citation, kept as a lead
  only: scvi-tools; sc-best-practices 2026.
- Notes: Paper is the Solo paper the scvi-tools class cites (Bernstein et al. 2020). The original implementation
  is https://github.com/calico/solo; this module uses the scvi-tools class. The user guide lists no finished
  tutorial (work in progress), so the example follows the class docstring of scvi.external.SOLO; compiled with
  Python but not run. GPU recommended for training. Benchmark lead not confirmed: Xi and Li 2021
  (doi:10.1016/j.cels.2020.11.008) benchmarked nine detectors, but whether Solo was one of them was not checked
  in the full text, so benchmark.doi stays empty.

## How to run

`example.py` in this folder: `scvi.settings.seed = 42`, scVI set up on raw counts (`layer="counts"`, capture as
batch), then `SOLO.from_scvi_model(vae, restrict_to_batch=...)`, `train()` and `predict()` once per capture, as
the class docstring shows. No ambient removal runs in the script. Compiled with Python but not run.

Code source: https://github.com/scverse/scvi-tools, retrieved 2026-12-02. Upstream licence: BSD 3-Clause
(scvi-tools LICENSE file)

## How to cite

Bernstein NJ, Fong NL, Lam I, et al. Solo: Doublet Identification in Single-Cell RNA-Seq via Semi-Supervised
Deep Learning. Cell Systems 2020. doi:10.1016/j.cels.2020.05.010
