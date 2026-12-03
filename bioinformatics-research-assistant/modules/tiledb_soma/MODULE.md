# TileDB-SOMA (CELLxGENE Census)

BRA pointer module (code in pack skill cellxgene-census)

Stage: S00 Data Infrastructure, Storage & Out-of-Core Scaling. Ecosystem: Hybrid. Evidence level: unverified.

## What it answers

Out-of-core querying, sharding, and ML dataloader streaming for multi-million-cell atlases (e.g., CZI Census).

Question types: any (supporting step).

## Input contract

- h5ad_or_zarr

## Output contract

- soma_collection

## When not to use

- Overkill for <100k cells.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: CZI CELLxGENE Census; sc-best-practices 2026.

## How to run

The code lives in the pack skill `cellxgene-census`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
