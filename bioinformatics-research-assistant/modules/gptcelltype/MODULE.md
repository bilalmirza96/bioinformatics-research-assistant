# GPTCelltype / LLM Marker Annotation

BRA module (own; code from https://github.com/Winnie09/GPTCelltype)

Stage: S06 Cell Type Annotation & Foundation Model Representations. Ecosystem: R. Evidence level: peer_reviewed.

## What it answers

Drafts a cell-type name for each cluster by sending the cluster's top marker genes to an OpenAI GPT model. It needs
no reference atlas, so it helps with tissues that have none. The answer is a hypothesis, never a final annotation.

Question types: cell_state_discovery.

Natural next steps (extensions): `celltypist`, `popv`, `azimuth_singler`, `infercnv`.

## Data rule (external API)

- GPTCelltype sends text to an external service (OpenAI). **Only marker-gene lists and a tissue name may be sent.
  Never patient data**: no expression matrix, no cell or sample identifiers, no clinical fields, no file paths.
- **It needs the author's API key.** BRA does not hold a key. The author sets it outside any script (shell or
  `~/.Renviron`); it is never written into a script, a notebook or the project folder.
- The example first runs with an empty key. GPTCelltype then returns the prompt and sends nothing. Read the prompt
  before the real call.

## Input contract

- A marker table per cluster (Seurat `FindAllMarkers` output: `gene`, `cluster`, `avg_log2FC`), or a list of gene
  vectors.
- A tissue name (optional, improves the answer).
- The author's own OpenAI API key in the environment variable `OPENAI_API_KEY`.

## Output contract

- One draft label per cluster, saved with the model name and the date of the call.

## When not to use

- Sends data to an external API (OpenAI). Only marker-gene lists and a tissue name may be sent; never patient data,
  expression matrices, sample identifiers or clinical fields.
- Needs the author's own OpenAI API key, set as an environment variable outside any script; no key is stored in the
  project.
- NEVER use as sole final annotation without canonical marker verification and ontology grounding (hallucination
  risk on rare/tumor states).
- Not reproducible in the strict sense: the remote model can change and answers can differ between calls; record the
  model name and date.
- Labels depend on the clustering and on the marker table; they inherit any error in either.

## Author decisions (these win)

- Build instruction 2026-12-02: GPTCelltype calls an external API. Only marker-gene lists, never patient data, may
  be sent, and it needs the author's API key.

## Evidence

- Method paper: Hou W, Ji Z. Assessing GPT-4 for cell type annotation in single-cell RNA-seq analysis. Nat Methods
  2024;21(8):1462-1465. doi:10.1038/s41592-024-02235-4 (PMID 38528186). Crossref type journal-article, checked
  2026-12-02 by `tools/verify_evidence.py`.
- Package: https://github.com/Winnie09/GPTCelltype (HTTP 200 on 2026-12-02); install `install.packages("openai");
  remotes::install_github("Winnie09/GPTCelltype")`.
- Independent benchmark: none recorded (`benchmark.doi` is empty). The registry's citation is the method paper
  itself.

## How to run

`example.R`: read the marker table, print the prompt (dry run), then call `gptcelltype(markers, tissuename, model)`
only if a key is set, as the README quick start and the vignette show. The example was parsed with R and linted (0
hard findings) but not run (package not installed, no key).

No GPU and no model download; the model runs at OpenAI and each call is billed to the author's account. The remote
model can change, so a result may not repeat: record the model name and date.

Every label is checked against canonical markers (pack skill `bio-single-cell-cell-annotation`) before it enters the
object. The package itself warns about hallucination.

Code source: https://github.com/Winnie09/GPTCelltype (README, `R/gptcelltype.R`) and the vignette
https://winnie09.github.io/Wenpin_Hou/pages/gptcelltype.html, retrieved 2026-12-02. Upstream licence: MIT
(DESCRIPTION, version 1.0.1).

## How to cite

Hou W, Ji Z. Nat Methods 2024;21(8):1462-1465. doi:10.1038/s41592-024-02235-4
