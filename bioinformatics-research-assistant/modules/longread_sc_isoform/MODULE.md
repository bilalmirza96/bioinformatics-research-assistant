# IsoQuant / wf-single-cell / SQANTI3

BRA pointer module (code in pack skill bio-long-read-sequencing-isoseq-analysis)

Stage: S13 Single-Cell Multi-Omics (ATAC, CITE-seq, TCR/BCR, Long-Read). Ecosystem: CLI. Evidence level: peer_reviewed.

## What it answers

Discovers and quantifies full-length isoforms per cell from PacBio Kinnex or ONT long-read single-cell data:
wf-single-cell processes ONT reads, IsoQuant builds and counts isoforms, SQANTI3 curates the isoform models.

Tools under this id:

- wf-single-cell (Oxford Nanopore EPI2ME, Nextflow): barcode and UMI assignment, alignment and gene or
  transcript counts from ONT reads. Software only; no paper found.
- IsoQuant: reference-based isoform discovery and quantification from long reads.
- SQANTI3: classification and quality curation of long-read isoform models.

Question types: multiomic_regulation.

Natural next steps (extensions): `pseudobulk_deseq2_edger`.

## Input contract

- Long-read single-cell FASTQ or BAM (PacBio Kinnex / MAS-Iso-Seq, or ONT).
- Reference genome and gene annotation.

## Output contract

- Isoform-by-cell count matrix; curated isoform models with structural categories.

## When not to use

- Not applicable to standard 3'/5' short-read Illumina scRNA-seq.

## Author decisions (these win)

- Author decision (L029; BRA lint S9): between-condition differential expression uses pseudobulk or donor-level
  mixed models, never cells as replicates.

## Evidence

- Method paper: Prjibelski AD, et al. Accurate isoform discovery with IsoQuant using long reads. Nature
  Biotechnology 2023. doi:10.1038/s41587-022-01565-y (PMID 36593406). Crossref type journal-article, checked
  2026-12-02 by `tools/verify_evidence.py`.
- Package: https://github.com/ablab/IsoQuant (HTTP 200 on 2026-12-02). Install: `conda create -c conda-forge -c
  bioconda -n isoquant python=3.12 isoquant`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's own citation, kept as a lead
  only: Single-Cell & Spatial Omics Review PMC13053676 (2025/2026).
- Notes: Combined id (three tools). paper is IsoQuant. SQANTI3: doi:10.1038/s41592-024-02229-2 (Nat Methods
  2024, PMID 38509328; Crossref journal-article, opened 2026-12-02), package
  https://github.com/ConesaLab/SQANTI3 (install by its wiki, conda environment). wf-single-cell: Oxford Nanopore
  EPI2ME workflow, software only, no paper found; package https://github.com/epi2me-labs/wf-single-cell
  (nextflow run epi2me-labs/wf-single-cell). IsoQuant README states licence GPLv2. The pack skill
  bio-long-read-sequencing-isoseq-analysis mentions IsoQuant and SQANTI but not wf-single-cell (grep
  2026-12-02). The registry's benchmark citation (PMC13053676) was not opened.

## How to run

The code lives in the pack skill `bio-long-read-sequencing-isoseq-analysis`. Invoke that skill; this page adds
only the metadata BRA needs to suggest the method. Design records a reason for every setting (D9). The pack
skill covers IsoQuant and SQANTI; it does not mention wf-single-cell, which is run as its README shows
(`nextflow run epi2me-labs/wf-single-cell`). Report that step as a pack gap (R7).

## How to cite

Prjibelski AD, et al. Nat Biotechnol 2023. doi:10.1038/s41587-022-01565-y (IsoQuant). Pardo-Palacios FJ, et al.
Nat Methods 2024. doi:10.1038/s41592-024-02229-2 (SQANTI3).
