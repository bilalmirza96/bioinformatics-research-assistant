# MERIDIAN (experimental)

BRA module (own; code from https://github.com/openevidence/meridian/blob/cc9d1b6b5be55232271be97200dbc09689cf240e/README.md)

Project an existing latent representation into a display space.

Use only for an explicit benchmark. Keep the reference workflow and its outputs unchanged.

## Inputs and outputs

Required inputs include latent coordinates.
The example returns display coordinates.

## What to compare

Use UMAP on the same cells and latent coordinates as the reference. Compare neighbor recall, global distance ranks, rare states and warmed fit time. Check the large-reference projection separately.

Never derive cell types or tests from display coordinates. This step does not integrate batches.

## Evidence

Confidence in transfer to another dataset is unknown. Repeat on independent studies and report failures.
Cite [OpenEvidence MERIDIAN 0.5.0](https://github.com/openevidence/meridian/blob/cc9d1b6b5be55232271be97200dbc09689cf240e/README.md) as software. The source license is MIT.
The pinned example calls the upstream API. No independently verified paper DOI is recorded.

Example check for version 0.5.0 passed on synthetic data. Biological validity remains untested by this check.
