# Batch-Aware HVG Selection (seurat_v3 / deviance)

BRA pointer module (code in pack skill scanpy)

Stage: S03 Normalization, Variance Stabilization & Feature Selection. Ecosystem: Hybrid. Evidence level: peer_reviewed.

## What it answers

Selects highly variable genes from raw counts (scanpy flavor seurat_v3, per batch with batch_key) before PCA or
integration, so batch-specific genes do not dominate the latent space.

Question types: any (supporting step).

Natural next steps (extensions, not answers): `pca`, `harmony`, `scvi`.

## Tools in this module

- **seurat_v3 flavor (scanpy)**: `sc.pp.highly_variable_genes(flavor="seurat_v3", batch_key=...)` on raw counts.
  Paper: Stuart et al., Cell 2019 (recorded here).
- **Deviance feature selection (scry, R)**: Townes et al., Genome Biology 2019, doi:10.1186/s13059-019-1861-6.
  Package: https://bioconductor.org/packages/release/bioc/html/scry.html.

## Input contract

- raw_counts

## Output contract

- hvg_gene_set

## When not to use

- Never select HVGs on log-normalized data with seurat_v3 flavor (expects raw counts).

## Author decisions (these win)

- Author decision (research-protocol.md; restated in the module batch brief 2026-12-02; BRA lint S2): QC
  filtering runs before normalization.

## Evidence

- Method paper: Stuart T, Butler A, Hoffman P, et al. Comprehensive Integration of Single-Cell Data. Cell 2019.
  doi:10.1016/j.cell.2019.05.031 (PMID 31178118). Crossref type journal-article, checked 2026-12-02 by
  `tools/verify_evidence.py`.
- Package: https://pypi.org/project/scanpy/ (HTTP 200 on 2026-12-02). Install: `pip install 'scanpy[leiden]'`.
- Benchmark (doi:10.1038/s41592-021-01336-8, opened on Crossref 2026-12-02): Luecken et al. 2022 (68 method and
  preprocessing combinations, 13 atlas-level tasks): highly variable gene selection improves the performance of
  data integration methods.
- Notes: Combined id. Tool 1: scanpy.pp.highly_variable_genes(flavor="seurat_v3", batch_key=...), the
  variance-stabilizing selection of Seurat v3 (Stuart et al. 2019, the paper recorded here). Tool 2: deviance
  feature selection; paper doi:10.1186/s13059-019-1861-6 (Townes et al., Genome Biology 2019; Crossref
  journal-article, opened 2026-12-02; Crossref lists a correction, doi:10.1186/s13059-020-02109-w); package
  scry, https://bioconductor.org/packages/release/bioc/html/scry.html (HTTP 200 on 2026-12-02). The 2,000 to
  5,000 gene range in the registry text was not checked against a source.

## How to run

The code lives in the pack skill `scanpy`. Invoke that skill; this page adds only the metadata BRA needs to
suggest the method. Read its preprocessing workflow (`references/standard_workflow.md`,
`scripts/preprocess.py`): `sc.pp.highly_variable_genes` with `flavor="seurat_v3"`, on raw counts, with
`batch_key` when there are batches. Design records a reason for every setting (D9).

## How to cite

Stuart T, Butler A, Hoffman P, et al. Cell 2019;177(7):1888-1902.e21. doi:10.1016/j.cell.2019.05.031
