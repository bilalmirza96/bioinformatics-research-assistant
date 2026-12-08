# SComatic

BRA module (own; code from https://github.com/cortes-ciriano-lab/SComatic)

Stage: S11 Cancer Genomics: CNV, Somatic Mutations & Clonal Lineage. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Finds somatic single-nucleotide mutations in scRNA-seq or scATAC-seq BAM files without matched DNA sequencing,
by comparing base counts between cell types and filtering germline, RNA-editing and recurrent artefact sites.

Question types: clonal_cnv.

Natural next steps (extensions, not answers): `numbat`, `copykat_scevan`.

## Input contract

- aligned_bam_with_CB_tag
- cell_type_labels_without_doublets
- reference_fasta_indexed

## Output contract

- somatic_snv_calls_per_cell_type
- single_cell_genotypes_optional

## When not to use

- Needs aligned BAM files with the cell barcode in the CB tag; it cannot run on a count-only .h5ad.
- Needs cell-type labels with doublets removed (README: do not include doublets in the annotation file).
- With the default settings a site needs coverage in at least two cell types (--min_cell_types 2) and a mutation
  is called somatic only when one cell type carries it (--max_cell_types 1); a sample with one cell type cannot
  be called this way.
- The shipped panel of normals and RNA-editing list are for human hg38.
- Free for academic use only; other users need a commercial licence (README, License section).
- Calls are limited to expressed or accessible sites with enough coverage; absence of a call is not absence of a
  mutation.

## Author decisions (these win)

- Author decision 2026-11-29 (restated 2026-12-02, A2): doublet detection runs before SoupX or DecontX;
  CellBender may run first on the raw droplet matrix. Enforced by BRA lint S16. SComatic's README also says the
  cell-type file must not contain doublets.
- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.

## Evidence

- Method paper (the citation the README asks for): Muyas F, et al. De novo detection of somatic mutations in
  high-throughput single-cell profiling data sets. Nature Biotechnology 2024. doi:10.1038/s41587-023-01863-z
  (PMID 37414936). Crossref type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://github.com/cortes-ciriano-lab/SComatic (HTTP 200 on 2026-12-02). Install (README): clone the
  repository; `conda create -n SComatic -c bioconda python=3.7 r-base=3.6.1 samtools datamash bedtools`; `pip
  install -r requirements.txt`; `Rscript r_requirements_install.R`; gunzip the panel-of-normals and RNA-editing
  files.
- Licence: no LICENSE file. The README says "SComatic is free for academic use only"; others need a commercial
  licence from EMBLEM.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's F1 figures were not checked
  against the paper and are not repeated here.

## How to run

`example.py` in this folder: the four documented steps (split the BAM by cell type; count bases per cell type;
merge; call in two passes with beta-binomial tests, RNA-editing and panel-of-normals filters), then the
suggested high-quality-region filter. It follows `docs/SComaticExample.md` command by command. Code source:
https://github.com/cortes-ciriano-lab/SComatic (README.md and docs/SComaticExample.md), retrieved 2026-12-02.
CPU only; no model download; the shipped panel of normals and RNA-editing list are for human hg38. The example
passed `bra_gate.py lint` and a Python syntax check; it was not run (SComatic is not installed on the build
machine).

## How to cite

Muyas F, et al. Nature Biotechnology 2024. doi:10.1038/s41587-023-01863-z. When the RNA-editing file is used the
README also asks to cite Tan 2017, Kiran 2012 and Picardi 2017.
