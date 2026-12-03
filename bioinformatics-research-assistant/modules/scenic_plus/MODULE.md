# SCENIC+

BRA pointer module (code in pack skill bio-gene-regulatory-networks-multiomics-grn)

Stage: S08 Gene Programs, Pathway Activity & Gene Regulatory Networks. Ecosystem: Python. Evidence level:
peer_reviewed.

## What it answers

Infers enhancer-driven regulons (TF to accessible enhancer to target gene) from paired or matched scRNA-seq and
scATAC-seq.

Question types: multiomic_regulation, pathway_program.

Extensions a researcher would run next: `celloracle`, `pyscenic`.

## Input contract

- raw_counts
- scatac_fragments
- cistarget_motif_dbs

## Output contract

- enhancer_driven_grns

## When not to use

- Requires scATAC-seq alongside scRNA-seq; heavy compute and database setup.

## Author decisions (these win)

- None recorded for this module.

## Evidence

- Method paper: SCENIC+: single-cell multiomic inference of enhancers and gene regulatory networks. Nature
  Methods 2023. doi:10.1038/s41592-023-01938-4 (PMID 37443338). Crossref type journal-article, checked
  2026-12-02 by `tools/verify_evidence.py`.
- Package: https://github.com/aertslab/scenicplus (HTTP 200 on 2026-12-02). Install: `git clone
  https://github.com/aertslab/scenicplus && cd scenicplus && pip install .`.
- Independent benchmark: none recorded (`benchmark.doi` is empty).

## How to run

The code lives in the pack skill `bio-gene-regulatory-networks-multiomics-grn`. Invoke that skill; this page
adds only the metadata BRA needs to suggest the method. Installed from a git clone in a fresh conda environment
(Python 3.11, Linux) and needs the cisTarget databases (large downloads).

## How to cite

- Bravo Gonzalez-Blas C, De Winter S, et al. SCENIC+: single-cell multiomic inference of enhancers and gene
  regulatory networks. Nat Methods 2023;20:1355-1367. doi:10.1038/s41592-023-01938-4
