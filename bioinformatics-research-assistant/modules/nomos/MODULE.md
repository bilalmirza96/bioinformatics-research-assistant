# NOMOS (experimental)

BRA module (own; code from https://github.com/openevidence/nomos/blob/bd34d8f359fa5b87fbd3e0b6c7a65426307e9bd2/README.md)

Infer candidate transcription factor to target links.

Use only for an explicit benchmark. Keep the reference workflow and its outputs unchanged.

## Inputs and outputs

Required inputs include raw counts, transcription factors, donor metadata.
The example returns candidate regulons.

## What to compare

Use a curated network such as CollecTRI as the reference. Compare edge overlap on a shared gene universe, donor splits and independent perturbation evidence.

Selected priors can bias overlap. Computational edges alone do not support causal claims.

## Evidence

Confidence in transfer to another dataset is unknown. Repeat on independent studies and report failures.
Cite [OpenEvidence NOMOS 1.1.0](https://github.com/openevidence/nomos/blob/bd34d8f359fa5b87fbd3e0b6c7a65426307e9bd2/README.md) as software. The source license is MIT.
The pinned example calls the upstream API. No independently verified paper DOI is recorded.

Example check for version 1.1.0 passed on synthetic data. Biological validity remains untested by this check.
