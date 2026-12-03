# STARsolo

BRA pointer module (code in pack skill bio-read-alignment-star-alignment)

Stage: S01 Read Alignment, Quantification & Demultiplexing. Ecosystem: CLI. Evidence level: preprint.

## What it answers

STARsolo is the single-cell mode of the STAR aligner. It maps droplet reads to the genome, corrects barcodes and
UMIs, and returns count matrices, optionally with spliced and unspliced counts, plus a BAM file. Use it as an
open-source replacement for Cell Ranger. CPU only; needs a large amount of RAM for the genome index.

Question types: any (supporting step).

Natural next steps (extensions): `cellbender`, `souporcell`, `dropletqc_miqc`, `scvelo_velovi`.

## Input contract

- raw_fastq
- reference_genome

## Output contract

- unfiltered_droplets
- spliced_unspliced_counts
- aligned_bam

## When not to use

- Starting from pre-computed count matrices/.h5ad; low-RAM machines (<32 GB).

## Author decisions (these win)

- None specific to this module. Author decisions still win over any pack skill or registry text.

## Evidence

- Method paper: Kaminow B, Yunusov D, Dobin A. STARsolo: accurate, fast and versatile mapping/quantification of
  single-cell and single-nucleus RNA-seq data. bioRxiv 2021. doi:10.1101/2021.05.05.442755. Crossref type
  posted-content, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://github.com/alexdobin/STAR (HTTP 200 on 2026-12-02). Install: `Download a release from
  https://github.com/alexdobin/STAR/releases and run `make STAR` in STAR/source (README); pre-compiled
  executables are in the repository's bin folder.`.
- Independent benchmark: doi:10.1093/gigascience/giac001. Bruning et al., GigaScience 2022 compared Cell Ranger
  6, STARsolo, Kallisto, Alevin and Alevin-fry on three 10x datasets: STARsolo, Cell Ranger 6, Alevin-fry and
  Alevin gave similar gene sets and runtimes differed strongly; Kallisto reported the most cells, with extra
  low-content cells and likely mapping artefacts.
- Notes: Paper is the STARsolo bioRxiv preprint (Kaminow, Yunusov and Dobin 2021); its Crossref record lists no
  journal version and PubMed has no record, so the level is preprint. The STAR README points to the STAR aligner
  paper (PubMed 23104886) instead; that DOI was not opened. The pack skill bio-read-alignment-star-alignment
  covers STAR alignment; check that it shows the --soloType options before relying on it for STARsolo
  (docs/STARsolo.md in the STAR repository).

## How to run

The code lives in the pack skill `bio-read-alignment-star-alignment`. Invoke that skill; this page adds only the
metadata BRA needs to suggest the method. STARsolo options are documented in `docs/STARsolo.md` of the STAR
repository.

## How to cite

Kaminow B, Yunusov D, Dobin A. STARsolo: accurate, fast and versatile mapping/quantification of single-cell and
single-nucleus RNA-seq data. bioRxiv 2021. doi:10.1101/2021.05.05.442755
