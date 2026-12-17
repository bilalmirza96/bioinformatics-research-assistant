import subprocess
import tempfile
from scipy import sparse, io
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
cells = cells[cells.obs["pct_counts_mt"] < 15].copy()
sc.pp.scrublet(cells, batch_key="sample_id", threshold=0.12, n_prin_comps=12,
               use_approx_neighbors=False, rng=42)
cells = cells[~(cells.obs["predicted_doublet"] | cells.obs["doublet_call"])].copy()
cells.layers["uncorrected"] = cells.X.copy()

# Exchange sparse gene-by-barcode matrices with the R implementation.
with tempfile.TemporaryDirectory() as work:
    path = Path(work)
    io.mmwrite(path / "input.mtx", cells.X.T)
    cells.obs[["sample_id", "lineage"]].to_csv(path / "barcodes.csv", index=False)
    subprocess.run(["Rscript", "--vanilla", "-e", """
        set.seed(42)
        setwd(commandArgs(trailingOnly=TRUE)[1])
        x <- as(Matrix::readMM("input.mtx"), "CsparseMatrix")
        meta <- read.csv("barcodes.csv")
        fit <- celda::decontX(x, z=as.integer(factor(meta$lineage)),
                              batch=meta$sample_id, seed=42, verbose=FALSE)
        Matrix::writeMM(fit$decontXcounts, "corrected.mtx")
    """, work], check=True)
    cells.X = sparse.csr_matrix(io.mmread(path / "corrected.mtx").T)
cells.layers["counts"] = cells.X.copy()
controls = []
for stage, layer in [("before", "uncorrected"), ("after", "counts")]:
    cells.X = cells.layers[layer].copy()
    sc.pp.normalize_total(cells, target_sum=10000)
    cells.X = cells.X.log1p()
    values = cells[:, ["EPCAM", "PTPRC", "CXCL9"]].to_df().join(
        cells.obs[["patient_id", "condition", "lineage"]])
    by_patient = values.groupby(["patient_id", "condition", "lineage"], observed=True).mean()
    by_patient = by_patient.droplevel("condition")
    controls.append(by_patient.assign(stage=stage))
pd.concat(controls).to_csv("results/controls.csv")
cells = cells[cells.obs["lineage"] == 'epithelial'].copy()
cells.write_h5ad("results/lineage.h5ad")

values = cells.to_df()[['CXCL9']]
features = values.groupby(cells.obs['patient_id'], observed=True).mean()
features.to_csv("results/features.csv")

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

plan = json.loads(Path("bra/design.json").read_text())["feature_contract"]
path = Path("results/features.csv")
plan["feature_table"] = {"path": path.as_posix(), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
plan["frozen_utc"] = datetime.now(timezone.utc).isoformat()
Path("bra/feature_freeze.json").write_text(json.dumps(plan, indent=2) + "\n")
