# Meniscus (experimental)

BRA module (own; code from https://github.com/openevidence/meniscus/blob/215b587938b4ee003d09259b867755980ca37649/README.md)

Assess count preprocessing and batch alignment jointly.

Use only for an explicit benchmark. Keep the reference workflow and its outputs unchanged.

## Inputs and outputs

Required inputs include raw counts, batch labels.
The example returns latent coordinates, doublet scores.

## What to compare

Use the existing QC pipeline and Harmony or scVI as the reference. Compare within-state mixing, rare-state retention and reference doublet calls by capture.

Do not change QC order or remove cells from the reference. Filtered data cannot validate ambient removal.

## Evidence

Confidence in transfer to another dataset is unknown. Repeat on independent studies and report failures.
Cite [OpenEvidence Meniscus 0.3.0](https://github.com/openevidence/meniscus/blob/215b587938b4ee003d09259b867755980ca37649/README.md) as software. The source license is MIT.
The pinned example calls the upstream API. No independently verified paper DOI is recorded.

Example check for version 0.3.0 passed on synthetic data. Biological validity remains untested by this check.
