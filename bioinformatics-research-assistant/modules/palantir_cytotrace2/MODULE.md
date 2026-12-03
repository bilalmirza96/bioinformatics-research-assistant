# Palantir / CytoTRACE 2

BRA module (own; code from https://github.com/dpeerlab/Palantir)

Stage: S09 Trajectory Inference, RNA Velocity & Optimal Transport Fate Mapping. Ecosystem: Hybrid. Evidence
level: peer_reviewed.

## What it answers

Palantir gives pseudotime, fate probabilities and entropy from a chosen start cell; CytoTRACE 2 predicts
developmental potency per cell and can support the choice of the start.

Two tools under one id. Palantir (Python) orders cells from a start cell and gives fate probabilities. CytoTRACE
2 (R and Python) predicts a potency score and a potency category per cell with a trained deep-learning model.

Question types: trajectory_fate.

Extensions a researcher would run next: `cellrank2`, `moscot`.

## Input contract

- pca_embedding_or_counts

## Output contract

- pseudotime
- differentiation_potency

## When not to use

- Palantir requires selecting a biologically valid root cell.
- CytoTRACE 2 is licensed for non-commercial use only (Stanford Non-Commercial Software License Agreement).
- CytoTRACE 2 input must be raw or CPM/TPM counts, not log-transformed (CytoTRACE 2 README).
- Palantir takes one modality's continuous manifold; do not run it across disconnected cell types.

## Author decisions (these win)

- Author decision (module batch brief 2026-12-02; BRA lint S2): QC filtering runs before normalization.

## Evidence

- Method paper: Characterization of cell fate probabilities in single-cell data with Palantir. Nature
  Biotechnology 2019. doi:10.1038/s41587-019-0068-4 (PMID 30899105). Crossref type journal-article, checked
  2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/palantir/ (HTTP 200 on 2026-12-02). Install: `pip install palantir`.
- Crossref lists an Author Correction to the Palantir paper: doi:10.1038/s41587-019-0282-0 (opened 2026-12-02).
- Second tool, CytoTRACE 2: doi:10.1038/s41592-025-02857-2 (PMID 41145665), Crossref type journal-article,
  opened 2026-12-02. Package https://github.com/digitalcytometry/cytotrace2 (HTTP 200).
- Independent benchmark: none recorded (`benchmark.doi` is empty).

## How to run

`example.py` in this folder has two independent parts. Part 1 follows the Palantir sample notebook: normalize,
log transform, PCA, `run_diffusion_maps`, `determine_multiscale_space`, `run_palantir` from a start cell (seed
42). Part 2 is the CytoTRACE 2 Python call from its README on a genes-by-cells text file of counts that are not
log-transformed (seed 42). Palantir is CPU only. CytoTRACE 2 runs a trained model that ships with the package;
its README does not mention a GPU, and it is installed from a git clone into its own conda environment.
CytoTRACE 2 is licensed for non-commercial use only. Syntax-checked, not run (neither package is installed on
the build machine).

Code source: https://github.com/dpeerlab/Palantir, retrieved 2026-12-02. Upstream licence: MIT (Palantir
LICENSE). CytoTRACE 2 is under the Stanford Non-Commercial Software License Agreement: non-commercial use only.

## How to cite

- Setty M, Kiseliovas V, Levine J, Gayoso A, Mazutis L, Pe'er D. Characterization of cell fate probabilities in
  single-cell data with Palantir. Nat Biotechnol 2019;37:451-460. doi:10.1038/s41587-019-0068-4
- CytoTRACE 2 (if used): Kang M, et al. Improved reconstruction of single-cell developmental potential with
  CytoTRACE 2. Nat Methods 2025;22:2258-2263. doi:10.1038/s41592-025-02857-2
