# alevin-fry / simpleaf (piscem)

BRA module (own; code from https://combine-lab.github.io/alevin-fry-tutorials/2023/simpleaf-piscem/)

Stage: S01 Read Alignment, Quantification & Demultiplexing. Ecosystem: CLI. Evidence level: peer_reviewed.

## What it answers

alevin-fry, run through its wrapper simpleaf with the piscem mapper, maps droplet scRNA-seq reads and counts
UMIs per gene and cell with little memory. With a spliced+intronic (splici) index it returns spliced, unspliced
and ambiguous counts. It writes no BAM file. CPU only.

Question types: any (supporting step).

Natural next steps (extensions): `cellbender`, `dropletqc_miqc`, `scvelo_velovi`.

## Input contract

- raw_fastq
- splici_index

## Output contract

- unfiltered_droplets
- spliced_unspliced_counts

## When not to use

- A later step needs a coordinate-sorted BAM (variant calling, souporcell, Vireo, Numbat, SComatic).
- Index building on a networked file system is very slow; use a local disk for the output and working folders
  (simpleaf README).
- piscem needs a raised open-file limit (ulimit -n 2048; simpleaf README).

## Author decisions (these win)

- None specific to this module. Author decisions still win over any pack skill or registry text.

## Evidence

- Method paper: He D, Zakeri M, Sarkar H, et al. Alevin-fry unlocks rapid, accurate and memory-frugal
  quantification of single-cell RNA-seq data. Nature Methods 2022. doi:10.1038/s41592-022-01408-3 (PMID
  35277707). Crossref type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://github.com/COMBINE-lab/simpleaf (HTTP 200 on 2026-12-02). Install: `conda create -n af -y -c
  bioconda -c conda-forge simpleaf`.
- Independent benchmark: doi:10.1093/gigascience/giac001. Bruning et al., GigaScience 2022 compared Cell Ranger
  6, STARsolo, Kallisto, Alevin and Alevin-fry on three 10x datasets: STARsolo, Cell Ranger 6, Alevin-fry and
  Alevin gave similar gene sets and runtimes differed strongly; Kallisto reported the most cells, with extra
  low-content cells and likely mapping artefacts.
- Notes: Combined id: alevin-fry, its wrapper simpleaf and the mapper piscem. Paper is the one the alevin-fry
  README asks users to cite. Further package URLs: https://github.com/COMBINE-lab/alevin-fry and
  https://github.com/COMBINE-lab/piscem (both HTTP 200); no separate paper was opened for simpleaf or piscem.
  Example follows the simpleaf quickstart tutorial that the alevin-fry README links; compiled with Python but
  not run (simpleaf is not installed on the build machine). A second benchmark opened: You et al., Genome
  Biology 2021, doi:10.1186/s13059-021-02552-3 (10 preprocessing workflows; the choice of workflow mattered less
  than later steps).

## How to run

`example.py` in this folder calls the documented commands (`simpleaf set-paths`, `simpleaf index`, `simpleaf
quant`) through `subprocess`, then loads `af_quant/quants.h5ad` with scanpy, as the simpleaf quickstart tutorial
shows. `--unfiltered-pl` keeps every barcode on the permit list, so the result is an unfiltered droplet matrix.
Compiled with Python but not run (simpleaf is not installed on the build machine).

Code source: https://combine-lab.github.io/alevin-fry-tutorials/2023/simpleaf-piscem/, retrieved 2026-12-02.
Upstream licence: BSD 3-Clause (LICENSE files of COMBINE-lab/simpleaf and COMBINE-lab/alevin-fry)

## How to cite

He D, Zakeri M, Sarkar H, et al. Alevin-fry unlocks rapid, accurate and memory-frugal quantification of
single-cell RNA-seq data. Nature Methods 2022. doi:10.1038/s41592-022-01408-3
