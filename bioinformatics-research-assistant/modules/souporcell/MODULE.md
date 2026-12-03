# Souporcell / Vireo

BRA module (own; code from https://github.com/wheaton5/souporcell)

Stage: S01 Read Alignment, Quantification & Demultiplexing. Ecosystem: CLI. Evidence level: peer_reviewed.

## What it answers

souporcell clusters the cells of a pooled capture by genotype, without reference genotypes, calls cross-donor
doublets and estimates the ambient RNA fraction. Vireo does the same task from variant-by-cell allele counts and
can use known donor genotypes. Both need the BAM file. CPU only.

Question types: any (supporting step).

Natural next steps (extensions): `htodemux_hashsolo`, `scdblfinder`.

## Input contract

- aligned_bam
- filtered_counts

## Output contract

- donor_assignments
- genetic_doublets

## When not to use

- Single-donor captures.
- No BAM file (souporcell needs the Cell Ranger BAM and barcodes).
- Clusters are anonymous unless known genotypes are supplied.
- Heavy: up to about 24 GB RAM for human, about twice the BAM size on disk, several hours (souporcell README).
- More than 16 donors: use souporcell3 with k-harmonic means (README).

## Author decisions (these win)

- None specific to this module. Author decisions still win over any pack skill or registry text.

## Evidence

- Method paper: Heaton H, Talman AM, Knights A, et al. Souporcell: robust clustering of single-cell RNA-seq data
  by genotype without reference genotypes. Nature Methods 2020. doi:10.1038/s41592-020-0820-1 (PMID 32366989).
  Crossref type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://github.com/wheaton5/souporcell (HTTP 200 on 2026-12-02). Install: `singularity pull --arch
  amd64 library://wheaton5/souporcell/souporcell:release`.
- Independent benchmark: doi:10.1186/s13059-024-03224-8. Neavin et al., Genome Biology 2024 (Demuxafy) evaluated
  genetic demultiplexing and doublet detecting methods and found that the consensus intersection of several
  methods improved singlet/doublet separation and donor assignment over single methods.
- Notes: Combined id: souporcell and Vireo. Second tool, Vireo: paper doi:10.1186/s13059-019-1865-2 (Huang et
  al., Genome Biology 2019, PMID 31836005); package URL https://pypi.org/project/vireoSNP/ (HTTP 200), install:
  pip install -U vireoSNP; manual at https://github.com/single-cell-genetics/vireo (doc/manual.rst). The
  souporcell README also lists the souporcell3 paper, doi:10.1093/bioinformatics/btag117 (Bioinformatics 2026,
  opened on Crossref). The Demuxafy abstract does not rank single tools; which tools it covered was not checked
  in the full text. The cellsnp-lite manual link in the Vireo docs returned HTTP 404 on 2026-12-02, so the
  genotyping step is named but not shown. Compiled with Python but not run.

## How to run

`example.py` in this folder calls `souporcell_pipeline.py` in the published singularity image through
`subprocess`, as the README shows, then reads `clusters.tsv`. The Vireo commands from its manual are given as
comments (`--randSeed 42`). Compiled with Python but not run.

Code source: https://github.com/wheaton5/souporcell, retrieved 2026-12-02. Upstream licence: MIT (souporcell
LICENSE file). Vireo: Apache License 2.0 (vireo LICENSE file).

## How to cite

Heaton H, Talman AM, Knights A, et al. Souporcell: robust clustering of single-cell RNA-seq data by genotype
without reference genotypes. Nature Methods 2020. doi:10.1038/s41592-020-0820-1
