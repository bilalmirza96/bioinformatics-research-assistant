# PHATE

BRA pointer module (code in pack skill bio-data-visualization-dimensionality-reduction-plots)

Stage: S04 Dimensionality Reduction, Manifold Learning & Clustering. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Low-dimensional embedding built from diffusion potential distances; shows continuous progressions and branches
as well as clusters. For visualization and hypothesis generation, not for inference.

Question types: cell_state_discovery, trajectory_fate.

Natural next steps (extensions, not answers): `palantir_cytotrace2`, `slingshot_paga`, `cellrank2`.

## Input contract

- pca_embedding

## Output contract

- 2d_trajectory_visualization

## When not to use

- Not ideal for discrete, disconnected immune/stromal compartments.

## Author decisions (these win)

- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.
- Standing rule (BRA lint S12): no clustering, distances or tests on UMAP or t-SNE coordinates.

## Evidence

- Method paper: Moon KR, van Dijk D, Wang Z, et al. Visualizing structure and transitions in high-dimensional
  biological data. Nature Biotechnology 2019. doi:10.1038/s41587-019-0336-3 (PMID 31796933). Crossref type
  journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/phate/ (HTTP 200 on 2026-12-02). Install: `pip install --user phate`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's citation is a lead only: Open
  Problems Dimensionality Reduction.
- Notes: PubMed lists an erratum to the paper, doi:10.1038/s41587-019-0395-5 (not opened). Install line from the
  PHATE GitHub README (KrishnaswamyLab/PHATE). No independent benchmark was opened; the registry's citation
  (Open Problems) is a lead.

## How to run

The code lives in the pack skill `bio-data-visualization-dimensionality-reduction-plots`. Invoke that skill;
this page adds only the metadata BRA needs to suggest the method. Its SKILL.md and usage guide cover PHATE next
to UMAP and t-SNE. Use the embedding for display, not for tests. Design records a reason for every setting (D9).

## How to cite

Moon KR, van Dijk D, Wang Z, et al. Nature Biotechnology 2019;37(12):1482-1492. doi:10.1038/s41587-019-0336-3
