# LaminDB

BRA pointer module (code in pack skill lamindb)

Stage: S00 Data Infrastructure, Storage & Out-of-Core Scaling. Ecosystem: Python. Evidence level: software_only.

## What it answers

LaminDB records datasets as versioned artifacts with their lineage and with metadata checked against ontologies.
Use it when several cohorts or an atlas must stay findable, versioned and consistently labelled. It is
governance, not analysis.

Question types: any (supporting step).

Natural next steps (extensions): `tiledb_soma`.

## Input contract

- h5ad_or_zarr
- metadata_table

## Output contract

- versioned_artifact_registry

## When not to use

- Requires schema discipline; unnecessary for one-off exploratory scripts.

## Author decisions (these win)

- None specific to this module. Author decisions still win over any pack skill or registry text.

## Evidence

- Method paper: none. Evidence level software_only, signed by the build agent on 2026-12-02: Opened the LaminDB
  README (github.com/laminlabs/lamindb, main) and its LICENSE; the README carries no paper citation and the
  repository has no CITATION file. A Crossref bibliographic search for LaminDB returned only the CRAN record of
  the laminr client (10.32614/cran.package.laminr), no article. package.url HTTP 200.
- Package: https://pypi.org/project/lamindb/ (HTTP 200 on 2026-12-02). Install: `pip install lamindb`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's own citation, kept as a lead
  only: sc-best-practices 2026 (integrated in tutorials).
- Notes: Software only: no method paper found on 2026-12-02 (README has no citation; Crossref search found
  none). Licence: Apache-2.0 (repository LICENSE file).

## How to run

The code lives in the pack skill `lamindb` (K-Dense). Invoke that skill; this page adds only the metadata BRA
needs to suggest the method.

## How to cite

No paper. Cite the software: LaminDB, https://pypi.org/project/lamindb/, with the version used.
