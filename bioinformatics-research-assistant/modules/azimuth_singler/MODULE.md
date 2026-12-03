# Azimuth / SingleR

BRA pointer module (code in pack skill bio-single-cell-cell-annotation)

Stage: S06 Cell Type Annotation & Foundation Model Representations. Ecosystem: R. Evidence level: peer_reviewed.

## What it answers

Two R tools for reference-based label transfer, kept under one id.

**Azimuth** maps a query dataset onto an annotated Seurat reference atlas and returns predicted labels. Use it when
a matching Azimuth reference exists for the tissue.

**SingleR** labels each cell by correlation with reference expression profiles (bulk or single-cell). Use it when
the reference is a labelled expression matrix and no Seurat reference is built.

Question types: cell_state_discovery, atlas_mapping.

Natural next steps (extensions): `popv`, `celltypist`, `infercnv`, `milo`, `sccoda_sccomp`,
`pseudobulk_deseq2_edger`.

## Input contract

- Query expression data, prepared for each tool as the pack skill shows.
- A reference that matches the tissue, species and, where possible, the disease state.
- QC and doublet removal already done.

## Output contract

- Predicted cell-type label per cell; each tool also reports per-cell scores (see the pack skill).

## When not to use

- Reference mismatch can force unknown malignant/rare cells into nearest normal label without rejection thresholds.

## Author decisions (these win)

- BRA rule S2 (research protocol minimum): QC filtering and doublet calls come before any normalization.
- Between-condition differential expression on the resulting labels or embeddings uses pseudobulk or donor-level
  mixed models (L029, BRA lint S9), never cells as replicates.

## Evidence

- Azimuth paper: Hao Y, Hao S, Andersen-Nissen E, et al. Integrated analysis of multimodal single-cell data. Cell
  2021;184(13):3573-3587.e29. doi:10.1016/j.cell.2021.04.048 (PMID 34062119). Crossref type journal-article, checked
  2026-12-02 by `tools/verify_evidence.py`. This is the paper the Azimuth README cites.
- SingleR paper: Aran D, Looney AP, Liu L, et al. Reference-based analysis of lung single-cell sequencing reveals a
  transitional profibrotic macrophage. Nat Immunol 2019;20(2):163-172. doi:10.1038/s41590-018-0276-y (PMID
  30643263). Crossref type journal-article, opened 2026-12-02. This is the Bioconductor citation.
- Packages: Azimuth https://github.com/satijalab/azimuth (`remotes::install_github('satijalab/azimuth', ref =
  'master')`); SingleR https://bioconductor.org/packages/release/bioc/html/SingleR.html
  (`BiocManager::install("SingleR")`). Both HTTP 200 on 2026-12-02.
- Independent benchmark: Abdelaal T, et al. Genome Biol 2019;20:194. doi:10.1186/s13059-019-1795-z (opened
  2026-12-02). It compared 22 classifiers on 27 datasets, SingleR among them; most performed well, accuracy fell
  with overlapping classes or deep annotation, and a general-purpose SVM was best overall. Azimuth is newer than
  this benchmark and was not in it.

## How to run

The code lives in the pack skill `bio-single-cell-cell-annotation`. Invoke that skill; this page adds only the
metadata BRA needs to suggest the method. Design records a reason for every setting (D9), for example the reference
chosen and any score cut-off.

## How to cite

- Azimuth: Hao Y, et al. Cell 2021;184(13):3573-3587.e29. doi:10.1016/j.cell.2021.04.048
- SingleR: Aran D, et al. Nat Immunol 2019;20(2):163-172. doi:10.1038/s41590-018-0276-y
