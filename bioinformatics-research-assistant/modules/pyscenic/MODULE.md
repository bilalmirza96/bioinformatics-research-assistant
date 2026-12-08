# pySCENIC (GRNBoost2 + cisTarget + AUCell)

BRA pointer module (code in pack skill bio-gene-regulatory-networks-scenic-regulons)

Stage: S08 Gene Programs, Pathway Activity & Gene Regulatory Networks. Ecosystem: Python. Evidence level:
peer_reviewed.

## What it answers

Infers transcription factor regulons from RNA alone (GRNBoost2 co-expression, cisTarget motif pruning, AUCell
scoring); use when no chromatin data exist.

Question types: pathway_program.

Extensions a researcher would run next: `scenic_plus`, `celloracle`, `decoupler`.

## Input contract

- raw_counts
- cistarget_motif_dbs

## Output contract

- tf_regulons
- aucell_scores

## When not to use

- High false-positive rate without chromatin accessibility; run multi-seed stability consensus or use SCENIC+ if
  ATAC is available.

## Author decisions (these win)

- None recorded for this module.

## Evidence

- Method paper: A scalable SCENIC workflow for single-cell gene regulatory network analysis. Nature Protocols
  2020. doi:10.1038/s41596-020-0336-2 (PMID 32561888). Crossref type journal-article, checked 2026-12-02 by
  `tools/verify_evidence.py`.
- Package: https://pypi.org/project/pyscenic/ (HTTP 200 on 2026-12-02). Install: `pip install pyscenic`.
- The pySCENIC README also asks to cite the original SCENIC paper, doi:10.1038/nmeth.4463 (Crossref type
  journal-article, opened 2026-12-02).
- Independent benchmark: none recorded (`benchmark.doi` is empty). A GRN benchmark exists (Pratapa 2020,
  doi:10.1038/s41592-019-0690-6) but its finding for this method was not read.

## How to run

The code lives in the pack skill `bio-gene-regulatory-networks-scenic-regulons`. Invoke that skill; this page
adds only the metadata BRA needs to suggest the method. Needs the cisTarget ranking databases and motif
annotations (large downloads). GRNBoost2 is stochastic: set the seed to 42 and check that regulons are stable
across runs.

## How to cite

- Van de Sande B, Flerin C, et al. A scalable SCENIC workflow for single-cell gene regulatory network analysis.
  Nat Protoc 2020;15:2247-2276. doi:10.1038/s41596-020-0336-2
- Aibar S, et al. SCENIC: single-cell regulatory network inference and clustering. Nat Methods
  2017;14:1083-1086. doi:10.1038/nmeth.4463
