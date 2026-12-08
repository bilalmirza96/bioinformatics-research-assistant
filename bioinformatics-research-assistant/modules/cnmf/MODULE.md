# cNMF (Consensus Non-Negative Matrix Factorization)

BRA module (own; code from https://github.com/dylkot/cNMF)

Stage: S08 Gene Programs, Pathway Activity & Gene Regulatory Networks. Ecosystem: Python. Evidence level:
peer_reviewed.

## What it answers

Finds gene expression programs and their per-cell usage without labels by consensus NMF over many restarts; use
for identity and activity programs, for example tumour meta-programs.

Question types: pathway_program, cell_state_discovery.

Extensions a researcher would run next: `spectra`, `decoupler`.

## Input contract

- raw_counts

## Output contract

- gene_expression_programs
- program_usages

## When not to use

- Computationally intensive across K sweeps; requires manual K selection via stability vs error plot.
- Input is raw counts of cells that already passed QC and doublet removal; cells with zero counts of the
  selected genes make prepare() fail (cNMF README change log, version 1.4).

## Author decisions (these win)

- None recorded for this module.

## Evidence

- Method paper: Identifying gene expression programs of cell-type identity and cellular activity with
  single-cell RNA-Seq. eLife 2019. doi:10.7554/eLife.43803 (PMID 31282856). Crossref type journal-article,
  checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/cnmf/ (HTTP 200 on 2026-12-02). Install: `pip install cnmf`.
- Independent benchmark: none recorded (`benchmark.doi` is empty).

## How to run

`example.py` in this folder follows the Python block of the cNMF README: `prepare` (k from 5 to 13, 100
replicates, seed 42), `factorize`, `combine`, `k_selection_plot`, `consensus`, `load_results`. CPU only, no
model download; the factorize step can be split over workers. Choose k from the stability and error plot and
record the reason (D9). Syntax-checked, not run (cnmf is not installed on the build machine).

Code source: https://github.com/dylkot/cNMF, retrieved 2026-12-02. Upstream licence: MIT (LICENSE file in the
repository).

## How to cite

- Kotliar D, Veres A, Nagy MA, Tabrizi S, Hodis E, Melton DA, Sabeti PC. Identifying gene expression programs of
  cell-type identity and cellular activity with single-cell RNA-Seq. eLife 2019;8:e43803.
  doi:10.7554/eLife.43803
