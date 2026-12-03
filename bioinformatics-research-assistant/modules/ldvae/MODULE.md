# LDVAE (Linearly Decoded VAE)

BRA module (own; code from not yet recorded)

Stage: S05 Batch Correction, Atlas Integration & Query-to-Reference Mapping. Ecosystem: Python. Evidence level: unverified.

## What it answers

Interpretable VAE where each latent factor maps linearly to gene co-expression programs; strong biology conservation with HVG + n_latent=30, n_layers=2.

Question types: atlas_mapping.

## Input contract

- raw_counts
- batch_key

## Output contract

- integrated_latent_space
- interpretable_gene_loadings

## When not to use

- Lower reconstruction accuracy than nonlinear scVI on extreme batch shifts.

## Evidence

Not yet verified. The registry's own citation, kept as a lead only: Svensson et al. Bioinformatics 2020; Kassab et al. bioRxiv 2026.02.10.705093 (Posted Feb 12, 2026, doi:10.64898/2026.02.10.705093).

## How to run

Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this module. To finish it: record `code_source` (official vignette, tutorial or README), the licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run `tools/verify_evidence.py` and `tools/build_catalog.py`.

## How to cite

Not recorded until `paper.doi` is verified on Crossref.
