# totalVI (scvi-tools)

BRA pointer module (code in pack skill scvi-tools)

Stage: S13 Single-Cell Multi-Omics (ATAC, CITE-seq, TCR/BCR, Long-Read). Ecosystem: Python. Evidence level: unverified.

## What it answers

Gold-standard joint probabilistic model for CITE-seq (RNA + surface protein ADTs) that separates foreground protein signal from ambient antibody background.

Question types: multiomic_regulation.

## Input contract

- raw_counts
- adt_protein_counts
- batch_key

## Output contract

- joint_rna_protein_latent
- denoised_adt

## When not to use

- Requires paired CITE-seq RNA + ADT raw counts.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Gayoso et al. Nat Methods 2021; Heumos et al. 2023.

## How to run

The code lives in the pack skill `scvi-tools`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
