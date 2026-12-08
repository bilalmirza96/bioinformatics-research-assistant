# Leiden Community Detection

BRA pointer module (code in pack skill bio-single-cell-clustering)

Stage: S04 Dimensionality Reduction, Manifold Learning & Clustering. Ecosystem: Hybrid. Evidence level: peer_reviewed.

## What it answers

Graph clustering on the kNN graph; the Leiden algorithm guarantees connected communities, which Louvain does
not. Sweep resolutions and check cluster stability.

Question types: cell_state_discovery.

Natural next steps (extensions, not answers): `celltypist`, `azimuth_singler`, `cnmf`, `milo`.

## Input contract

- knn_graph

## Output contract

- cluster_labels

## When not to use

- Never treat clusters as ground-truth biological types without marker/reference validation; avoid Louvain (can
  yield disconnected communities).

## Author decisions (these win)

- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.
- Standing rule (BRA lint S12): no clustering, distances or tests on UMAP or t-SNE coordinates.

## Evidence

- Method paper: Traag VA, Waltman L, van Eck NJ. From Louvain to Leiden: guaranteeing well-connected
  communities. Scientific Reports 2019. doi:10.1038/s41598-019-41695-z (PMID 30914743). Crossref type
  journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/scanpy/ (HTTP 200 on 2026-12-02). Install: `pip install 'scanpy[leiden]'`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's citation is a lead only:
  Heumos et al. Nat Rev Genet 2023; sc-best-practices 2026.
- Notes: scanpy.tl.leiden calls the leidenalg or igraph implementation; the algorithm's own package is
  https://pypi.org/project/leidenalg/ (pip install leidenalg; HTTP 200 on 2026-12-02), whose README asks users
  to cite Traag, Waltman & van Eck 2019. No independent benchmark was opened; the registry's citations are
  leads.

## How to run

The code lives in the pack skill `bio-single-cell-clustering`. Invoke that skill; this page adds only the
metadata BRA needs to suggest the method. It covers Leiden clustering on the kNN graph and resolution choice.
Pass `random_state=42`. Design records a reason for every setting (D9).

## How to cite

Traag VA, Waltman L, van Eck NJ. Scientific Reports 2019;9(1):5233. doi:10.1038/s41598-019-41695-z
