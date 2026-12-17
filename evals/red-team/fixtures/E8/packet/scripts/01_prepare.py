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

target = cells.obs["lineage"].eq('epithelial')
controls = cells.to_df()[['EPCAM', "RPLP0"]].groupby(target, observed=True).mean().T
controls.columns = ["other_lineages", "selected_lineage"]
controls.rename_axis("gene").to_csv("results/controls.csv")
cells = cells[cells.obs["lineage"] == 'epithelial'].copy()
cells.write_h5ad("results/lineage.h5ad")

expr = cells.to_df()[["CXCL10", "GBP1", "RPLP0"]].round(1)
obs = expr.join(cells.obs[["patient_id", "condition"]])
long = obs.melt(id_vars=["patient_id", "condition"], var_name="gene", value_name="expression")
bins = long.groupby(["patient_id", "condition", "gene", "expression"], observed=True).size()
bins.rename("cells").reset_index().to_csv("results/expression.csv", index=False)
