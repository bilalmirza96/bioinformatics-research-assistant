# CellOracle

BRA pointer module (code in pack skill bio-gene-regulatory-networks-perturbation-simulation)

Stage: S08 Gene Programs, Pathway Activity & Gene Regulatory Networks. Ecosystem: Python. Evidence level:
peer_reviewed.

## What it answers

Simulates the shift in cell identity after an in-silico transcription factor knockout or overexpression, from a
GRN fitted to the data and a base GRN.

Question types: perturbation_response, pathway_program.

Extensions a researcher would run next: `scenic_plus`, `pyscenic`, `cellrank2`.

## Input contract

- log1p_matrix
- base_grn_or_scatac

## Output contract

- in_silico_tf_ko_shifts

## When not to use

- Assumes local linear propagation on observed manifold; cannot predict truly novel states outside training
  manifold.

## Author decisions (these win)

- None recorded for this module.

## Evidence

- Method paper: Dissecting cell identity via network inference and in silico gene perturbation. Nature 2023.
  doi:10.1038/s41586-022-05688-9 (PMID 36755098). Crossref type journal-article, checked 2026-12-02 by
  `tools/verify_evidence.py`.
- Package: https://pypi.org/project/celloracle/ (HTTP 200 on 2026-12-02). Install: `pip install celloracle`.
- Independent benchmark: none recorded (`benchmark.doi` is empty).

## How to run

The code lives in the pack skill `bio-gene-regulatory-networks-perturbation-simulation`. Invoke that skill; this
page adds only the metadata BRA needs to suggest the method. A simulated knockout is a prediction: the claim
ceiling is 'mechanism needs experiment'.

## How to cite

- Kamimoto K, Stringa B, Hoffmann CM, Jindal K, Solnica-Krezel L, Morris SA. Dissecting cell identity via
  network inference and in silico gene perturbation. Nature 2023;614:742-751. doi:10.1038/s41586-022-05688-9
