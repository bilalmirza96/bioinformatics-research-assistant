# cNMF (Consensus Non-Negative Matrix Factorization)

BRA module (own; code from not yet recorded)

Stage: S08 Gene Programs, Pathway Activity & Gene Regulatory Networks. Ecosystem: Python. Evidence level: unverified.

## What it answers

Unsupervised discovery of continuous cell-identity and activity gene programs (especially malignant meta-programs across tumors) via consensus NMF across restarts.

Question types: pathway_program.

## Input contract

- raw_counts

## Output contract

- gene_expression_programs
- program_usages

## When not to use

- Computationally intensive across K sweeps; requires manual K selection via stability vs error plot.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Kotliar et al. eLife 2019.

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
