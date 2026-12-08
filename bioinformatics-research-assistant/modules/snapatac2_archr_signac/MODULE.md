# SnapATAC2 / ArchR / Signac + AMULET

BRA pointer module (code in pack skill bio-single-cell-scatac-analysis)

Stage: S13 Single-Cell Multi-Omics (ATAC, CITE-seq, TCR/BCR, Long-Read). Ecosystem: Hybrid. Evidence level: peer_reviewed.

## What it answers

Runs scATAC-seq from fragments to QC, embedding, clusters and peaks (SnapATAC2 in Python; ArchR or Signac in R),
with AMULET for ATAC doublets; use for chromatin-accessibility cell states and as input to RNA + ATAC
integration.

Tools under this id:

- SnapATAC2 (Python/Rust): fragments to QC, spectral embedding, clustering and peaks; scales to large data.
- ArchR (R): full scATAC toolkit on Arrow files.
- Signac (R): scATAC analysis inside Seurat.
- AMULET: doublet detection for scATAC from loci with more than two overlapping fragments.

Question types: multiomic_regulation.

Natural next steps (extensions): `multivi_peakvi`, `scenic_plus`, `glue_diagonal`, `celloracle`.

## Input contract

- Fragment files per sample (or BAM), genome annotation.
- Doublets called with an ATAC-aware method (AMULET) rather than an RNA-only caller.

## Output contract

- Cell-by-peak or tile matrix, embedding, clusters, peaks, gene activity, ATAC doublet calls.

## When not to use

- Do not use RNA-only doublet callers alone on scATAC; AMULET catches homotypic doublets via >2 fragments per
  diploid locus.

## Evidence

- Method paper: Zhang K, et al. A fast, scalable and versatile tool for analysis of single-cell omics data.
  Nature Methods 2024. doi:10.1038/s41592-023-02139-9 (PMID 38191932). Crossref type journal-article, checked
  2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/snapatac2/ (HTTP 200 on 2026-12-02). Install: `pip install snapatac2`.
- Independent benchmark: doi:10.1186/s13059-024-03356-x. Luo et al., Genome Biol 2024: 8 feature-engineering
  pipelines from 5 methods; feature aggregation, SnapATAC and SnapATAC2 outperform LSI-based methods, and
  SnapATAC2 and ArchR scale best on large data (abstract).
- Notes: Combined id (four tools). paper is SnapATAC2. ArchR: doi:10.1038/s41588-021-00790-6 (Nat Genet 2021,
  PMID 33633365), https://github.com/GreenleafLab/ArchR. Signac: doi:10.1038/s41592-021-01282-5 (Nat Methods
  2021, PMID 34725479), https://cran.r-project.org/package=Signac. AMULET: doi:10.1186/s13059-021-02469-x
  (Genome Biol 2021, PMID 34465366), https://github.com/UcarLab/AMULET. All four DOIs are Crossref
  journal-article, opened 2026-12-02. Install command taken from the PyPI page; the SnapATAC2 install page was
  not opened.

## How to run

The code lives in the pack skill `bio-single-cell-scatac-analysis`. Invoke that skill; this page adds only the
metadata BRA needs to suggest the method. Design records a reason for every setting (D9). CPU is enough.

## How to cite

Zhang K, et al. Nat Methods 2024. doi:10.1038/s41592-023-02139-9 (SnapATAC2). Granja JM, et al. Nat Genet 2021.
doi:10.1038/s41588-021-00790-6 (ArchR). Stuart T, et al. Nat Methods 2021. doi:10.1038/s41592-021-01282-5
(Signac). Thibodeau A, et al. Genome Biol 2021. doi:10.1186/s13059-021-02469-x (AMULET).
