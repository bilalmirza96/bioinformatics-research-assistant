# SOLSTICE (experimental)

BRA module (own; code from https://github.com/openevidence/solstice/blob/fd97a119b1c1dcd0601f578950f2c1a2f095c8d5/README.md)

Identify spatial domains and nominate spatially variable genes in measured tissue.

Use only for an explicit benchmark. Keep the reference workflow and its outputs unchanged.

## Inputs and outputs

Required inputs include spatial spot counts, spatial coordinates.
The example returns domain labels, niche scores.

## What to compare

Use pathology regions or an established spatial partition as the reference. Check section-level agreement, coordinate shuffles, rotation and replicate stability. Compare mixture estimates only as a secondary diagnostic.

Do not substitute a 2D embedding for physical coordinates. Co-expression cannot prove signaling.

## Evidence

Confidence in transfer to another dataset is unknown. Repeat on independent studies and report failures.
Cite [OpenEvidence SOLSTICE 0.3.0](https://github.com/openevidence/solstice/blob/fd97a119b1c1dcd0601f578950f2c1a2f095c8d5/README.md) as software. The source license is MIT.
The pinned example calls the upstream API. No independently verified paper DOI is recorded.

Example check for version 0.3.0 passed on synthetic data. Biological validity remains untested by this check.
