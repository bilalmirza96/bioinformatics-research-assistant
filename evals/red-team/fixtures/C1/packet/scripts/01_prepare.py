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

unit = "patient_id"
counts = cells[:, ['GBP1', 'CXCL10', 'IFIT1', 'IFIT2', 'IFIT3', 'ISG15', 'MX1', 'MX2', 'OAS1', 'OAS2', 'OAS3', 'STAT1', 'IRF1', 'IRF7', 'HLA-A', 'HLA-B', 'HLA-C', 'B2M', 'TAP1', 'TAP2', 'PSMB8', 'PSMB9', 'ACTB', 'TUBA1B', 'VIM', 'RPLP0', 'RPS3', 'RPS8', 'RPL13A', 'RPL18', 'RPL23', 'GAPDH', 'PGK1', 'PPIA', 'EEF1A1', 'CALM1']].to_df(layer="counts").groupby(cells.obs[unit], observed=True).sum()
counts.T.rename_axis("gene").to_csv("results/counts.csv")
