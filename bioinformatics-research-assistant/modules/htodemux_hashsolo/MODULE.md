# HTODemux / HashSolo / DemuxEM

BRA pointer module (code in pack skill bio-single-cell-hashing-demultiplexing)

Stage: S01 Read Alignment, Quantification & Demultiplexing. Ecosystem: Hybrid. Evidence level: peer_reviewed.

## What it answers

Three tools for hashed samples (HTO antibodies, MULTI-seq, CellPlex): HTODemux in Seurat, HashSolo in scanpy and
DemuxEM. Each assigns every cell or nucleus to its sample from the hashtag counts and flags droplets that carry
two hashtags as cross-sample doublets.

Question types: any (supporting step).

Natural next steps (extensions): `souporcell`, `scdblfinder`.

## Input contract

- hto_counts
- filtered_counts

## Output contract

- sample_assignments
- hash_doublets

## When not to use

- Unhashed single-sample captures.

## Author decisions (these win)

- None specific to this module. Author decisions still win over any pack skill or registry text.

## Evidence

- Method paper: Stoeckius M, Zheng S, Houck-Loomis B, et al. Cell Hashing with barcoded antibodies enables
  multiplexing and doublet detection for single cell genomics. Genome Biology 2018.
  doi:10.1186/s13059-018-1603-1 (PMID 30567574). Crossref type journal-article, checked 2026-12-02 by
  `tools/verify_evidence.py`.
- Package: https://cran.r-project.org/package=Seurat (HTTP 200 on 2026-12-02). Install:
  `install.packages('Seurat')`.
- Independent benchmark: doi:10.1093/nargab/lqad086. Howitt et al., NAR Genomics and Bioinformatics 2023
  compared seven HTO demultiplexers (including HTODemux and HashSolo) against genetic ground truth: all
  performed similarly on high-quality hashing data; methods that assume a bimodal count distribution did poorly
  on lower-quality data.
- Notes: Combined id of three tools. Paper is the Cell Hashing paper (Stoeckius et al. 2018), which introduced
  the hashing method behind Seurat's HTODemux. HashSolo: paper doi:10.1016/j.cels.2020.05.010 (Bernstein et al.,
  Cell Systems 2020; the scanpy function scanpy.external.pp.hashsolo asks users to cite it); package URL
  https://pypi.org/project/scanpy/. DemuxEM: paper doi:10.1038/s41467-019-10756-2 (Gaublomme et al., Nature
  Communications 2019); package URL https://pypi.org/project/demuxEM/ (HTTP 200). DemuxEM was not part of the
  Howitt benchmark's seven tools as listed in its abstract.

## How to run

The code lives in the pack skill `bio-single-cell-hashing-demultiplexing`. Invoke that skill; this page adds
only the metadata BRA needs to suggest the method. Hashing finds only doublets between different samples; a
transcriptome-based doublet call (scDblFinder) still runs afterwards.

## How to cite

Stoeckius M, Zheng S, Houck-Loomis B, et al. Cell Hashing with barcoded antibodies enables multiplexing and
doublet detection for single cell genomics. Genome Biology 2018. doi:10.1186/s13059-018-1603-1
