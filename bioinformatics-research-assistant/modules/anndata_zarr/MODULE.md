# AnnData / Zarr

BRA pointer module (code in pack skill anndata)

Stage: S00 Data Infrastructure, Storage & Out-of-Core Scaling. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

AnnData is the scverse container for a count matrix with its cell and gene annotations. Zarr is a chunked
on-disk store that AnnData can write to and read from. Use backed or Zarr storage when the matrix does not fit
in memory. CPU only.

Question types: any (supporting step).

Natural next steps (extensions): `lamindb`, `tiledb_soma`, `rapids_singlecell`, `spatialdata`.

## Input contract

- count_matrix

## Output contract

- h5ad_or_zarr

## When not to use

- Avoid dense in-memory conversion on >100k cells.

## Author decisions (these win)

- None specific to this module. Author decisions still win over any pack skill or registry text.

## Evidence

- Method paper: Virshup I, Rybakov S, Theis FJ, et al. anndata: Access and store annotated data matrices.
  Journal of Open Source Software 2024. doi:10.21105/joss.04371. Crossref type journal-article, checked
  2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/anndata/ (HTTP 200 on 2026-12-02). Install: `pip install anndata`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's own citation, kept as a lead
  only: Heumos et al. Nat Rev Genet 2023; sc-best-practices 2026.
- Notes: Combined id: AnnData and Zarr. Paper is the anndata publication its README asks users to cite (JOSS
  2024; no PMID found on PubMed). Second tool, Zarr: storage library with no paper recorded here; package URL
  https://pypi.org/project/zarr/ (HTTP 200 on 2026-12-02); the K-Dense pack skill zarr-python covers it. The
  anndata README also asks for the scverse paper, doi:10.1038/s41587-023-01733-8 (opened on Crossref).

## How to run

The code lives in the pack skill `anndata` (K-Dense). Invoke that skill; for Zarr internals the K-Dense skill
`zarr-python` also applies. This page adds only the metadata BRA needs to suggest the method.

## How to cite

Virshup I, Rybakov S, Theis FJ, et al. anndata: Access and store annotated data matrices. Journal of Open Source
Software 2024. doi:10.21105/joss.04371
