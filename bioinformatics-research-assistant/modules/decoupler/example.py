# BRA module (own; code from https://github.com/scverse/decoupler-tutorials)
#
# decoupler: donor-level pseudobulk, then transcription factor (CollecTRI) and pathway (PROGENy) activity from the
# differential expression statistics with the univariate linear model (ULM).
#
# Source URL:       https://github.com/scverse/decoupler-tutorials  (scell/rna_psbk.ipynb, "Pseudobulk Enrichment
#                   Analysis"; rendered at https://decoupler.readthedocs.io). Quickstart for single cells:
#                   https://github.com/scverse/decoupler  (docs/quickstart.md)
# Retrieved:        2026-12-02
# Upstream licence: BSD-3-Clause (LICENSE of scverse/decoupler; the tutorials repository is BSD-3-Clause per GitHub).
# Paper DOI:        10.1093/bioadv/vbac016 (Badia-i-Mompel et al., Bioinformatics Advances 2022)
# DE step:          PyDESeq2, called as the tutorial shows; paper doi:10.1093/bioinformatics/btad547. The pack skill
#                   pydeseq2 owns that method (BRA pointer module pseudobulk_deseq2_edger).
#
# Author decision (BRA lint S9, L029): differential expression between conditions is tested at the donor level.
# Here raw counts are summed per individual and cell type, and PyDESeq2 compares conditions across individuals.
# No cell-level test across conditions.
#
# Only calls to the published packages; no new algorithm. decoupler 2 API (dc.pp, dc.mt, dc.op); Python 3.12+.
# The networks are downloaded from OmniPath at run time.
# Adapted from the tutorial:
#   1. The plots and the exploratory PCA of the pseudobulk profiles are left out.
#   2. The filtered activity tables are written to CSV.
#   3. Nothing is stochastic in these calls, so no seed argument is needed; the BRA seed is recorded below.

import decoupler as dc
from pydeseq2.dds import DeseqDataSet, DefaultInference
from pydeseq2.ds import DeseqStats

SEED = 42  # BRA seed; no call below draws random numbers

# ---- Loading the dataset (tutorial): raw integer counts, ~5k cells, COVID-19 and normal individuals -----------
adata = dc.ds.covid5k()

# ---- Pseudobulking (tutorial): sum raw counts per individual and cell type -------------------------------------
pdata = dc.pp.pseudobulk(
    adata=adata,
    sample_col="individual",
    groups_col="celltype",
    mode="sum",
)

# Remove profiles with fewer than 10 cells or 1000 counts (the tutorial's guideline; thresholds depend on the data)
dc.pp.filter_samples(pdata, min_cells=10, min_counts=1000)

# ---- Feature selection for one cell type (tutorial) -----------------------------------------------------------
tcells = pdata[pdata.obs["celltype"] == "T cell"].copy()
dc.pp.filter_by_expr(
    adata=tcells,
    group="disease",
    min_count=10,
    min_total_count=15,
    large_n=10,
    min_prop=0.7,
)
dc.pp.filter_by_prop(
    adata=tcells,
    min_prop=0.1,
    min_smpls=2,
)

# ---- Differential expression across individuals (tutorial): PyDESeq2, design with the covariate sex -----------
inference = DefaultInference(n_cpus=8)
dds = DeseqDataSet(
    adata=tcells,
    design="~disease + sex",
    refit_cooks=True,
    inference=inference,
)

# Compute LFCs
dds.deseq2()

# Extract contrast between conditions
stat_res = DeseqStats(dds, contrast=["disease", "COVID-19", "normal"], inference=inference)

# Compute Wald test
stat_res.summary()

# Extract results (PyDESeq2 gives pvalue and padj per gene)
results_df = stat_res.results_df
results_df.to_csv("tcell_covid_vs_normal_deseq2.csv")

# ---- Enrichment on the gene-level statistic (tutorial) --------------------------------------------------------
data = results_df[["stat"]].T.rename(index={"stat": "disease.vs.normal"})

# Transcription factor activity with CollecTRI
collectri = dc.op.collectri(organism="human")
tf_acts, tf_padj = dc.mt.ulm(data=data, net=collectri)

# Filter by sign padj
msk = (tf_padj.T < 0.05).iloc[:, 0]
tf_acts = tf_acts.loc[:, msk]
tf_acts.T.to_csv("tcell_tf_activity_ulm.csv")

# Pathway activity with PROGENy
progeny = dc.op.progeny(organism="human")
pw_acts, pw_padj = dc.mt.ulm(data=data, net=progeny)

# Filter by sign padj
msk = (pw_padj.T < 0.05).iloc[:, 0]
pw_acts = pw_acts.loc[:, msk]
pw_acts.T.to_csv("tcell_pathway_activity_ulm.csv")
