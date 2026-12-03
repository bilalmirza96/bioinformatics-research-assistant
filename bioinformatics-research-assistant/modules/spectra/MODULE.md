# Spectra

BRA module (own; code from https://github.com/dpeerlab/spectra)

Stage: S08 Gene Programs, Pathway Activity & Gene Regulatory Networks. Ecosystem: Python. Evidence level:
peer_reviewed.

## What it answers

Fits gene programs that start from known gene sets and adapt to the data, per cell type and global, and adds new
programs; use when cell-type labels and curated gene sets exist.

Question types: pathway_program.

Extensions a researcher would run next: `cnmf`, `decoupler`.

## Input contract

- log1p_matrix
- cell_type_labels
- prior_gene_sets

## Output contract

- interpretable_gene_programs

## When not to use

- Requires cell-type labels and curated seed gene sets.
- Needs 12 GB of memory or more for the README example; 10,000 epochs are recommended (Spectra README).
- The gene set dictionary must hold a 'global' key and one key per cell type in the label column (Spectra
  README).

## Author decisions (these win)

- Author decision (module batch brief 2026-12-02; BRA lint S2): QC filtering runs before normalization.

## Evidence

- Method paper: Supervised discovery of interpretable gene programs from single-cell data. Nature Biotechnology
  2023. doi:10.1038/s41587-023-01940-3 (PMID 37735262). Crossref type journal-article, checked 2026-12-02 by
  `tools/verify_evidence.py`.
- Package: https://pypi.org/project/scSpectra/ (HTTP 200 on 2026-12-02). Install: `pip install scSpectra`.
- The Spectra README still asks to cite the bioRxiv preprint doi:10.1101/2022.12.20.521311; Crossref links the
  journal paper to it (has-preprint).
- Independent benchmark: none recorded (`benchmark.doi` is empty).

## How to run

`example.py` in this folder follows the Spectra README Quickstart: `Spectra.est_spectra` with the default gene
sets and sample data, then the factors, markers, cell scores and overlap table read back from the AnnData. The
README says 12 GB of memory or more; it does not state a GPU requirement. The sample data and gene sets ship
with the package. For your own data build the gene set dictionary with Cytopus (README). Syntax-checked, not run
(scSpectra is not installed on the build machine).

Code source: https://github.com/dpeerlab/spectra, retrieved 2026-12-02. Upstream licence: MIT (LICENSE.md in the
repository).

## How to cite

- Kunes RZ, Walle T, Land M, Nawy T, Pe'er D. Supervised discovery of interpretable gene programs from
  single-cell data. Nat Biotechnol 2024;42:1084-1095 (published online 2023). doi:10.1038/s41587-023-01940-3
