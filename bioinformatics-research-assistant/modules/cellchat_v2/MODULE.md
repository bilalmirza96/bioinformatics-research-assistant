# CellChat v2

BRA pointer module (code in pack skill bio-single-cell-cell-communication)

Stage: S10 Cell-Cell & Metabolite Communication. Ecosystem: R. Evidence level: peer_reviewed.

## What it answers

Scores ligand-receptor communication between labelled cell groups at pathway level (mass-action model that knows
receptor subunits and cofactors) and compares the networks between conditions; version 2 adds spatial data.

Question types: cell_communication.

Natural next steps (extensions, not answers): `liana_plus`, `nichenet_multinichenet`, `commot`.

## Input contract

- normalized_expression
- cell_type_labels

## Output contract

- pathway_lr_networks

## When not to use

- Ligand-receptor co-expression motivates an experiment; it does not show signalling.
- One method alone is not enough; cross-check the top pairs with a second method or the LIANA+ consensus (Liu
  2022 advises at least two methods).
- Needs cell-type labels; results change with label granularity and with group size.
- Comparing conditions on pooled cells treats cells as replicates; state the number of donors per condition.

## Claim ceiling

Ligand-receptor co-expression motivates an experiment; it does not show signalling. A scored pair means the
ligand transcript is in one cell group and the receptor transcript in another. It says nothing about protein,
secretion, contact, binding or a response in the receiver. Report results as candidate interactions and name the
experiment or the spatial or protein data that would test them.

## Author decisions (these win)

- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.

## Evidence

- Method paper (the one the README asks CellChat v2 users to cite): Jin S, Plikus MV, Nie Q. CellChat for
  systematic analysis of cell-cell communication from single-cell transcriptomics. Nature Protocols 2025.
  doi:10.1038/s41596-024-01045-4 (PMID 39289562). Crossref type journal-article, checked 2026-12-02 by
  `tools/verify_evidence.py`.
- First CellChat paper: Jin et al., Nature Communications 2021, doi:10.1038/s41467-021-21246-9 (opened on
  Crossref 2026-12-02).
- Package: https://github.com/jinworks/CellChat (HTTP 200 on 2026-12-02; GPL-3). Install:
  `devtools::install_github("jinworks/CellChat")`.
- Independent benchmark: Liu Z, Sun D, Wang C. Genome Biology 2022;23:218. doi:10.1186/s13059-022-02783-y. 16
  tools were scored against spatial distance on 15 simulated and 5 real datasets; CellChat, CellPhoneDB,
  NicheNet and ICELLNET did better overall; tools disagreed widely and the authors advise at least two methods.
  The benchmark predates CellChat v2.

## How to run

The code lives in the pack skill `bio-single-cell-cell-communication` (CellChat pathway probabilities). Invoke
that skill; this page adds only the metadata BRA needs to suggest the method. CPU only. Design records a reason
for every setting (D9), for example the database subset and the minimum cells per group.

## How to cite

Jin S, Plikus MV, Nie Q. Nature Protocols 2025. doi:10.1038/s41596-024-01045-4
