# Shifted Logarithm (log1p CP10k / scran pooling)

BRA pointer module (code in pack skill scanpy)

Stage: S03 Normalization, Variance Stabilization & Feature Selection. Ecosystem: Hybrid. Evidence level: peer_reviewed.

## What it answers

Shifted logarithm: divide counts by a size factor (library size, or scran pooling when library sizes vary
widely), then log1p; the default input for PCA, kNN graphs and clustering.

Question types: any (supporting step).

Natural next steps (extensions, not answers): `seurat_v3_hvg`, `pca`, `tricycle`.

## Tools in this module

- **log1p of size-factor-scaled counts (scanpy)**: `sc.pp.normalize_total` then `sc.pp.log1p`. No method paper
  of its own; the scanpy paper is recorded.
- **scran pooling size factors (R)**: for data whose library sizes vary widely. Paper: Lun, Bach & Marioni,
  Genome Biology 2016, doi:10.1186/s13059-016-0947-7. Package:
  https://bioconductor.org/packages/release/bioc/html/scran.html.

## Input contract

- raw_counts

## Output contract

- log1p_matrix

## When not to use

- NEVER pass log1p values into raw-count models (scVI, MrVI, DESeq2, edgeR, CellBender).

## Author decisions (these win)

- Author decision (research-protocol.md; restated in the module batch brief 2026-12-02; BRA lint S2): QC
  filtering runs before normalization.
- Author decision (module batch brief 2026-12-02; BRA lint S8): scVI-family models take raw counts, passed as
  layer="counts"; never log-normalized values.

## Evidence

- Method paper: Wolf FA, Angerer P, Theis FJ. SCANPY: large-scale single-cell gene expression data analysis.
  Genome Biology 2018. doi:10.1186/s13059-017-1382-0 (PMID 29409532). Crossref type journal-article, checked
  2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/scanpy/ (HTTP 200 on 2026-12-02). Install: `pip install 'scanpy[leiden]'`.
- Benchmark (doi:10.1038/s41592-023-01814-1, opened on Crossref 2026-12-02): Ahlmann-Eltze & Huber 2023: in
  benchmarks on simulated and real data, the logarithm with a pseudo-count followed by PCA performed as well as
  or better than the more sophisticated transformations.
- Notes: Combined id. Tool 1: scanpy normalize_total plus log1p; no method paper of its own, so paper is the
  scanpy paper the package asks users to cite. Tool 2: scran pooling size factors; paper
  doi:10.1186/s13059-016-0947-7 (Lun, Bach & Marioni, Genome Biology 2016, PMID 27122128; Crossref
  journal-article, opened 2026-12-02); package https://bioconductor.org/packages/release/bioc/html/scran.html
  (HTTP 200 on 2026-12-02).

## How to run

The code lives in the pack skill `scanpy`. Invoke that skill; this page adds only the metadata BRA needs to
suggest the method. Read its preprocessing workflow (`references/standard_workflow.md`): `sc.pp.normalize_total`
then `sc.pp.log1p`, after QC, with the raw counts kept in `layers["counts"]`. Design records a reason for every
setting (D9).

## How to cite

Wolf FA, Angerer P, Theis FJ. Genome Biology 2018;19(1):15. doi:10.1186/s13059-017-1382-0
