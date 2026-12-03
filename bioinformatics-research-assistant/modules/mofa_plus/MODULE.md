# MOFA+ / MuData (muon)

BRA pointer module (code in pack skill bio-multi-omics-integration-mofa-integration)

Stage: S13 Single-Cell Multi-Omics (ATAC, CITE-seq, TCR/BCR, Long-Read). Ecosystem: Hybrid. Evidence level: unverified.

## What it answers

Interpretable Bayesian group-factor analysis quantifying variance explained across RNA, ATAC, protein, and sample groups; MuData is the scverse multimodal container.

Question types: multiomic_regulation.

## Input contract

- multimodal_mudata

## Output contract

- shared_and_specific_factors

## When not to use

- Linear factor model; less expressive for highly nonlinear cross-batch manifolds than MultiVI.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Argelaguet et al. Genome Biol 2020; Bredikhin et al. Genome Biol 2022.

## How to run

The code lives in the pack skill `bio-multi-omics-integration-mofa-integration`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
