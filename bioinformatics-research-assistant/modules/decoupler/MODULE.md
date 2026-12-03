# decoupleR (ULM / CollecTRI / PROGENy)

BRA module (own; code from https://github.com/scverse/decoupler-tutorials)

Stage: S08 Gene Programs, Pathway Activity & Gene Regulatory Networks. Ecosystem: Hybrid. Evidence level:
peer_reviewed.

## What it answers

Scores transcription factor and pathway activity from expression or DE statistics with a prior network
(CollecTRI, PROGENy) and a chosen statistic (ULM); also builds donor-level pseudobulk.

Question types: pathway_program.

Extensions a researcher would run next: `pyscenic`, `spectra`, `cnmf`.

## Input contract

- log1p_matrix_or_de_stats

## Output contract

- tf_pathway_activities

## When not to use

- Prior-knowledge-dependent; cannot discover novel unannotated regulons.
- The prior networks are downloaded from OmniPath at run time (network needed); the resources carry their own
  licences (decoupler tutorial omnipath/licenses).
- decoupler 2 needs Python 3.12 or newer (decoupler README). The R package decoupleR is deprecated in favour of
  the Python package (decoupler README).

## Author decisions (these win)

- Author decision (module batch brief 2026-12-02; BRA lint S9, L029): differential expression between conditions
  is tested at the donor level, by pseudobulk or a donor-level mixed model, never by a cell-level test across
  conditions.

## Evidence

- Method paper: decoupleR: ensemble of computational methods to infer biological activities from omics data.
  Bioinformatics Advances 2022. doi:10.1093/bioadv/vbac016 (PMID 36699385). Crossref type journal-article,
  checked 2026-12-02 by `tools/verify_evidence.py`.
- Package: https://pypi.org/project/decoupler/ (HTTP 200 on 2026-12-02). Install: `pip install decoupler`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The tutorial states that the paper's own
  benchmark found ULM best among its methods; that is an author benchmark.

## How to run

`example.py` in this folder follows the decoupler tutorial 'Pseudobulk Enrichment Analysis' (decoupler 2 API):
`dc.pp.pseudobulk` per individual and cell type, sample and gene filters, PyDESeq2 across individuals, then
`dc.mt.ulm` on the Wald statistic with CollecTRI (TF activity) and PROGENy (pathway activity). CPU only. Needs
the network: the tutorial dataset and the OmniPath networks are downloaded. Python 3.12 or newer.
Syntax-checked, not run. For per-cell scores the quickstart call is `dc.mt.ulm(data=adata, net=net)` on
log-normalized data; scores per cell are not a between-condition test.

Code source: https://github.com/scverse/decoupler-tutorials, retrieved 2026-12-02. Upstream licence:
BSD-3-Clause (LICENSE of scverse/decoupler; the tutorials repository is also BSD-3-Clause per GitHub).

## How to cite

- Badia-i-Mompel P, et al. decoupleR: ensemble of computational methods to infer biological activities from
  omics data. Bioinform Adv 2022;2:vbac016. doi:10.1093/bioadv/vbac016
