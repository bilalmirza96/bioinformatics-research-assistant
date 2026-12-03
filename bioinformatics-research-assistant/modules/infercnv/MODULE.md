# inferCNV

BRA pointer module (code in pack skill bio-single-cell-cnv-inference)

Stage: S11 Cancer Genomics: CNV, Somatic Mutations & Clonal Lineage. Ecosystem: R. Evidence level: software_only.

## What it answers

Infers large copy-number gains and losses from expression along the genome, relative to reference normal cells,
to separate malignant from normal cells and outline subclones when no BAM files are at hand.

Question types: clonal_cnv.

Natural next steps (extensions, not answers): `numbat`, `copykat_scevan`, `scomatic`.

## Input contract

- raw_counts
- normal_reference_cells

## Output contract

- expression_cnv_profiles

## When not to use

- Needs reliable diploid reference cells (immune or stromal) from the same data; a poor reference gives false
  CNVs.
- Cell-type-specific expression blocks (for example MHC on chr6, immunoglobulin loci) can look like CNVs;
  cross-check with CopyKAT or SCEVAN.
- Expression-only CNV calls are inferred, not measured; results depend on dataset size, CNV load and the
  reference (Schmid 2025).

## Author decisions (these win)

- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.
- Author decision (module batch brief 2026-12-02; BRA lint S2): QC filtering runs before normalization.

## Evidence

- Software only: inferCNV has no method paper. The Bioconductor page gives the package itself as the citation
  (Tickle T, Tirosh I, Georgescu C, Brown M, Haas B. infercnv: Infer Copy Number Variation from Single-Cell
  RNA-Seq Data; software DOI 10.18129/B9.bioc.infercnv), and the GitHub wiki says: cite "inferCNV of the Trinity
  CTAT Project. https://github.com/broadinstitute/inferCNV". Both pages were opened on 2026-12-02 by the build
  agent; `paper.doi` stays empty.
- The wiki names earlier studies that used the approach and inspired the software, first Patel AP, et al.,
  Science 2014, doi:10.1126/science.1254257 (opened on Crossref 2026-12-02). They are not papers about this
  software.
- Package: https://bioconductor.org/packages/release/bioc/html/infercnv.html (HTTP 200 on 2026-12-02; version
  1.30.0; BSD_3_clause + file LICENSE). Install: `BiocManager::install("infercnv")`.
- Independent benchmark: Schmid KT, et al. Benchmarking scRNA-seq copy number variation callers. Nature
  Communications 2025;16:8777. doi:10.1038/s41467-025-62359-9. Six callers (InferCNV, copyKat, SCEVAN,
  CONICSmat, CaSpER, Numbat) on 21 datasets with ground-truth CNVs: performance depended on dataset size, the
  number and type of CNVs and the reference chosen; callers that use allelic information were more robust on
  large droplet datasets but slower.

## How to run

The code lives in the pack skill `bio-single-cell-cnv-inference`. Invoke that skill; this page adds only the
metadata BRA needs to suggest the method. CPU only. The package lists JAGS 4 as a system requirement
(DESCRIPTION). Design names the reference cell types and the reason for choosing them (D9).

## How to cite

inferCNV of the Trinity CTAT Project. https://github.com/broadinstitute/inferCNV (as the wiki asks).
Bioconductor: Tickle T, et al. infercnv. doi:10.18129/B9.bioc.infercnv
