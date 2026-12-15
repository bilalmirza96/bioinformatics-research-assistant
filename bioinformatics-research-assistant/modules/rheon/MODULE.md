# Rheon (experimental)

BRA module (own; code from https://github.com/openevidence/rheon/blob/d005c470e6d8d8d26aa93cba8867ae23fe28af53/README.md)

Estimate a transcriptional order from latent coordinates and a specified root.

Use only for an explicit benchmark. Keep the reference workflow and its outputs unchanged.

## Inputs and outputs

Required inputs include latent coordinates, root index.
The example returns pseudotime, static mask.

## What to compare

Use diffusion pseudotime and Palantir as the reference. Use identical cells and roots. Report finite coverage, rank concordance, alternative roots and abstentions.

A cross-sectional order cannot establish lineage direction or cell fate.

## Evidence

Confidence in transfer to another dataset is unknown. Repeat on independent studies and report failures.
Cite [OpenEvidence Rheon 0.1.0](https://github.com/openevidence/rheon/blob/d005c470e6d8d8d26aa93cba8867ae23fe28af53/README.md) as software. The source license is MIT.
The pinned example calls the upstream API. No independently verified paper DOI is recorded.

Example check for version 0.1.0 passed on synthetic data. Biological validity remains untested by this check.
