# HTODemux / HashSolo / DemuxEM

BRA pointer module (code in pack skill bio-single-cell-hashing-demultiplexing)

Stage: S01 Read Alignment, Quantification & Demultiplexing. Ecosystem: Hybrid. Evidence level: unverified.

## What it answers

Demultiplexing cell/nucleus hashing (CITE-seq HTOs, MULTI-seq, CellPlex) to assign samples and flag cross-sample doublets.

Question types: any (supporting step).

## Input contract

- hto_counts
- filtered_counts

## Output contract

- sample_assignments
- hash_doublets

## When not to use

- Unhashed single-sample captures.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: sc-best-practices 2026.

## How to run

The code lives in the pack skill `bio-single-cell-hashing-demultiplexing`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
