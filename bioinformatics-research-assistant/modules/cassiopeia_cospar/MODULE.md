# Cassiopeia / Startle / CoSpar

BRA pointer module (code in pack skill bio-single-cell-lineage-tracing)

Stage: S11 Cancer Genomics: CNV, Somatic Mutations & Clonal Lineage. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

Builds single-cell lineage trees from CRISPR-Cas9 lineage-tracing barcodes (Cassiopeia, Startle) and joins
clonal barcodes with transcriptomes to infer fate maps between time points (CoSpar).

Question types: clonal_cnv, trajectory_fate.

Natural next steps (extensions, not answers): `cellrank2`, `moscot`.

## Tools in this module

- **Cassiopeia** (primary): pipeline and tree solvers for CRISPR-Cas9 lineage-tracing data (greedy, ILP, hybrid,
  neighbour joining). Python, MIT, https://github.com/YosefLab/Cassiopeia. The ILP solver needs Gurobi
  (optional).
- **Startle**: most parsimonious tree under the star homoplasy model for CRISPR-Cas9 lineage tracing. MIT,
  https://github.com/raphael-group/startle. Paper: Sashittal et al., Cell Systems 2023,
  doi:10.1016/j.cels.2023.11.005.
- **CoSpar**: joins clonal barcodes with transcriptomes to infer a transition map and early fate bias between
  time points. Python, MIT, https://pypi.org/project/cospar/. Paper: Wang et al., Nature Biotechnology 2022,
  doi:10.1038/s41587-022-01209-1.

## Input contract

- lineage_barcodes_or_mtdna
- log1p_matrix

## Output contract

- clonal_lineage_trees
- transition_maps

## When not to use

- Needs experimental lineage barcodes (CRISPR scars or static expressed barcodes) or high-coverage mitochondrial
  variant calls; it cannot run on expression alone.
- Barcode dropout and repeated identical edits (homoplasy) distort trees; report the missing-data rate per cell.
- A clone that is small or sampled at one time point gives weak fate evidence.
- The Cassiopeia ILP solver needs Gurobi (optional; Cassiopeia README).

## Author decisions (these win)

- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.

## Evidence

- Method paper (Cassiopeia): Jones MG, et al. Inference of single-cell phylogenies from lineage tracing data
  using Cassiopeia. Genome Biology 2020. doi:10.1186/s13059-020-02000-8 (PMID 32290857). Crossref type
  journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Startle and CoSpar papers: DOIs above, both Crossref journal-article, opened 2026-12-02.
- Packages: the three package pages returned HTTP 200 on 2026-12-02. Install: `pip install
  git+https://github.com/YosefLab/Cassiopeia@master#egg=cassiopeia-lineage`; `pip install --upgrade cospar`;
  `conda install -c schmidt73 startle`.
- Independent benchmark: none recorded (`benchmark.doi` is empty); the registry's citations are the method
  papers.

## How to run

The code lives in the pack skill `bio-single-cell-lineage-tracing` (Cassiopeia, Startle and CoSpar). Invoke that
skill; this page adds only the metadata BRA needs to suggest the methods. CPU only. A lineage tree or fate map
is an inference from barcodes; state the barcode system, the dropout rate and the number of clones.

## How to cite

Jones MG, et al. Genome Biology 2020. doi:10.1186/s13059-020-02000-8. For CoSpar: Wang S-W, et al. Nature
Biotechnology 2022. doi:10.1038/s41587-022-01209-1. For Startle: Sashittal P, et al. Cell Systems 2023.
doi:10.1016/j.cels.2023.11.005
