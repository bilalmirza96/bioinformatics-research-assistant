# GLUE (scglue)

BRA pointer module (code in pack skill bio-single-cell-multimodal-integration)

Stage: S13 Single-Cell Multi-Omics (ATAC, CITE-seq, TCR/BCR, Long-Read). Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Integrates unpaired single-cell RNA and ATAC (or methylation) data through a prior graph that links genes to
regulatory regions, and infers regulatory links; use when the modalities come from different cells.

GLUE (package `scglue`): graph-linked variational autoencoders, one per modality, tied by a guidance graph of
gene-to-peak links.

Question types: multiomic_regulation.

Natural next steps (extensions): `scenic_plus`, `celloracle`, `snapatac2_archr_signac`.

## Input contract

- RNA AnnData with raw counts in a layer; ATAC AnnData with a peak matrix (raw counts).
- A guidance graph linking genes to peaks (built by scglue from a gene annotation).
- Cell-type or batch labels are optional.

## Output contract

- Joint cell embedding of both modalities; feature embeddings for regulatory inference.

## When not to use

- Not needed when paired 10x Multiome is available (use MultiVI/WNN instead).

## Author decisions (these win)

- Author decision 2026-12-02 (brief): count models take raw counts. GLUE models raw counts with a negative
  binomial (GLUE tutorial, docs/training.ipynb: configure_dataset(rna, "NB", use_layer="counts")).

## Evidence

- Method paper: Cao Z-J, Gao G. Multi-omics single-cell data integration and regulatory inference with
  graph-linked embedding. Nature Biotechnology 2022. doi:10.1038/s41587-022-01284-4 (PMID 35501393). Crossref
  type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/scglue/ (HTTP 200 on 2026-12-02). Install: `pip install scglue  # or: conda
  install -c conda-forge -c bioconda scglue`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's own citation, kept as a lead
  only: Cao & Gao Nat Biotechnol 2022.
- Notes: Install commands from the GLUE README (https://github.com/gao-lab/GLUE), opened 2026-12-02. Lead only,
  not recorded as a benchmark: Liu et al., Nat Methods 2025, doi:10.1038/s41592-025-02856-3 (multitask benchmark
  of multimodal integration methods); its abstract names no ranking and the full text was not read.

## How to run

The code lives in the pack skill `bio-single-cell-multimodal-integration`. Invoke that skill; this page adds
only the metadata BRA needs to suggest the method. Design records a reason for every setting (D9). GPU
recommended (the README offers a `pytorch-gpu` install).

## How to cite

Cao Z-J, Gao G. Nat Biotechnol 2022. doi:10.1038/s41587-022-01284-4
