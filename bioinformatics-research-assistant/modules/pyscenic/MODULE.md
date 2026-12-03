# pySCENIC (GRNBoost2 + cisTarget + AUCell)

BRA pointer module (code in pack skill bio-gene-regulatory-networks-scenic-regulons)

Stage: S08 Gene Programs, Pathway Activity & Gene Regulatory Networks. Ecosystem: Python. Evidence level: unverified.

## What it answers

Standard RNA-only GRN inference pruning co-expression modules with cis-regulatory motif enrichment.

Question types: pathway_program.

## Input contract

- raw_counts
- cistarget_motif_dbs

## Output contract

- tf_regulons
- aucell_scores

## When not to use

- High false-positive rate without chromatin accessibility; run multi-seed stability consensus or use SCENIC+ if ATAC is available.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Van de Sande et al. Nat Protoc 2020; sc-best-practices 2026.

## How to run

The code lives in the pack skill `bio-gene-regulatory-networks-scenic-regulons`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
