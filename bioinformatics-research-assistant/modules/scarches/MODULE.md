# scArches (Architectural Surgery)

BRA pointer module (code in pack skill bio-machine-learning-atlas-mapping)

Stage: S05 Batch Correction, Atlas Integration & Query-to-Reference Mapping. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Maps a new query dataset onto a frozen, pretrained reference model (scVI, scANVI, totalVI and others) by
transfer learning, without sharing the raw reference data or retraining from scratch.

Question types: atlas_mapping.

Natural next steps (extensions, not answers): `popv`, `milo`, `scib_metrics`.

## Input contract

- raw_counts
- pretrained_reference_model

## Output contract

- mapped_query_latent
- predicted_cell_types

## When not to use

- The query gene space must match the features of the reference model.
- Needs raw counts for the scVI-family reference models.

## Author decisions (these win)

- Author decision (module batch brief 2026-12-02; BRA lint S8): scVI-family models take raw counts, passed as
  layer="counts"; never log-normalized values.
- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.

## Evidence

- Method paper: Lotfollahi M, Naghipourfar M, Luecken MD, et al. Mapping single-cell data to reference atlases
  by transfer learning. Nature Biotechnology 2022 (online 2021). doi:10.1038/s41587-021-01001-7 (PMID 34462589).
  Crossref type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/scArches/ (HTTP 200 on 2026-12-02). Install: `pip install -U scarches`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's citation is a lead only:
  Lotfollahi et al. Nat Biotechnol 2022; sc-best-practices 2026.
- Notes: Crossref dates the paper 2021-08-30 (online); the issue is Nat Biotechnol 40(1):121-130, 2022. Install
  line from the scArches docs (docs/installation.rst in theislab/scarches, which writes it with sudo; sudo is
  left out here). GPU recommended. No independent benchmark was opened; the registry's citations are leads.

## How to run

The code lives in the pack skill `bio-machine-learning-atlas-mapping`. Invoke that skill; this page adds only
the metadata BRA needs to suggest the method. It covers scArches query mapping onto a pretrained reference
model. Raw counts for scVI-family references; a GPU is recommended. Design records a reason for every setting
(D9).

## How to cite

Lotfollahi M, Naghipourfar M, Luecken MD, et al. Nature Biotechnology 2022;40(1):121-130.
doi:10.1038/s41587-021-01001-7
