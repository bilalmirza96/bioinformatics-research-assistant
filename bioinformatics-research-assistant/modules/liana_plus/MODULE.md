# LIANA+

BRA pointer module (code in pack skill bio-single-cell-cell-communication)

Stage: S10 Cell-Cell & Metabolite Communication. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Runs several ligand-receptor scoring methods (CellPhoneDB, CellChat, Connectome, NATMI, SingleCellSignalR and
others) on one object and returns a consensus rank; also covers multi-sample, spatial and intracellular
analyses.

Question types: cell_communication.

Natural next steps (extensions, not answers): `nichenet_multinichenet`, `commot`, `mebocost_compass`,
`decoupler`.

## Input contract

- normalized_expression
- cell_type_labels

## Output contract

- consensus_lr_interactions
- spatial_bivariate_scores

## When not to use

- Ligand-receptor co-expression motivates an experiment; it does not show signalling.
- Calls from dissociated scRNA-seq are hypotheses of physical interaction until tested in spatial data or at the
  bench.
- A consensus rank is agreement between methods that share the same input and the same prior knowledge; it is
  not independent confirmation.
- Needs cell-type labels; between-condition comparisons need donor-level replication.

## Claim ceiling

Ligand-receptor co-expression motivates an experiment; it does not show signalling. A scored pair means the
ligand transcript is in one cell group and the receptor transcript in another. It says nothing about protein,
secretion, contact, binding or a response in the receiver. Report results as candidate interactions and name the
experiment or the spatial or protein data that would test them.

## Author decisions (these win)

- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.
- Author decision (module batch brief 2026-12-02; BRA lint S9, L029): differential expression between conditions
  is tested at the donor level, by pseudobulk or a donor-level mixed model, never by a cell-level test across
  conditions.

## Evidence

- Method paper: Dimitrov D, et al. LIANA+ provides an all-in-one framework for cell-cell communication
  inference. Nature Cell Biology 2024. doi:10.1038/s41556-024-01469-w (PMID 39223377). Crossref type
  journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/liana/ (HTTP 200 on 2026-12-02; BSD 3-Clause). Install: `pip install liana`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). Dimitrov et al., Nature Communications 2022,
  doi:10.1038/s41467-022-30755-0 compared 16 resources and 7 methods and found that both the resource and the
  method strongly change the predicted interactions; it is by the LIANA authors, so it is context, not an
  independent benchmark.

## How to run

The code lives in the pack skill `bio-single-cell-cell-communication` (consensus-first workflow with LIANA).
Invoke that skill; this page adds only the metadata BRA needs to suggest the method. CPU only. Between-condition
comparisons are made across donors (see Author decisions).

## How to cite

Dimitrov D, et al. Nature Cell Biology 2024. doi:10.1038/s41556-024-01469-w
