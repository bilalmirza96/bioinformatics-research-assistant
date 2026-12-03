# Spectra

BRA module (own; code from not yet recorded)

Stage: S08 Gene Programs, Pathway Activity & Gene Regulatory Networks. Ecosystem: Python. Evidence level: unverified.

## What it answers

Supervised-plus-de-novo factor analysis jointly adapting known biological gene sets and discovering novel cell-type-specific & global programs (strong in tumor-immune TME).

Question types: pathway_program.

## Input contract

- log1p_matrix
- cell_type_labels
- prior_gene_sets

## Output contract

- interpretable_gene_programs

## When not to use

- Requires cell-type labels and curated seed gene sets.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Kunes et al. Nat Biotechnol 2024.

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
