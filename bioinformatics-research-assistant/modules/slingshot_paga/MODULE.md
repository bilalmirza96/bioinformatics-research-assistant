# Slingshot / PAGA / Monocle 3

BRA pointer module (code in pack skill bio-single-cell-trajectory-inference)

Stage: S09 Trajectory Inference, RNA Velocity & Optimal Transport Fate Mapping. Ecosystem: Hybrid. Evidence
level: peer_reviewed.

## What it answers

Orders cells along lineages from clusters and a low-dimensional space: PAGA for the coarse graph of cluster
connections, Slingshot for smooth lineage curves, Monocle 3 for large branching graphs.

Three tools under one id: Slingshot (R), PAGA (Python, inside scanpy) and Monocle 3 (R).

Question types: trajectory_fate.

Extensions a researcher would run next: `cellrank2`, `palantir_cytotrace2`.

## Input contract

- integrated_latent_space
- cluster_labels

## Output contract

- pseudotime
- lineage_curves

## When not to use

- Never force a trajectory onto disconnected mature cell types without biological continuity evidence.

## Author decisions (these win)

- None recorded for this module.

## Evidence

- Method paper: Slingshot: cell lineage and pseudotime inference for single-cell transcriptomics. BMC Genomics
  2018. doi:10.1186/s12864-018-4772-0 (PMID 29914354). Crossref type journal-article, checked 2026-12-02 by
  `tools/verify_evidence.py`.
- Package: https://bioconductor.org/packages/release/bioc/html/slingshot.html (HTTP 200 on 2026-12-02). Install:
  `BiocManager::install("slingshot")`.
- Independent benchmark: doi:10.1038/s41587-019-0071-9 (Crossref record and PubMed abstract opened 2026-12-02).
  45 trajectory methods on 110 real and 229 synthetic datasets: tools are complementary and the choice should
  depend mostly on dataset dimensions and trajectory topology (Saelens 2019, abstract).
- Other tools: PAGA doi:10.1186/s13059-019-1663-x and Monocle 3 doi:10.1038/s41586-019-0969-x, both Crossref
  type journal-article, opened 2026-12-02. Monocle 3 page: https://cole-trapnell-lab.github.io/monocle3/ (HTTP
  200).

## How to run

The code lives in the pack skill `bio-single-cell-trajectory-inference` (it covers Slingshot, PAGA and Monocle
3). Invoke that skill; this page adds only the metadata BRA needs to suggest the method. Record the start
cluster and its reason in the design (D9).

## How to cite

- Street K, Risso D, Fletcher RB, et al. Slingshot: cell lineage and pseudotime inference for single-cell
  transcriptomics. BMC Genomics 2018;19:477. doi:10.1186/s12864-018-4772-0
- PAGA (if used): Wolf FA, et al. Genome Biol 2019;20:59. doi:10.1186/s13059-019-1663-x
- Monocle 3 (if used): Cao J, et al. Nature 2019;566:496-502. doi:10.1038/s41586-019-0969-x

## Permutation checks

PAGA connectivity is a display weight capped at one. If the shuffled 95th percentile reaches one,
a strict greater-than test on that scale cannot pass. Keep Scanpy's display graph intact.
For v1.2 connectivity, compare the uncapped observed-to-expected edge ratio on both sides
using the same binary neighbor graph, group sizes and randomization scheme. Recalculate the
denominator after each shuffle. Preserve ties in the upper tail and use the plus-one correction
for Monte Carlo p-values. Check a planted enriched edge and a complete graph with ties.
Test studies separately. Random mixing is a demanding null for separated clusters.
A failed enrichment test alone cannot exclude a biological transition.

The experimental [Slingshot adapter](../slingshot/MODULE.md) returns lineage weights for
[tradeSeq](../tradeseq/MODULE.md). Check branch support before using a curve for annotation.
