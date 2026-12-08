# MultiVI / PeakVI (scvi-tools)

BRA pointer module (code in pack skill scvi-tools)

Stage: S13 Single-Cell Multi-Omics (ATAC, CITE-seq, TCR/BCR, Long-Read). Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Learns a joint latent space for paired 10x Multiome (RNA + ATAC) and mixes in RNA-only or ATAC-only cells
(MultiVI); PeakVI models scATAC alone. Use for batch-aware RNA + ATAC integration.

Tools under this id:

- MultiVI: joint model of RNA and ATAC that also takes RNA-only and ATAC-only cells.
- PeakVI: model of scATAC peak accessibility alone.

Question types: multiomic_regulation.

Natural next steps (extensions): `scenic_plus`, `snapatac2_archr_signac`, `scib_metrics`.

## Input contract

- Raw RNA counts and a raw ATAC peak matrix (peaks called on a shared peak set across batches).
- A batch key; modality of each cell for mixed paired and unpaired data.

## Output contract

- Joint latent space; imputed expression and accessibility; differential accessibility (PeakVI).

## When not to use

- Requires GPU; check peak-calling harmonization across batches.

## Author decisions (these win)

- Author decision 2026-12-02 (brief; scvi-tools docs): scVI-family models take raw counts (layer="counts").
  Enforced by BRA lint S8.

## Evidence

- Method paper: Ashuach T, et al. MultiVI: deep generative model for the integration of multimodal data. Nature
  Methods 2023. doi:10.1038/s41592-023-01909-9 (PMID 37386189). Crossref type journal-article, checked
  2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/scvi-tools/ (HTTP 200 on 2026-12-02). Install: `pip install -U scvi-tools`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's own citation, kept as a lead
  only: Ashuach et al. Nat Methods 2023; sc-best-practices 2026.
- Notes: Combined id (two models in one package). paper is MultiVI. PeakVI: doi:10.1016/j.crmeth.2022.100182
  (Ashuach et al., Cell Reports Methods 2022, PMID 35475224; Crossref journal-article, opened 2026-12-02); same
  package, https://pypi.org/project/scvi-tools/. GPU recommended. Official tutorials: scverse/scvi-tutorials
  multimodal/MultiVI_tutorial.ipynb and atac/PeakVI.ipynb. Lead only: Liu et al., Nat Methods 2025,
  doi:10.1038/s41592-025-02856-3; its abstract names no ranking.

## How to run

The code lives in the pack skill `scvi-tools`. Invoke that skill; this page adds only the metadata BRA needs to
suggest the method. Design records a reason for every setting (D9). GPU recommended. Seed with
`scvi.settings.seed = 42`.

## How to cite

Ashuach T, et al. Nat Methods 2023. doi:10.1038/s41592-023-01909-9 (MultiVI). Ashuach T, et al. Cell Rep Methods
2022. doi:10.1016/j.crmeth.2022.100182 (PeakVI).
