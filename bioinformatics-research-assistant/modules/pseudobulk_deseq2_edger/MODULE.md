# Pseudobulk DE (decoupleR + PyDESeq2 / DESeq2 / edgeR)

BRA pointer module (code in pack skill pydeseq2)

Stage: S07 Differential Expression & Compositional/Differential Abundance. Ecosystem: Hybrid. Evidence level: unverified.

## What it answers

MANDATORY default for multi-sample condition comparisons (disease vs control, treated vs untreated, or paired tissue states); sum raw counts per donor x cell_type to eliminate cell-level pseudoreplication.

Question types: differential_expression, composition_change.

## Input contract

- raw_counts
- cell_type_labels
- donor_id_replicates>=3

## Output contract

- de_gene_table

## When not to use

- NEVER average or use log1p counts before summing; NEVER run Wilcoxon/t-test across pooled cells from multiple patients for between-group inference (Squair 2021).

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Squair et al. Nat Commun 2021;12(1):5692 (PMID:34584091, doi:10.1038/s41467-021-25960-2); Heumos et al. PMC10066026 Section 'Differential gene expression analysis'.

## How to run

The code lives in the pack skill `pydeseq2`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
