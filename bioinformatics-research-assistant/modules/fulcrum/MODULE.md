# FULCRUM (experimental)

BRA module (own; code from https://github.com/openevidence/fulcrum/blob/4eeb06220eb7d28985ddc7734ce7ebdfe1572b37/README.md)

Estimate continuous abundance differences between independent samples.

Use only for an explicit benchmark. Keep the reference workflow and its outputs unchanged.

## Inputs and outputs

Required inputs include donor metadata, latent coordinates, sample design.
The example returns abundance estimates, adjusted scores.

## What to compare

Use donor-level composition analysis or Milo as the reference. Compare null contrasts and direction across held-out donors. Respect study strata and pairing.

Do not treat cells as replicates. Reject confounded or nonestimable contrasts.

## Evidence

Confidence in transfer to another dataset is unknown. Repeat on independent studies and report failures.
Cite [OpenEvidence FULCRUM 0.3.0](https://github.com/openevidence/fulcrum/blob/4eeb06220eb7d28985ddc7734ce7ebdfe1572b37/README.md) as software. The source license is MIT.
The pinned example calls the upstream API. No independently verified paper DOI is recorded.

Example check for version 0.3.0 passed on synthetic data. Biological validity remains untested by this check.
