# MAD-Adaptive Per-Sample QC (Scanpy/scater)

BRA pointer module (code in pack skill bio-single-cell-preprocessing)

Stage: S02 Quality Control, Ambient RNA Removal & Doublet Detection. Ecosystem: Hybrid. Evidence level:
peer_reviewed.

## What it answers

A QC practice, not one package: per sample, mark cells as outliers when total counts, detected genes or
mitochondrial fraction lie more than a set number of median absolute deviations (MADs) from the sample median,
instead of using one fixed cutoff. Scanpy computes the metrics in Python and scater in R.

Question types: any (supporting step).

Natural next steps (extensions): `scdblfinder`, `shifted_log`, `analytic_pearson`.

## Input contract

- raw_counts

## Output contract

- qc_filtered_counts

## When not to use

- Never apply one fixed mitochondrial threshold across different tissues, or tumour and normal, without looking
  at the distributions.
- Compute thresholds per sample, not on the pooled data.
- Very stringent filtering can remove whole cell subpopulations with extreme properties (Germain et al. 2020).

## Author decisions (these win)

- Author decision: QC filtering runs before normalization (BRA lint S2).

## Evidence

- Method paper: Wolf FA, Angerer P, Theis FJ. SCANPY: large-scale single-cell gene expression data analysis.
  Genome Biology 2018. doi:10.1186/s13059-017-1382-0 (PMID 29409532). Crossref type journal-article, checked
  2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/scanpy/ (HTTP 200 on 2026-12-02). Install: `pip install scanpy`.
- Independent benchmark: doi:10.1186/s13059-020-02136-7. Germain et al., Genome Biology 2020 (pipeComp) compared
  MAD-based filters of increasing stringency: stricter filtering tended to raise clustering accuracy, but the
  gain plateaued and could turn harmful; most of the benefit came without very stringent filtering.
- Notes: Combined id: the rule is a practice, not one package. Paper is the Scanpy paper its README asks users
  to cite. Second tool, scater (R): paper doi:10.1093/bioinformatics/btw777 (McCarthy et al., Bioinformatics
  2017, PMID 28088763); package URL https://bioconductor.org/packages/release/bioc/html/scater.html (HTTP 200).
  The registry's source for the MAD rule is the best-practices review, doi:10.1038/s41576-023-00586-w (Heumos et
  al., Nature Reviews Genetics 2023; Crossref record opened, a review rather than a benchmark). The benchmark
  finding was read in the open full text (Europe PMC, PMC7465801).

## How to run

The code lives in the pack skill `bio-single-cell-preprocessing`. Invoke that skill; this page adds only the
metadata BRA needs to suggest the method. Design records the number of MADs and the reason (D9). QC runs before
normalization.

## How to cite

Wolf FA, Angerer P, Theis FJ. SCANPY: large-scale single-cell gene expression data analysis. Genome Biology
2018. doi:10.1186/s13059-017-1382-0
