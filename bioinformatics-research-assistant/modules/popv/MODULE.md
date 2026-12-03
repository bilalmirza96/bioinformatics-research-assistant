# PopV (Popular Vote Consensus)

BRA pointer module (code in pack skill bio-machine-learning-atlas-mapping)

Stage: S06 Cell Type Annotation & Foundation Model Representations. Ecosystem: Python. Evidence level:
peer_reviewed.

## What it answers

Transfers labels from an annotated reference by running several classifiers and taking a consensus vote that
respects the Cell Ontology. The agreement score shows which cells have an uncertain label. Use it when an annotation
will carry weight (an atlas, a manuscript) and a matching reference exists.

Question types: cell_state_discovery, atlas_mapping.

Natural next steps (extensions): `celltypist`, `azimuth_singler`, `scanvi`, `infercnv`, `milo`, `sccoda_sccomp`,
`pseudobulk_deseq2_edger`.

## Input contract

- Raw counts for query and reference.
- A reference annotated with Cell Ontology terms that matches the tissue.
- QC and doublet removal already done.

## Output contract

- Consensus label per cell, the label of each method, and an agreement score.

## When not to use

- Heavier compute than single classifiers; requires matching reference ontology.

## Author decisions (these win)

- BRA rule S2 (research protocol minimum): QC filtering and doublet calls come before any normalization.
- Raw counts are kept (layer 'counts'); count models such as scVI read the raw layer (BRA lint S8).
- Between-condition differential expression on the resulting labels or embeddings uses pseudobulk or donor-level
  mixed models (L029, BRA lint S9), never cells as replicates.

## Evidence

- Method paper: Ergen C, Xing G, Xu C, et al. Consensus prediction of cell type labels in single-cell data with
  popV. Nat Genet 2024;56(12):2731-2738. doi:10.1038/s41588-024-01993-3 (PMID 39567746). Crossref type
  journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/popV/ (`pip install popv`; HTTP 200 on 2026-12-02).
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's citation is the method paper
  itself.

## How to run

The code lives in the pack skill `bio-machine-learning-atlas-mapping`. Invoke that skill; this page adds only the
metadata BRA needs to suggest the method. It is heavier than a single classifier (several models are trained); a GPU
helps for the scVI-family members.

## How to cite

Ergen C, et al. Nat Genet 2024;56(12):2731-2738. doi:10.1038/s41588-024-01993-3
