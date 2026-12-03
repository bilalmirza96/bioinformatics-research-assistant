# NicheCompass

BRA module (own; code from https://github.com/Lotfollahi-lab/nichecompass)

Stage: S14 Spatial Transcriptomics & Cross-Modal Tissue Architecture. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Learns cell niches from a spatial neighbour graph with a latent space whose axes are prior gene programs
(ligand-receptor, metabolite, combined interaction); use to find niches and name the communication programs that
mark them.

Tools under this id:

- NicheCompass: graph deep-learning model. Cells are embedded from their spatial neighbourhood into a latent
  space whose axes are prior gene programs; clustering that space gives niches.
- THREADS: the registry named it next to NicheCompass. No spatial-niche method of that name could be identified
  on 2026-12-02, so it is not part of this module.

Question types: spatial_niche, cell_communication.

Natural next steps (extensions): `squidpy`, `banksy_stagate_graphst`, `liana_plus`, `nichenet_multinichenet`.

## Input contract

- One AnnData at cell resolution (or near it) with raw counts in `layers["counts"]` and coordinates in
  `obsm["spatial"]`.
- Species (human or mouse) for the prior gene programs; the MEBOCOST files from the repository's
  `data/gene_programs` folder.
- Visium HD: segment or aggregate the 2 um bins first.

## Output contract

- Niche label per cell (Leiden on the latent space), the latent embedding, active gene programs, and enriched
  gene programs per niche with log Bayes factors.

## When not to use

- Needs cell-resolution or near cell-resolution spatial data with raw counts and coordinates; segment or
  aggregate Visium HD 2 um bins first.
- Several slides: check sample alignment and batch mixing before reading niches across samples.
- Gene programs are prior knowledge (OmniPath, NicheNet, MEBOCOST); an active program is a hypothesis about
  communication, not proof of it.
- The authors recommend a GPU; Apple silicon and multi-GPU training are not supported (installation guide).

## Author decisions (these win)

- Author decision 2026-12-02 (brief; scvi-tools docs): NicheCompass, like scVI-family models, takes raw counts
  (layer="counts"). (tutorial: counts_key="counts").
- BRA lint S15 (review 2026-11-29; restated in the 2026-12-02 build brief): spot deconvolution never runs on raw
  2 um Visium HD bins; aggregate bins (8 or 16 um) or segment them into cells first.

## Evidence

- Method paper: Birk S, et al. Quantitative characterization of cell niches in spatially resolved omics data.
  Nature Genetics 2025. doi:10.1038/s41588-025-02120-6 (PMID 40102688). Crossref type journal-article, checked
  2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/nichecompass/ (HTTP 200 on 2026-12-02). Install: `pip install nichecompass
  # after PyTorch, PyG, torch_scatter and torch_sparse, as the installation guide says`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's own citation, kept as a lead
  only: Birk et al. Nat Genet 2025 (NicheCompass); emerging spatial niche models 2025-2026.
- Notes: The registry name was 'NicheCompass / THREADS'. No spatial-niche method named THREADS could be
  identified (web search 2026-12-02 found none), so this module covers NicheCompass only and the id is kept.
  Example follows docs/tutorials/notebooks/mouse_cns_single_sample.ipynb; parsed with Python but not run
  (nichecompass is not installed on the build machine). No independent benchmark found. Python 3.10 per the
  installation guide.

## How to run

`example.py` in this folder follows the official single-sample tutorial
(`docs/tutorials/notebooks/mouse_cns_single_sample.ipynb`): prior gene programs, spatial graph, model training,
niches, differential gene programs. Seed 42. GPU: recommended by the authors; Apple silicon and multi-GPU
training are not supported. Model download: none (the model is trained on your data); OmniPath and NicheNet
networks are fetched on first use. The example was parsed with Python and passes `bra_gate.py lint`; it was not
run (nichecompass is not installed on the build machine). Code source:
https://github.com/Lotfollahi-lab/nichecompass, retrieved 2026-12-02. Upstream licence: BSD-3-Clause (LICENSE
file; GitHub licence field).

## How to cite

Birk S, et al. Nat Genet 2025. doi:10.1038/s41588-025-02120-6
