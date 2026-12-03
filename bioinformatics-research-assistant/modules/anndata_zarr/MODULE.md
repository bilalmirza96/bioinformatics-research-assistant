# AnnData / Zarr

BRA pointer module (code in pack skill anndata)

Stage: S00 Data Infrastructure, Storage & Out-of-Core Scaling. Ecosystem: Python. Evidence level: unverified.

## What it answers

Default scverse container for Python single-cell workflows; use Zarr/backed mode for >200k cells.

Question types: any (supporting step).

## Input contract

- count_matrix

## Output contract

- h5ad_or_zarr

## When not to use

- Avoid dense in-memory conversion on >100k cells.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Heumos et al. Nat Rev Genet 2023; sc-best-practices 2026.

## How to run

The code lives in the pack skill `anndata`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
