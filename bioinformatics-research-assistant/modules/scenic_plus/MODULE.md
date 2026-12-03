# SCENIC+

BRA pointer module (code in pack skill bio-gene-regulatory-networks-multiomics-grn)

Stage: S08 Gene Programs, Pathway Activity & Gene Regulatory Networks. Ecosystem: Python. Evidence level: unverified.

## What it answers

Gold-standard enhancer-driven GRN (eGRN) inference linking TFs -> accessible enhancers -> target genes from paired/matched scRNA + scATAC.

Question types: pathway_program.

## Input contract

- raw_counts
- scatac_fragments
- cistarget_motif_dbs

## Output contract

- enhancer_driven_grns

## When not to use

- Requires scATAC-seq alongside scRNA-seq; heavy compute and database setup.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Bravo Gonzalez-Blas et al. Nat Methods 2023.

## How to run

The code lives in the pack skill `bio-gene-regulatory-networks-multiomics-grn`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
