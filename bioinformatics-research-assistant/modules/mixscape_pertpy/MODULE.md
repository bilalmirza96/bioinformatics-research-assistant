# Mixscape / pertpy (scverse)

BRA pointer module (code in pack skill bio-single-cell-perturb-seq)

Stage: S12 Perturbation Modeling, In-Silico Screening & Virtual Cells. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Perturb-seq analysis toolkit: Mixscape separates cells that carry a guide but show no perturbation effect from
truly perturbed cells; pertpy also measures distances between perturbations (E-distance) and organises
perturbation metadata.

Question types: perturbation_response.

Natural next steps (extensions, not answers): `pseudobulk_deseq2_edger`, `decoupler`, `linear_pert_baseline`,
`gears`.

## Tools in this module

- **pertpy** (primary): scverse framework for perturbation analysis in Python: guide assignment, Mixscape,
  perturbation distances (E-distance and others), differential expression and composition interfaces.
  https://pypi.org/project/pertpy/. Licence: the LICENSE file is MIT; pyproject.toml also carries an Apache
  classifier.
- **Mixscape**: classifies cells that carry a guide as perturbed or non-perturbed (escaping) from their
  perturbation signature relative to non-targeting controls. First released in Seurat (R); pertpy holds a Python
  version. Paper: Papalexi et al., Nature Genetics 2021, doi:10.1038/s41588-021-00778-2 (PMID 33649593; Crossref
  journal-article, opened 2026-12-02).

## Input contract

- raw_counts
- sgrna_assignments

## Output contract

- escaping_cell_filter
- perturbation_distances

## When not to use

- Needs guide assignments per cell and non-targeting control cells.
- It describes measured perturbations; it does not predict unseen ones.
- Mixscape classes depend on how many differentially expressed genes a perturbation has; weak perturbations are
  mostly called non-perturbed.
- Cells with several guides or doublets must be handled before classification.

## Author decisions (these win)

- Author decision (module batch brief 2026-12-02; BRA lint S2): QC filtering runs before normalization.
- Author decision (module batch brief 2026-12-02; BRA lint S9, L029): differential expression between conditions
  is tested at the donor level, by pseudobulk or a donor-level mixed model, never by a cell-level test across
  conditions.
- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.

## Evidence

- Method paper (pertpy; the citation its README asks for): Heumos L, et al. Pertpy: an end-to-end framework for
  perturbation analysis. Nature Methods 2026 (online 2025). doi:10.1038/s41592-025-02909-7 (PMID 41476114).
  Crossref type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/pertpy/ (HTTP 200 on 2026-12-02). Install: `pip install pertpy` (extras such
  as `pertpy[de]` for differential expression).
- Independent benchmark: none recorded (`benchmark.doi` is empty); the registry's citations are the method
  papers.

## How to run

The code lives in the pack skill `bio-single-cell-perturb-seq` (Mixscape and pertpy). Invoke that skill; this
page adds only the metadata BRA needs to suggest the methods. CPU only. Differential expression between
perturbations follows BRA's replicate rule (see Author decisions).

## How to cite

Heumos L, et al. Nature Methods 2026. doi:10.1038/s41592-025-02909-7. For Mixscape: Papalexi E, et al. Nature
Genetics 2021. doi:10.1038/s41588-021-00778-2
