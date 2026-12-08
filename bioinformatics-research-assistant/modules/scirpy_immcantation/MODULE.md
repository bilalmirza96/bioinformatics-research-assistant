# scirpy / Dandelion / Immcantation

BRA pointer module (code in pack skill bio-tcr-bcr-analysis-scirpy-analysis)

Stage: S13 Single-Cell Multi-Omics (ATAC, CITE-seq, TCR/BCR, Long-Read). Ecosystem: Hybrid. Evidence level: peer_reviewed.

## What it answers

Defines T- and B-cell clonotypes from single-cell VDJ data and joins them to expression (scirpy, Dandelion);
Immcantation adds B-cell clonal lineage and somatic hypermutation analysis. Use for clonal expansion, sharing
and diversity.

Tools under this id:

- scirpy: TCR and BCR analysis in AnnData/MuData (clonotype definition, expansion, diversity, repertoire
  overlap).
- Dandelion: BCR and TCR preprocessing, clonotype networks and V(D)J-based pseudotime.
- Immcantation (Change-O and related R packages): B-cell clonal assignment, lineage trees and somatic
  hypermutation.

Question types: multiomic_regulation.

Natural next steps (extensions): `totalvi`, `milo`, `sccoda_sccomp`.

## Input contract

- Single-cell V(D)J contig annotations (10x `filtered_contig_annotations.csv` or AIRR tables), from 5' libraries
  with V(D)J enrichment.
- The matching gene-expression AnnData for joint analysis.

## Output contract

- Clonotypes per cell, clonal expansion, diversity and overlap measures, B-cell lineage trees.

## When not to use

- Requires paired 5' VDJ sequencing.

## Evidence

- Method paper: Sturm G, et al. Scirpy: a Scanpy extension for analyzing single-cell T-cell receptor-sequencing
  data. Bioinformatics 2020. doi:10.1093/bioinformatics/btaa611 (PMID 32614448). Crossref type journal-article,
  checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/scirpy/ (HTTP 200 on 2026-12-02). Install: `pip install scirpy`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's own citation, kept as a lead
  only: Sturm et al. Bioinformatics 2020; sc-best-practices 2026.
- Notes: Combined id (three tools). paper is scirpy. Dandelion: doi:10.1038/s41587-023-01734-7 (Suo et al., Nat
  Biotechnol 2023, PMID 37055623), package https://pypi.org/project/sc-dandelion/. Immcantation (Change-O):
  doi:10.1093/bioinformatics/btv359 (Gupta et al., Bioinformatics 2015, PMID 26069265), portal
  https://immcantation.readthedocs.io/. Both DOIs are Crossref journal-article, opened 2026-12-02. The pack also
  has bio-tcr-bcr-analysis-immcantation-analysis for the Immcantation part. Diversity or expansion compared
  between conditions is tested at donor level.

## How to run

The code lives in the pack skill `bio-tcr-bcr-analysis-scirpy-analysis`. Invoke that skill; this page adds only
the metadata BRA needs to suggest the method. Design records a reason for every setting (D9). For the
Immcantation part read the pack skill `bio-tcr-bcr-analysis-immcantation-analysis`. Compare expansion or
diversity between conditions at donor level, not across cells.

## How to cite

Sturm G, et al. Bioinformatics 2020. doi:10.1093/bioinformatics/btaa611 (scirpy). Suo C, et al. Nat Biotechnol
2023. doi:10.1038/s41587-023-01734-7 (Dandelion). Gupta NT, et al. Bioinformatics 2015.
doi:10.1093/bioinformatics/btv359 (Change-O / Immcantation).
