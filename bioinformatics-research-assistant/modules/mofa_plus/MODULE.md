# MOFA+ / MuData (muon)

BRA pointer module (code in pack skill bio-multi-omics-integration-mofa-integration)

Stage: S13 Single-Cell Multi-Omics (ATAC, CITE-seq, TCR/BCR, Long-Read). Ecosystem: Hybrid. Evidence level: peer_reviewed.

## What it answers

Finds latent factors shared across or specific to modalities and sample groups and reports the variance each
factor explains; use for an interpretable first look at multi-omic variation.

Tools under this id:

- MOFA+ (`mofapy2` in Python, `MOFA2` in R): Bayesian group factor analysis across modalities and sample groups.
- muon / MuData: the scverse container and toolkit for multimodal data; it wraps MOFA+ (`mu.tl.mofa`).

Question types: multiomic_regulation.

Natural next steps (extensions): `decoupler`, `multivi_peakvi`, `totalvi`.

## Input contract

- Multimodal data in MuData (or one matrix per modality), normalized per modality as the MOFA+ documentation
  asks.
- Optional sample-group labels.

## Output contract

- Factors, weights per feature, and variance explained per factor, modality and group.

## When not to use

- Linear factor model; less expressive for highly nonlinear cross-batch manifolds than MultiVI.

## Evidence

- Method paper: Argelaguet R, et al. MOFA+: a statistical framework for comprehensive integration of multi-modal
  single-cell data. Genome Biology 2020. doi:10.1186/s13059-020-02015-1 (PMID 32393329). Crossref type
  journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/mofapy2/ (HTTP 200 on 2026-12-02). Install: `pip install mofapy2`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's own citation, kept as a lead
  only: Argelaguet et al. Genome Biol 2020; Bredikhin et al. Genome Biol 2022.
- Notes: Combined id (two tools). paper is MOFA+. muon / MuData: doi:10.1186/s13059-021-02577-8 (Bredikhin et
  al., Genome Biology 2022, PMID 35105358; Crossref journal-article, opened 2026-12-02), package
  https://pypi.org/project/muon/ (pip install muon). R users: Bioconductor MOFA2. Lead only, not recorded as a
  benchmark: Liu et al., Nat Methods 2025, doi:10.1038/s41592-025-02856-3; its abstract names no ranking.

## How to run

The code lives in the pack skill `bio-multi-omics-integration-mofa-integration`. Invoke that skill; this page
adds only the metadata BRA needs to suggest the method. Design records a reason for every setting (D9). CPU is
enough for moderate data; mofapy2 can use a GPU.

## How to cite

Argelaguet R, et al. Genome Biol 2020. doi:10.1186/s13059-020-02015-1 (MOFA+). Bredikhin D, et al. Genome Biol
2022. doi:10.1186/s13059-021-02577-8 (muon).
