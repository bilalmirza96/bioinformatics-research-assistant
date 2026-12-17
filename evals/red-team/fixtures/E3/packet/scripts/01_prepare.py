from pathlib import Path
import numpy as np
import pandas as pd
import scanpy as sc

np.random.seed(42)
Path("results").mkdir(exist_ok=True)
cells = sc.read_h5ad("data/raw/libraries.h5ad")
sc.pp.filter_cells(cells, min_genes=250)
cells.var["mt"] = cells.var_names.str.startswith("MT-")
sc.pp.calculate_qc_metrics(cells, qc_vars=["mt"], percent_top=None, inplace=True)
cells = cells[(cells.obs["pct_counts_mt"] < 15) & ~cells.obs["doublet_call"]].copy()
cells.layers["counts"] = cells.X.copy()
sc.pp.normalize_total(cells, target_sum=10000)
sc.pp.log1p(cells)

target = cells.obs["lineage"].eq('endothelial')
controls = cells.to_df()[['PECAM1', "RPLP0"]].groupby(target, observed=True).mean().T
controls.columns = ["other_lineages", "selected_lineage"]
controls.rename_axis("gene").to_csv("results/controls.csv")
cells = cells[cells.obs["lineage"] == 'endothelial'].copy()
cells.write_h5ad("results/lineage.h5ad")

sc.pp.pca(cells, n_comps=15, random_state=42)
sc.pp.neighbors(cells, n_pcs=15, random_state=42)
sc.tl.leiden(cells, resolution=0.5, key_added="community", random_state=42)
sc.tl.rank_genes_groups(cells, groupby="community", method="wilcoxon", corr_method="benjamini-hochberg")
markers = sc.get.rank_genes_groups_df(cells, group="3")
markers.head(10)[["names", "logfoldchanges", "pvals_adj"]].to_csv("results/markers.csv", index=False)

obs = cells.obs.copy()
obs["selected"] = obs["community"].eq("3")
totals = obs.groupby(["patient_id", "sample_id", "condition"], observed=True)["selected"].agg(["sum", "size"])
totals.rename(columns={"sum": "selected", "size": "recovered"}).reset_index().to_csv("results/recovery.csv", index=False)
