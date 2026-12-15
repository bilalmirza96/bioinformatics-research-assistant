# Orrery (experimental)

BRA module (own; code from https://github.com/openevidence/orrery/blob/cdb9a2c6a4ec88fc48d18e13a2a0cd61b0588ac2/README.md)

Build an offline, indexed atlas viewer bundle.

Use only for an explicit benchmark. Keep the reference workflow and its outputs unchanged.

## Inputs and outputs

Required inputs include h5ad with layout, approved display metadata.
The example returns local bundle.

## What to compare

Use the existing atlas viewer or exported layout as the reference. Measure build time, bytes, matching cell counts and viewport latency separately.

Remove identifying metadata before indexing. Building a bundle does not establish browser speed.

## Evidence

Confidence in transfer to another dataset is unknown. Repeat on independent studies and report failures.
Cite [OpenEvidence Orrery 0.1.0](https://github.com/openevidence/orrery/blob/cdb9a2c6a4ec88fc48d18e13a2a0cd61b0588ac2/README.md) as software. The source license is MIT.
The pinned example calls the upstream API. No independently verified paper DOI is recorded.

Example check for version 0.1.0 passed on synthetic data. Biological validity remains untested by this check.
