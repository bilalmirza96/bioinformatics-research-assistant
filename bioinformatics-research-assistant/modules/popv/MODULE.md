# PopV (Popular Vote Consensus)

BRA pointer module (code in pack skill bio-machine-learning-atlas-mapping)

Stage: S06 Cell Type Annotation & Foundation Model Representations. Ecosystem: Python. Evidence level: unverified.

## What it answers

Ensemble of 7-8 orthogonal classifiers (scANVI, CellTypist, OnClass, RF, SVM, BBKNN, Scanorama) with majority-vote confidence and Cell Ontology awareness; gold standard for high-stakes atlas annotation.

Question types: cell_state_discovery, atlas_mapping.

## Input contract

- raw_counts
- reference_atlas

## Output contract

- consensus_cell_types
- ontology_uncertainty

## When not to use

- Heavier compute than single classifiers; requires matching reference ontology.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Ergen et al. Nat Genet 2024;56(12):2731-2738 (doi:10.1038/s41588-024-01993-3; PMC11631762).

## How to run

The code lives in the pack skill `bio-machine-learning-atlas-mapping`. Invoke that skill; this page adds only the metadata BRA needs to suggest the method.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
