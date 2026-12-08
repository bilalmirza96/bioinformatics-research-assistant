# COMMOT

BRA pointer module (code in pack skill bio-spatial-transcriptomics-spatial-communication)

Stage: S10 Cell-Cell & Metabolite Communication. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

For spatial transcriptomics: infers where ligand-receptor signalling could flow between spots or cells with
collective optimal transport, which lets ligands and receptors compete and caps the signalling distance.

Question types: cell_communication.

Natural next steps (extensions, not answers): `squidpy`, `liana_plus`, `nichecompass_threads`.

## Input contract

- spatial_coords
- normalized_expression

## Output contract

- spatial_ot_lr_flows

## When not to use

- Ligand-receptor co-expression motivates an experiment; it does not show signalling.
- Needs spatial coordinates; it cannot run on dissociated scRNA-seq.
- The distance limit per ligand-receptor pair is a setting; record the value and the reason (design rule D9).
- Spots that mix several cell types blur sender and receiver identity.

## Claim ceiling

Ligand-receptor co-expression motivates an experiment; it does not show signalling. A scored pair means the
ligand transcript is in one cell group and the receptor transcript in another. It says nothing about protein,
secretion, contact, binding or a response in the receiver. Report results as candidate interactions and name the
experiment or the spatial or protein data that would test them.

## Author decisions (these win)

- None specific to this module beyond the claim ceiling above.

## Evidence

- Method paper: Cang Z, et al. Screening cell-cell communication in spatial transcriptomics via collective
  optimal transport. Nature Methods 2023;20:218-228. doi:10.1038/s41592-022-01728-4 (PMID 36690742). Crossref
  type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/commot/ (HTTP 200 on 2026-12-02; MIT). Install: `pip install commot`.
- Independent benchmark: none recorded (`benchmark.doi` is empty); the registry's citation is the method paper.

## How to run

The code lives in the pack skill `bio-spatial-transcriptomics-spatial-communication`. Invoke that skill; this
page adds only the metadata BRA needs to suggest the method. CPU only. Design records the distance limit and the
ligand-receptor database with reasons (D9).

## How to cite

Cang Z, et al. Nature Methods 2023;20:218-228. doi:10.1038/s41592-022-01728-4
