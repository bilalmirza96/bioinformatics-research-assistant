# TileDB-SOMA (CELLxGENE Census)

BRA pointer module (code in pack skill cellxgene-census)

Stage: S00 Data Infrastructure, Storage & Out-of-Core Scaling. Ecosystem: Hybrid. Evidence level: peer_reviewed.

## What it answers

TileDB-SOMA stores single-cell collections so that slices can be queried and streamed without loading the whole
matrix. The CZ CELLxGENE Census is the public collection built on it. Use it to pull cells from the Census or to
feed model training from an atlas-scale store.

Question types: any (supporting step).

Natural next steps (extensions): `scarches`, `scvi`, `celltypist`.

## Input contract

- h5ad_or_zarr

## Output contract

- soma_collection

## When not to use

- Overkill for <100k cells.

## Author decisions (these win)

- None specific to this module. Author decisions still win over any pack skill or registry text.

## Evidence

- Method paper: CZI Cell Science Program, et al. CZ CELLxGENE Discover: a single-cell data platform for scalable
  exploration, analysis and modeling of aggregated data. Nucleic Acids Research 2024. doi:10.1093/nar/gkae1142
  (PMID 39607691). Crossref type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/tiledbsoma/ (HTTP 200 on 2026-12-02). Install: `python -m pip install
  tiledbsoma`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's own citation, kept as a lead
  only: CZI CELLxGENE Census; sc-best-practices 2026.
- Notes: Combined id: TileDB-SOMA and the CZ CELLxGENE Census. Paper is the CZ CELLxGENE Discover article
  (Nucleic Acids Research; Crossref record opened), which is the platform paper for the Census; the Census FAQ
  sends users to the CZ CELLxGENE citation guidelines page, which was not opened. TileDB-SOMA itself: no paper
  found in its README (software). Second package: cellxgene-census, https://pypi.org/project/cellxgene-census/
  (HTTP 200), install: pip install -U cellxgene-census (Census installation page). Census code is MIT and Census
  data CC-BY (Census README).

## How to run

The code lives in the pack skill `cellxgene-census` (K-Dense). Invoke that skill; this page adds only the
metadata BRA needs to suggest the method.

## How to cite

CZI Cell Science Program, et al. CZ CELLxGENE Discover: a single-cell data platform for scalable exploration,
analysis and modeling of aggregated data. Nucleic Acids Research 2024. doi:10.1093/nar/gkae1142
