# Cassiopeia / Startle / CoSpar

BRA pointer module (code in pack skill bio-single-cell-lineage-tracing)

Stage: S11 Cancer Genomics: CNV, Somatic Mutations & Clonal Lineage. Ecosystem: Python. Evidence level: unverified.

## What it answers

Reconstruct single-cell lineage phylogenies from CRISPR scars / expressed barcodes / mtDNA mutations (Cassiopeia/Startle) and couple clonal barcodes with transcriptomes (CoSpar).

Question types: clonal_cnv.

## Input contract

- lineage_barcodes_or_mtdna
- log1p_matrix

## Output contract

- clonal_lineage_trees
- transition_maps

## When not to use

- Requires experimental lineage barcodes or high-coverage mtDNA reads.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Jones et al. Genome Biol 2020; Wang et al. Nat Biotechnol 2022.

## How to run

The code lives in the pack skill `bio-single-cell-lineage-tracing`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
