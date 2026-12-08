# BANKSY / STAGATE / GraphST

BRA pointer module (code in pack skill bio-spatial-transcriptomics-spatial-domains)

Stage: S14 Spatial Transcriptomics & Cross-Modal Tissue Architecture. Ecosystem: Hybrid. Evidence level: peer_reviewed.

## What it answers

Finds spatial domains by clustering each cell or spot together with its neighbourhood: BANKSY
(neighbour-augmented features, R or Python), STAGATE and GraphST (graph neural networks). Use to map tissue
regions.

Tools under this id:

- BANKSY (R, Bioconductor; also Python): adds neighbourhood-averaged expression to each cell's own expression,
  then clusters. Scales to millions of cells.
- STAGATE (Python): graph attention autoencoder on the spatial graph.
- GraphST (Python): graph self-supervised contrastive learning for domains, integration and deconvolution.

Question types: spatial_niche.

Natural next steps (extensions): `squidpy`, `nichecompass_threads`, `cell2location`, `commot`.

## Input contract

- Normalized expression with spatial coordinates (QC first, then normalization).
- One sample, or several samples with a sample key.

## Output contract

- A spatial domain label per cell or spot.

## When not to use

- Always verify spatial domains against H&E histopathology; avoid over-smoothing sharp tumor-stroma boundaries.

## Author decisions (these win)

- Author decision (research-protocol.md; BRA lint S2): QC filtering runs before normalization.

## Evidence

- Method paper: Singhal V, et al. BANKSY unifies cell typing and tissue domain segmentation for scalable spatial
  omics data analysis. Nature Genetics 2024. doi:10.1038/s41588-024-01664-3 (PMID 38413725). Crossref type
  journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://bioconductor.org/packages/release/bioc/html/Banksy.html (HTTP 200 on 2026-12-02). Install:
  `BiocManager::install("Banksy")`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's own citation, kept as a lead
  only: Singhal et al. Nat Genet 2024 (BANKSY); Dong & Zhang Nat Commun 2022.
- Notes: Combined id (three tools). paper is BANKSY. STAGATE: doi:10.1038/s41467-022-29439-6 (Dong & Zhang, Nat
  Commun 2022, PMID 35365632), https://github.com/zhanglabtools/STAGATE. GraphST: doi:10.1038/s41467-023-36796-3
  (Long et al., Nat Commun 2023, PMID 36859400), https://github.com/JinmiaoChenLab/GraphST. All three DOIs are
  Crossref journal-article, opened 2026-12-02. STAGATE and GraphST need a GPU for large data. Lead only, not
  recorded as a benchmark: Yuan et al., Nat Methods 2024, doi:10.1038/s41592-024-02215-8 (13 spatial clustering
  methods, 34 slices); its abstract names no winner and it was not checked which of the three tools it includes.

## How to run

The code lives in the pack skill `bio-spatial-transcriptomics-spatial-domains`. Invoke that skill; this page
adds only the metadata BRA needs to suggest the method. Design records a reason for every setting (D9). BANKSY
runs on CPU. STAGATE and GraphST want a GPU for large data. Check domains against the histology image.

## How to cite

Singhal V, et al. Nat Genet 2024. doi:10.1038/s41588-024-01664-3 (BANKSY). Dong K, Zhang S. Nat Commun 2022.
doi:10.1038/s41467-022-29439-6 (STAGATE). Long Y, et al. Nat Commun 2023. doi:10.1038/s41467-023-36796-3
(GraphST).
