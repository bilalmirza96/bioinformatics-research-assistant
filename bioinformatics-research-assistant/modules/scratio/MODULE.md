# scRatio (Flow-Based Density Ratio DA)

BRA module (own; code from https://github.com/theislab/scRatio)

Stage: S07 Differential Expression & Compositional/Differential Abundance. Ecosystem: Python. Evidence level:
unverified.

## What it answers

Estimates a per-cell log density ratio between two conditions with one conditional flow-matching model;
exploratory, cell-level, and to be checked against Milo or sccomp.

Question types: composition_change.

Extensions a researcher would run next: `milo`, `sccoda_sccomp`.

## Input contract

- integrated_latent_space
- condition_labels

## Output contract

- cell_level_log_density_ratios

## When not to use

- Emerging method (arXiv Feb 2026); validate findings against Milo / scCODA.
- Returns cell-level log density ratios with no donor-level test and no error control; do not report it as a
  differential abundance test.
- Not on PyPI; installed from a git clone with pinned dependencies (torch 2.5.1, lightning 2.4.0). Training
  needs a GPU in practice (the README trains for 100,000 steps).
- Preprint only; evidence level is unverified in BRA because the arXiv DOI is not on Crossref.

## Author decisions (these win)

- None recorded for this module.

## Evidence

- Method paper: Flow-Based Density Ratio Estimation for Intractable Distributions with Applications in Genomics.
  arXiv 2026. doi:10.48550/arXiv.2602.24201. Evidence level unverified (see below).
- Package: https://github.com/theislab/scRatio (HTTP 200 on 2026-12-02). Install: `git clone
  https://github.com/theislab/scRatio && cd scRatio && pip install -e .`.
- The arXiv DOI is registered with DataCite, not Crossref. The DataCite and arXiv records were opened on
  2026-12-02 (type Preprint). `tools/verify_evidence.py` reads Crossref only, so the level stays `unverified`
  and BRA does not suggest this module as a first choice.
- Independent benchmark: none. The registry tier is author or contested.

## How to run

`example.py` in this folder follows the scRatio README (standard workflow with AnnData) and the density-ratio
cell of the upstream PBMC notebook: one flow-matching model conditioned on donor and condition, then
`estimate_log_density_ratio` for condition against control inside one donor. Needs a GPU in practice (100,000
training steps). Not on PyPI: install from a git clone. Upstream states the licence two ways (LICENSE:
Apache-2.0; README and pyproject: MIT). Syntax-checked, not run. The output is a per-cell description, not a
test: report it as exploratory and confirm any shift with `milo` or `sccoda_sccomp`.

Code source: https://github.com/theislab/scRatio, retrieved 2026-12-02. Upstream licence: Stated two ways
upstream: the LICENSE file is Apache License 2.0; README.md and pyproject.toml say MIT.

## How to cite

- Antipov E, Palma A, Consoli L, Gunnemann S, Dittadi A, Theis FJ. Flow-Based Density Ratio Estimation for
  Intractable Distributions with Applications in Genomics. arXiv:2602.24201 (2026).
  doi:10.48550/arXiv.2602.24201 (preprint)
