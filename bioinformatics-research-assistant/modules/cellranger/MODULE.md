# 10x Cell Ranger / Cell Ranger ARC

BRA module (own; code from https://github.com/10XGenomics/cellranger)

Stage: S01 Read Alignment, Quantification & Demultiplexing. Ecosystem: CLI. Evidence level: peer_reviewed.

## What it answers

Cell Ranger is 10x Genomics' own pipeline for Chromium data: 3' and 5' gene expression, feature barcodes, V(D)J
and Flex. `cellranger count` returns a BAM file and the unfiltered and filtered count matrices of one sample.
Cell Ranger ARC is the multiome (RNA + ATAC) counterpart. CPU only.

Question types: any (supporting step).

Natural next steps (extensions): `cellbender`, `souporcell`, `soupx`, `dropletqc_miqc`.

## Input contract

- raw_fastq
- 10x_reference

## Output contract

- unfiltered_droplets
- filtered_counts
- aligned_bam

## When not to use

- Non-10x chemistries.
- The licence is not open source: use only with 10x Genomics products or data from them; no redistribution
  (repository LICENSE).
- Flex (probe-based) samples use cellranger multi, not cellranger count (source text).
- Slower than STARsolo or alevin-fry by the registry's account; Bruning et al. 2022 report strong runtime
  differences between mappers.

## Author decisions (these win)

- None specific to this module. Author decisions still win over any pack skill or registry text.

## Evidence

- Method paper: Zheng GXY, Terry JM, Belgrader P, et al. Massively parallel digital transcriptional profiling of
  single cells. Nature Communications 2017. doi:10.1038/ncomms14049 (PMID 28091601). Crossref type
  journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://github.com/10XGenomics/cellranger (HTTP 200 on 2026-12-02). Install: `Download the supported
  release binaries from https://www.10xgenomics.com/support/software/cell-ranger/downloads (repository README);
  there is no pip, conda or CRAN package.`.
- Independent benchmark: doi:10.1093/gigascience/giac001. Bruning et al., GigaScience 2022 compared Cell Ranger
  6, STARsolo, Kallisto, Alevin and Alevin-fry on three 10x datasets: STARsolo, Cell Ranger 6, Alevin-fry and
  Alevin gave similar gene sets and runtimes differed strongly; Kallisto reported the most cells, with extra
  low-content cells and likely mapping artefacts.
- Notes: Combined id: Cell Ranger and Cell Ranger ARC (multiome). Paper: Zheng et al. 2017, the 10x Chromium
  paper commonly cited for Cell Ranger; the opened sources (repository README, LICENSE, command-line source) do
  not name a paper to cite, and the 10x documentation site refused automated reading (bot checkpoint, HTTP 429)
  on 2026-12-02, so 10x's own citation guidance and its count tutorial were NOT opened. The example is built
  from the repository's command-line definition of `cellranger count` (lib/rust/cr_wrap/src) and must be checked
  against the 10x documentation before a run. Cell Ranger ARC: no separate paper or package page was opened.
  Compiled with Python but not run.

## How to run

`example.py` in this folder calls `cellranger count` through `subprocess` with the arguments its command-line
definition marks as required, then loads the two matrices with scanpy. **The 10x documentation site could not be
opened by the build agent (bot checkpoint), so read the 10x tutorial for your version before a run.** Compiled
with Python but not run.

Code source: https://github.com/10XGenomics/cellranger, retrieved 2026-12-02. Upstream licence: 10x Genomics
licence (repository LICENSE file; not open source): internal use only, in connection with 10x Genomics products
or data generated with them; no redistribution or sublicensing.

## How to cite

Zheng GXY, Terry JM, Belgrader P, et al. Massively parallel digital transcriptional profiling of single cells.
Nature Communications 2017. doi:10.1038/ncomms14049
