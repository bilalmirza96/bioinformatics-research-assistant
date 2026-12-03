# CellPhoneDB v5

BRA pointer module (code in pack skill bio-single-cell-cell-communication)

Stage: S10 Cell-Cell & Metabolite Communication. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Tests which curated ligand-receptor pairs, including multi-subunit complexes and non-peptide ligands, are
specific to a pair of labelled cell groups, by permuting the labels; can restrict pairs to cell groups that
share a microenvironment.

Question types: cell_communication.

Natural next steps (extensions, not answers): `liana_plus`, `nichenet_multinichenet`, `commot`.

## Input contract

- normalized_expression
- cell_type_labels

## Output contract

- specific_lr_interactions

## When not to use

- Ligand-receptor co-expression motivates an experiment; it does not show signalling.
- Permutation testing is slow on very large datasets unless cells are subsampled.
- Needs cell-type labels; a permutation P value says the pair is specific to the two groups, not that the ligand
  acts on the receiver.
- One method alone is not enough; cross-check with a second method (Liu 2022).

## Claim ceiling

Ligand-receptor co-expression motivates an experiment; it does not show signalling. A scored pair means the
ligand transcript is in one cell group and the receptor transcript in another. It says nothing about protein,
secretion, contact, binding or a response in the receiver. Report results as candidate interactions and name the
experiment or the spatial or protein data that would test them.

## Author decisions (these win)

- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.

## Evidence

- Method paper (named for v5 in the package README): Troulé K, et al. CellPhoneDB v5: inferring cell-cell
  communication from single-cell multiomics data. Nature Protocols 2025. doi:10.1038/s41596-024-01137-1 (PMID
  40133495). Crossref type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/cellphonedb/ (HTTP 200 on 2026-12-02; MIT). Install: `pip install
  cellphonedb`.
- Independent benchmark: Liu Z, Sun D, Wang C. Genome Biology 2022;23:218. doi:10.1186/s13059-022-02783-y.
  CellChat, CellPhoneDB, NicheNet and ICELLNET did better overall among 16 tools scored against spatial
  distance; the authors advise at least two methods. The benchmark tested an earlier CellPhoneDB version.

## How to run

The code lives in the pack skill `bio-single-cell-cell-communication` (CellPhoneDB specificity tests). Invoke
that skill; this page adds only the metadata BRA needs to suggest the method. CPU only. The permutation test is
seeded (seed 42) and the number of permutations is recorded in design.

## How to cite

Troulé K, et al. Nature Protocols 2025. doi:10.1038/s41596-024-01137-1
