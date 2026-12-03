# kallisto | bustools (kb-python)

BRA module (own; code from https://github.com/pachterlab/kb_python)

Stage: S01 Read Alignment, Quantification & Demultiplexing. Ecosystem: CLI. Evidence level: peer_reviewed.

## What it answers

kb-python wraps kallisto and bustools: `kb ref` builds a pseudoalignment index and `kb count` returns an
unfiltered count matrix for the named assay. It is fast and light and writes no BAM file. CPU only.

Question types: any (supporting step).

Natural next steps (extensions): `cellbender`, `dropletqc_miqc`, `scvelo_velovi`.

## Input contract

- raw_fastq
- transcriptome_index

## Output contract

- unfiltered_droplets
- spliced_unspliced_counts

## When not to use

- A later step needs a BAM file (variant calling, souporcell, Vireo).
- Probe-based 10x Flex data (registry).
- Bruning et al. 2022: Kallisto reported the most cells, with an excess of low-content cells and extra genes
  that are likely mapping artefacts; apply cell calling and QC with care.
- The README's kb sweep is an ambient-removal step; in BRA it may run only after doublet detection.

## Author decisions (these win)

- Author decision 2026-11-29 (restated 2026-12-02, A2): doublet detection runs before SoupX or DecontX;
  CellBender may run first on the raw droplet matrix. Enforced by BRA lint S16. This overrides the pack order
  and any registry text that calls the order an open conflict.

## Evidence

- Method paper: Melsted P, Booeshaghi AS, Liu L, et al. Modular, efficient and constant-memory single-cell
  RNA-seq preprocessing. Nature Biotechnology 2021. doi:10.1038/s41587-021-00870-2 (PMID 33795888). Crossref
  type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/kb-python/ (HTTP 200 on 2026-12-02). Install: `pip install kb-python`.
- Independent benchmark: doi:10.1093/gigascience/giac001. Bruning et al., GigaScience 2022 compared Cell Ranger
  6, STARsolo, Kallisto, Alevin and Alevin-fry on three 10x datasets: STARsolo, Cell Ranger 6, Alevin-fry and
  Alevin gave similar gene sets and runtimes differed strongly; Kallisto reported the most cells, with extra
  low-content cells and likely mapping artefacts.
- Notes: Paper is the one the kb-python README names first (Melsted, Booeshaghi et al. 2021). The README's Cite
  section also lists the kb-python protocol paper; its journal version is doi:10.1038/s41596-024-01057-0 (Nature
  Protocols 2024, opened on Crossref). Example follows the README (kb ref, kb count); compiled with Python but
  not run. The nascent/mature (spliced and unspliced) workflow is in the kallisto tutorials, which were not
  opened, so the example does not show it.

## How to run

`example.py` in this folder calls `kb ref` and `kb count` through `subprocess` as the README shows, with
`--h5ad`, then loads `counts_unfiltered/adata.h5ad`. The README's `kb sweep` (ambient removal) is not called: in
BRA an ambient step runs only after doublet detection. Compiled with Python but not run.

Code source: https://github.com/pachterlab/kb_python, retrieved 2026-12-02. Upstream licence: BSD 2-Clause
(kb_python LICENSE file)

## How to cite

Melsted P, Booeshaghi AS, Liu L, et al. Modular, efficient and constant-memory single-cell RNA-seq
preprocessing. Nature Biotechnology 2021. doi:10.1038/s41587-021-00870-2
