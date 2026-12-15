# FISSURE (experimental)

BRA module (own; code from https://github.com/openevidence/fissure/blob/2704edca3f6388b297dd300549ebd6684b32a5a6/README.md)

Find partitions of an existing high-dimensional cell representation.

Use only for an explicit benchmark. Keep the reference workflow and its outputs unchanged.

## Inputs and outputs

Required inputs include latent coordinates.
The example returns cluster assignments.

## What to compare

Use Leiden on the same latent space as the reference. Report the default cluster count, adjusted Rand index, rare-state recall and a separate matched-count comparison.

Agreement with a reference partition does not establish cell identity. Do not tune on held-out annotations.

## Evidence

Confidence in transfer to another dataset is unknown. Repeat on independent studies and report failures.
Cite [OpenEvidence FISSURE 0.3.0](https://github.com/openevidence/fissure/blob/2704edca3f6388b297dd300549ebd6684b32a5a6/README.md) as software. The source license is MIT.
The pinned example calls the upstream API. No independently verified paper DOI is recorded.

Example check for version 0.3.0 passed on synthetic data. Biological validity remains untested by this check.

A hierarchy cut can only merge groups. Verify the returned count before reporting a matched comparison.
