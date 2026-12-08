# MEBOCOST / Compass / scFEA

BRA pointer module (code in pack skill bio-single-cell-metabolite-communication)

Stage: S10 Cell-Cell & Metabolite Communication. Ecosystem: Python. Evidence level: peer_reviewed.

## What it answers

MEBOCOST scores metabolite-mediated communication (enzyme expression in the sender, sensor in the receiver);
Compass (flux balance analysis) and scFEA (graph neural network) estimate metabolic flux states per cell from
expression.

Question types: cell_communication.

Natural next steps (extensions, not answers): `liana_plus`, `decoupler`.

## Tools in this module

- **MEBOCOST** (primary): scores metabolite-mediated communication from enzyme expression in sender cells and
  sensor (receptor, transporter) expression in receiver cells, with a curated metabolite-sensor database.
  Python, BSD 3-Clause, https://github.com/kaifuchenlab/MEBOCOST.
- **Compass**: flux balance analysis that scores metabolic reactions per cell from expression. Python command
  line, BSD 3-Clause, https://github.com/wagnerlab-berkeley/Compass. Needs a linear-programming solver (the
  README names CPLEX) and long CPU time. Paper: Wagner et al., Cell 2021, doi:10.1016/j.cell.2021.05.045.
- **scFEA**: graph neural network that estimates cell-wise metabolic flux. Python (PyTorch),
  https://github.com/changwn/scFEA; free for academic non-commercial use only. Paper: Alghamdi et al., Genome
  Research 2021, doi:10.1101/gr.271205.120.

## Input contract

- normalized_expression
- cell_type_labels

## Output contract

- metabolite_sender_receiver_pairs
- per_cell_flux_estimates

## When not to use

- Ligand-receptor co-expression motivates an experiment; it does not show signalling.
- Enzyme and sensor expression is indirect evidence of metabolite secretion and sensing; no metabolite is
  measured. Confirm with metabolomics or spatial imaging.
- Compass needs a linear-programming solver (its README names CPLEX) and long CPU time.
- scFEA is free for academic non-commercial use only (its LICENSE).

## Claim ceiling

Ligand-receptor co-expression motivates an experiment; it does not show signalling. A scored pair means the
ligand transcript is in one cell group and the receptor transcript in another. It says nothing about protein,
secretion, contact, binding or a response in the receiver. Report results as candidate interactions and name the
experiment or the spatial or protein data that would test them.

## Author decisions (these win)

- Standing rule (L033; BRA lint S1): seed 42 on every stochastic call.

## Evidence

- Method paper (MEBOCOST; the citation its README asks for): Zheng R, et al. MEBOCOST maps metabolite-mediated
  intercellular communications using single-cell RNA-seq. Nucleic Acids Research 2025. doi:10.1093/nar/gkaf569
  (PMID 40568942). Crossref type journal-article, checked 2026-12-02 by `tools/verify_evidence.py`.
- Compass and scFEA papers: DOIs above, both Crossref journal-article, opened 2026-12-02.
- Packages: the three repository pages returned HTTP 200 on 2026-12-02. MEBOCOST install (README): clone, `pip
  install -r requirements.txt`, `python -m pip install .`.
- Independent benchmark: none recorded (`benchmark.doi` is empty); the registry's citations are the method
  papers.

## How to run

The code lives in the pack skill `bio-single-cell-metabolite-communication` (MEBOCOST first; scFEA and Compass
as alternatives). Invoke that skill; this page adds only the metadata BRA needs to suggest the methods. MEBOCOST
runs on a CPU; scFEA trains a small neural network (GPU optional).

## How to cite

Zheng R, et al. Nucleic Acids Research 2025. doi:10.1093/nar/gkaf569. For Compass: Wagner A, et al. Cell 2021.
doi:10.1016/j.cell.2021.05.045. For scFEA: Alghamdi N, et al. Genome Research 2021. doi:10.1101/gr.271205.120
