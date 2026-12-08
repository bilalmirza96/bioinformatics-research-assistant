# Symphony

BRA pointer module (code in pack skill bio-machine-learning-atlas-mapping)

Stage: S05 Batch Correction, Atlas Integration & Query-to-Reference Mapping. Ecosystem: R. Evidence level: peer_reviewed.

## What it answers

Fast CPU mapping of query cells into a prebuilt Harmony reference embedding, with transfer of the reference
annotations to the query.

Question types: atlas_mapping.

Natural next steps (extensions, not answers): `azimuth_singler`, `milo`.

## Input contract

- log1p_matrix
- harmony_reference

## Output contract

- mapped_query_latent
- predicted_cell_types

## When not to use

- Needs a reference built with Symphony and Harmony; the query is mapped into that fixed linear embedding.
- The registry calls it less flexible than scArches for nonlinear cross-modality shifts; that comparison was not
  checked against a source.

## Author decisions (these win)

- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.

## Evidence

- Method paper: Kang JB, Nathan A, Weinand K, et al. Efficient and precise single-cell reference atlas mapping
  with Symphony. Nature Communications 2021. doi:10.1038/s41467-021-25957-x (PMID 34620862). Crossref type
  journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://cran.r-project.org/package=symphony (HTTP 200 on 2026-12-02). Install:
  `install.packages("symphony")`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's citation is a lead only: Kang
  et al. Nat Commun 2021.
- Notes: A Python port exists, https://pypi.org/project/symphonypy/ (HTTP 200 on 2026-12-02; not otherwise
  checked). No independent benchmark was opened; the registry's citation is the method paper itself.

## How to run

The code lives in the pack skill `bio-machine-learning-atlas-mapping`. Invoke that skill; this page adds only
the metadata BRA needs to suggest the method. It covers Symphony mapping into a Harmony reference. Design
records a reason for every setting (D9).

## How to cite

Kang JB, Nathan A, Weinand K, et al. Nature Communications 2021;12(1):5890. doi:10.1038/s41467-021-25957-x
