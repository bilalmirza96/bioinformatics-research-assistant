# Pseudobulk DE (decoupleR + PyDESeq2 / DESeq2 / edgeR)

BRA pointer module (code in pack skill pydeseq2)

Stage: S07 Differential Expression & Compositional/Differential Abundance. Ecosystem: Hybrid. Evidence level:
peer_reviewed.

## What it answers

Default test for differential expression between conditions: sum raw counts per donor and cell type, then fit
DESeq2, PyDESeq2 or edgeR on the donor-level profiles.

Several tools under one id: pseudobulk aggregation (for example `decoupler.pp.pseudobulk`), then DESeq2 (R),
PyDESeq2 (Python) or edgeR (R) on the donor-level profiles.

Question types: differential_expression.

Extensions a researcher would run next: `decoupler`, `dreamlet_dreampy`, `sccoda_sccomp`.

## Input contract

- raw_counts
- cell_type_labels
- donor_id_replicates>=3

## Output contract

- de_gene_table

## When not to use

- NEVER average or use log1p counts before summing; NEVER run Wilcoxon/t-test across pooled cells from multiple
  patients for between-group inference (Squair 2021).

## Author decisions (these win)

- Author decision (module batch brief 2026-12-02; BRA lint S9, L029): differential expression between conditions
  is tested at the donor level, by pseudobulk or a donor-level mixed model, never by a cell-level test across
  conditions.

## Evidence

- Method paper: Moderated estimation of fold change and dispersion for RNA-seq data with DESeq2. Genome Biology
  2014. doi:10.1186/s13059-014-0550-8 (PMID 25516281). Crossref type journal-article, checked 2026-12-02 by
  `tools/verify_evidence.py`.
- Package: https://pypi.org/project/pydeseq2/ (HTTP 200 on 2026-12-02). Install: `pip install pydeseq2`.
- Independent benchmark: doi:10.1038/s41467-021-25960-2 (Crossref record and PubMed abstract opened 2026-12-02).
  Methods that ignore variation between biological replicates are biased and prone to false discoveries;
  relative performance depends on accounting for replicates (Squair 2021, abstract).
- Other tools: PyDESeq2 doi:10.1093/bioinformatics/btad547 and edgeR doi:10.1093/bioinformatics/btp616, both
  Crossref type journal-article, opened 2026-12-02. Package pages for DESeq2 and edgeR on Bioconductor returned
  HTTP 200.

## How to run

The code lives in the pack skill `pydeseq2` (Python). For R read the pack skills
`bio-differential-expression-deseq2-basics` and `bio-differential-expression-edger-basics`. Sum raw counts per
donor and cell type first; a worked aggregation with `decoupler.pp.pseudobulk` and PyDESeq2 is in the BRA module
`decoupler` (`modules/decoupler/example.py`). Never sum normalized or log counts, and never run a Wilcoxon or
t-test on pooled cells across conditions.

## How to cite

- Love MI, Huber W, Anders S. Moderated estimation of fold change and dispersion for RNA-seq data with DESeq2.
  Genome Biol 2014;15:550. doi:10.1186/s13059-014-0550-8
- PyDESeq2 (if used): Muzellec B, et al. Bioinformatics 2023;39:btad547. doi:10.1093/bioinformatics/btad547
- edgeR (if used): Robinson MD, McCarthy DJ, Smyth GK. Bioinformatics 2010;26:139-140.
  doi:10.1093/bioinformatics/btp616
