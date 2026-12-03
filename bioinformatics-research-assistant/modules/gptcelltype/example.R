# BRA module (own; code from https://github.com/Winnie09/GPTCelltype)
#
# GPTCelltype: draft cell-type names for clusters from their top marker genes, with an OpenAI GPT model.
#
# Source URL:       https://github.com/Winnie09/GPTCelltype  (README.md "Quick start with Seurat pipeline";
#                   vignette https://winnie09.github.io/Wenpin_Hou/pages/gptcelltype.html, "Example 1: Seurat
#                   object as input" and the part on an empty OPENAI_API_KEY; R/gptcelltype.R for the arguments)
# Retrieved:        2026-12-02
# Upstream licence: MIT (GPTCelltype DESCRIPTION, version 1.0.1). Short documented usage only.
# Paper DOI:        10.1038/s41592-024-02235-4 (Hou & Ji, Nat Methods 2024)
#
# DATA RULE (author instruction 2026-12-02). This method sends text to an external API (OpenAI).
#   - Only marker-gene lists (gene symbols per cluster) and a tissue name may be sent.
#   - Never patient data: no expression matrix, no cell or sample identifiers, no clinical fields, no file paths.
#   - It needs the author's own API key. The key is set outside this script (shell or ~/.Renviron) and is never
#     written into a script, a notebook or the project folder.
#   - Step 2 prints the exact text that would be sent. Read it before step 3.
#
# Only calls to the published package; no new algorithm.
# Adapted from the sources: the marker table is read from a file made earlier with Seurat FindAllMarkers (with
# adjusted p-values kept) instead of being computed here; the vignette's dry run (empty key returns the prompt)
# is done first; the key is read from the environment instead of being set with Sys.setenv in the script; the
# labels are saved as a draft table instead of being written straight into the Seurat object.
#
# Output is a DRAFT. GPTCelltype itself prints: "It is always recommended to check the results returned by GPT-4
# in case of AI hallucination, before going to down-stream analysis." Check every label against canonical
# markers (pack skill bio-single-cell-cell-annotation) before it enters the object.

set.seed(42)

# Load packages
library(GPTCelltype)
library(openai)

TISSUE <- "human PBMC"            # a tissue name only; no patient or study detail
MODEL <- "gpt-4"                  # model name used in the README and vignette; record it with the date of the call

# ---- Step 1: the marker table (the only project data this script touches) ------------------------------------
# "markers" is the output from FindAllMarkers(obj): columns gene, cluster, avg_log2FC, p_val_adj.
markers <- read.csv("path/to/findallmarkers_table.csv")
stopifnot(all(c("gene", "cluster", "avg_log2FC") %in% colnames(markers)))

# ---- Step 2: dry run. With an empty key gptcelltype() returns the prompt and sends nothing (vignette) --------
key <- Sys.getenv("OPENAI_API_KEY")
Sys.setenv(OPENAI_API_KEY = "")
prompt <- gptcelltype(markers, tissuename = TISSUE, model = MODEL)
cat(prompt, "\n")
# Read the prompt: it must hold cluster names, gene symbols and the tissue name, nothing else.

# ---- Step 3: the call. Runs only when the author has set a key in the environment ----------------------------
if (nzchar(key)) {
  Sys.setenv(OPENAI_API_KEY = key)
  # Cell type annotation by GPT-4
  res <- gptcelltype(markers, tissuename = TISSUE, model = MODEL)
  draft <- data.frame(cluster = names(res), gpt_label = unname(res), model = MODEL, date = as.character(Sys.Date()))
  write.csv(draft, "gptcelltype_draft_labels.csv", row.names = FALSE)
  # After the labels are checked against canonical markers, the README assigns them back to the Seurat object:
  #   obj@meta.data$celltype <- as.factor(res[as.character(Idents(obj))])
  #   DimPlot(obj, group.by = 'celltype')
}
