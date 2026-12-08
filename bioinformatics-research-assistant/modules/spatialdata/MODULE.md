# SpatialData

BRA pointer module (code in pack skill bio-spatial-transcriptomics-spatial-data-io)

Stage: S00 Data Infrastructure, Storage & Out-of-Core Scaling. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

SpatialData holds the images, shapes, points and annotation tables of a spatial omics experiment in one
Zarr-based object, with shared coordinate systems, across platforms (Visium, Xenium, MERSCOPE and others). It is
the storage step for spatial work.

Question types: any (supporting step).

Natural next steps (extensions): `squidpy`, `cellpose_baysor_bin2cell`.

## Input contract

- spatial_raw_outputs

## Output contract

- spatialdata_zarr

## When not to use

- Pure dissociated scRNA-seq without spatial coordinates.

## Author decisions (these win)

- None specific to this module. Author decisions still win over any pack skill or registry text.

## Evidence

- Method paper: Marconato L, Palla G, Yamauchi KA, et al. SpatialData: an open and universal data framework for
  spatial omics. Nature Methods 2024. doi:10.1038/s41592-024-02212-x (PMID 38509327). Crossref type
  journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/spatialdata/ (HTTP 200 on 2026-12-02). Install: `pip install
  "spatialdata[extra]"`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's own citation, kept as a lead
  only: Marconato et al. Nat Methods 2025; sc-best-practices 2026.
- Notes: Paper is the one the spatialdata README asks users to cite. The README says conda installation is not
  possible at present and to install from pip.

## How to run

The code lives in the pack skill `bio-spatial-transcriptomics-spatial-data-io`. Invoke that skill; this page
adds only the metadata BRA needs to suggest the method.

## How to cite

Marconato L, Palla G, Yamauchi KA, et al. SpatialData: an open and universal data framework for spatial omics.
Nature Methods 2024. doi:10.1038/s41592-024-02212-x
