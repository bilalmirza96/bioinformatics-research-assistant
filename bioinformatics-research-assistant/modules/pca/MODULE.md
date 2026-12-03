# Truncated PCA (on HVGs)

BRA pointer module (code in pack skill scanpy)

Stage: S04 Dimensionality Reduction, Manifold Learning & Clustering. Ecosystem: Hybrid. Evidence level: peer_reviewed.

## What it answers

Linear reduction of the log-normalized variable genes to principal components (the registry suggests 30 to 50)
that feed the kNN graph, Harmony and clustering; also the simple baseline for any learned embedding.

Question types: cell_state_discovery.

Natural next steps (extensions, not answers): `harmony`, `leiden`, `umap_tsne`.

## Input contract

- log1p_matrix
- hvg_gene_set

## Output contract

- pca_embedding

## When not to use

- Sensitive to strong multi-study batch effects if unintegrated.

## Author decisions (these win)

- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.

## Evidence

- Method paper: Wolf FA, Angerer P, Theis FJ. SCANPY: large-scale single-cell gene expression data analysis.
  Genome Biology 2018. doi:10.1186/s13059-017-1382-0 (PMID 29409532). Crossref type journal-article, checked
  2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/scanpy/ (HTTP 200 on 2026-12-02). Install: `pip install 'scanpy[leiden]'`.
- Benchmark (doi:10.1038/s41592-023-01814-1, opened on Crossref 2026-12-02): Ahlmann-Eltze & Huber 2023: the
  logarithm with a pseudo-count followed by PCA performed as well as or better than more sophisticated
  transformations in simulated and real-data benchmarks.
- Notes: PCA has no single-cell method paper; paper is the scanpy paper, the package the pack skill calls. The
  registry's claim that PCA beats zero-shot foundation models (Kedzierska et al. 2025) was not opened here and
  is not repeated in answers.

## How to run

The code lives in the pack skill `scanpy`. Invoke that skill; this page adds only the metadata BRA needs to
suggest the method. Read its workflow pages for `sc.pp.pca` / `sc.tl.pca` on the variable genes. Pass
`random_state=42`. Design records a reason for every setting (D9).

## How to cite

Wolf FA, Angerer P, Theis FJ. Genome Biology 2018;19(1):15. doi:10.1186/s13059-017-1382-0
