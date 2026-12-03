# UMAP / t-SNE (Visualization Only)

BRA pointer module (code in pack skill umap-learn)

Stage: S04 Dimensionality Reduction, Manifold Learning & Clustering. Ecosystem: Hybrid. Evidence level: peer_reviewed.

## What it answers

Two-dimensional view of local neighbourhoods for display only; never cluster, measure distances or test on the
2D coordinates.

Question types: cell_state_discovery.

Natural next steps (extensions, not answers): `phate`, `leiden`.

## Tools in this module

- **UMAP (umap-learn)**: McInnes, Healy, Saul & Grossberger, JOSS 2018 (recorded here).
- **t-SNE**: van der Maaten & Hinton, J Mach Learn Res 2008 (no DOI recorded); in scanpy `sc.tl.tsne`, package
  https://pypi.org/project/scanpy/.

## Input contract

- pca_embedding

## Output contract

- 2d_visualization

## When not to use

- NEVER compute distances, pseudotime, or differential statistics on 2D UMAP/t-SNE coordinates.

## Author decisions (these win)

- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.
- Standing rule (BRA lint S12): no clustering, distances or tests on UMAP or t-SNE coordinates.

## Evidence

- Method paper: McInnes L, Healy J, Saul N, et al. UMAP: Uniform Manifold Approximation and Projection. Journal
  of Open Source Software 2018. doi:10.21105/joss.00861 (no PMID). Crossref type journal-article, checked
  2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/umap-learn/ (HTTP 200 on 2026-12-02). Install: `pip install umap-learn`.
- Benchmark (doi:10.1371/journal.pcbi.1011288, opened on Crossref 2026-12-02): Chari & Pachter 2023: reduction
  to two dimensions inevitably distorts high-dimensional single-cell data, and the distortions make such
  embeddings counter-productive for exploratory analysis (a critique, not a ranking of methods).
- Notes: Combined id. Tool 1: UMAP (umap-learn; the README asks users to cite the JOSS paper recorded here; the
  algorithm preprint is arXiv 1802.03426, which has no Crossref record and was not opened; the JOSS paper has no
  PMID). Tool 2: t-SNE (van der Maaten & Hinton, J Mach Learn Res 2008; no DOI found, none recorded); in scanpy
  it is scanpy.tl.tsne, package https://pypi.org/project/scanpy/ (HTTP 200 on 2026-12-02). Crossref lists an
  update notice for the benchmark paper, doi:10.1371/journal.pcbi.1013655 (not opened).

## How to run

The code lives in the pack skill `umap-learn`. Invoke that skill; this page adds only the metadata BRA needs to
suggest the method. It covers UMAP parameters and use; t-SNE in scanpy is in the `scanpy` pack skill. Pass
`random_state=42`. Display only. Design records a reason for every setting (D9).

## How to cite

McInnes L, Healy J, Saul N, et al. Journal of Open Source Software 2018;3(29):861. doi:10.21105/joss.00861
