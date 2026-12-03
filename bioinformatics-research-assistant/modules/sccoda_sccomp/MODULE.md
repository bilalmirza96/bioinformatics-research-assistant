# scCODA / tascCODA / sccomp

BRA pointer module (code in pack skill bio-single-cell-differential-abundance)

Stage: S07 Differential Expression & Compositional/Differential Abundance. Ecosystem: Hybrid. Evidence level:
peer_reviewed.

## What it answers

Tests shifts in cell-type proportions between conditions with compositional Bayesian models on per-sample
cell-type counts; use for labelled clusters and three or more samples per group.

Three tools under one id: scCODA (Python), tascCODA (Python, tree-aggregated) and sccomp (R).

Question types: composition_change.

Extensions a researcher would run next: `milo`, `pseudobulk_deseq2_edger`.

## Input contract

- cell_type_counts_per_sample
- donor_id_replicates>=3

## Output contract

- compositional_da_results

## When not to use

- Never use naive t-tests or chi-square on cell-type percentages (violates compositional closure).

## Author decisions (these win)

- None recorded for this module.

## Evidence

- Method paper: scCODA is a Bayesian model for compositional single-cell data analysis. Nature Communications
  2021. doi:10.1038/s41467-021-27150-6 (PMID 34824236). Crossref type journal-article, checked 2026-12-02 by
  `tools/verify_evidence.py`.
- Package: https://pypi.org/project/scCODA/ (HTTP 200 on 2026-12-02). Install: `pip install sccoda`.
- Other tools: sccomp doi:10.1073/pnas.2203828120 (package
  https://bioconductor.org/packages/release/bioc/html/sccomp.html) and tascCODA doi:10.3389/fgene.2021.766405
  (package https://pypi.org/project/tasccoda/); both Crossref type journal-article, opened 2026-12-02; package
  pages HTTP 200.
- Independent benchmark: none recorded (`benchmark.doi` is empty).

## How to run

The code lives in the pack skill `bio-single-cell-differential-abundance`. Invoke that skill; this page adds
only the metadata BRA needs to suggest the method. The input is a table of cell counts per sample and cell type,
so the test unit is the sample (donor). scCODA needs a reference cell type; record the choice and its reason in
the design (D9).

## How to cite

- Buttner M, Ostner J, Muller CL, Theis FJ, Schubert B. scCODA is a Bayesian model for compositional single-cell
  data analysis. Nat Commun 2021;12:6876. doi:10.1038/s41467-021-27150-6
- sccomp (if used): Mangiola S, et al. Proc Natl Acad Sci USA 2023;120:e2203828120. doi:10.1073/pnas.2203828120
- tascCODA (if used): Ostner J, Carcy S, Muller CL. Front Genet 2021;12:766405. doi:10.3389/fgene.2021.766405
