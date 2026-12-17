"""Public-data run of the three crosscheck twins (plan step 5, docs/plans/2026-12-17-red-team-and-crosscheck.md).

    ~/.venvs/data/bin/python tools/replay_twins.py --out <empty folder>

Each twin runs once in Python and once in R on the same public data, and the pair's metrics and fixed tolerances
from skills/references/crosscheck-pairs.json decide PASS or DISAGREE:

  auroc_sklearn_proc      Wisconsin breast cancer (scikit-learn bundled copy); logistic regression, 30% test split
  de_pydeseq2_deseq2      airway (Bioconductor; Himes et al. 2014), design ~ cell + dex, trt vs untrt
  cox_lifelines_survival  lung (R survival; NCCTG), age + sex + ph.ecog, complete cases, Efron ties

Seeds are 42 everywhere. The R jobs run in parallel with the Python ones. Results: <out>/twins.json.
This checks agreement between implementations on real data; it says nothing about the science of these datasets.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import platform
import subprocess
import sys

PLUGIN = Path(__file__).resolve().parents[1] / "bioinformatics-research-assistant"
sys.path.insert(0, str(PLUGIN / "tools"))
import bra_crosscheck as X  # noqa: E402

SEED = 42
BOOT = 2000

R_AUROC = r"""
suppressMessages(library(pROC)); set.seed(42)
d <- read.csv(file.path(out, "auroc_predictions.csv"))
r <- roc(d$y, d$score, levels = c(0, 1), direction = "<", quiet = TRUE)
ci <- ci.auc(r, method = "bootstrap", boot.n = 2000, boot.stratified = FALSE, progress = "none")
write.csv(data.frame(auroc = as.numeric(auc(r)), ci_low = ci[1], ci_high = ci[3]),
          file.path(out, "auroc_r.csv"), row.names = FALSE)
cat("pROC", as.character(packageVersion("pROC")), "\n", file = file.path(out, "auroc_r.version"))
"""

R_DE = r"""
suppressMessages({library(DESeq2); library(airway)}); set.seed(42)
data(airway)
counts <- assay(airway); cd <- as.data.frame(colData(airway))[, c("cell", "dex")]
cd$dex <- relevel(factor(cd$dex), "untrt"); cd$cell <- factor(cd$cell)
write.csv(counts, file.path(out, "airway_counts.csv"))
write.csv(cd, file.path(out, "airway_coldata.csv"))
dds <- DESeqDataSetFromMatrix(counts, cd, ~ cell + dex)
dds <- DESeq(dds, quiet = TRUE)
res <- results(dds, contrast = c("dex", "trt", "untrt"), alpha = 0.05)
write.csv(data.frame(gene = rownames(res), log2FoldChange = res$log2FoldChange, padj = res$padj),
          file.path(out, "de_r.csv"), row.names = FALSE)
cat("DESeq2", as.character(packageVersion("DESeq2")), "\n", file = file.path(out, "de_r.version"))
"""

R_COX = r"""
suppressMessages(library(survival))
d <- na.omit(survival::lung[, c("time", "status", "age", "sex", "ph.ecog")])
write.csv(d, file.path(out, "lung.csv"), row.names = FALSE)
f <- coxph(Surv(time, status) ~ age + sex + ph.ecog, data = d, ties = "efron")
s <- summary(f)
write.csv(data.frame(term = rownames(s$coefficients), hr = s$coefficients[, "exp(coef)"],
                     ci_low = s$conf.int[, "lower .95"], ci_high = s$conf.int[, "upper .95"],
                     p = s$coefficients[, "Pr(>|z|)"]), file.path(out, "cox_r.csv"), row.names = FALSE)
cat("survival", as.character(packageVersion("survival")), "\n", file = file.path(out, "cox_r.version"))
"""


def rscript(code: str, out: Path) -> str:
    run = subprocess.run(["Rscript", "-e", f'out <- "{out}"', "-e", code], capture_output=True, text=True)
    if run.returncode:
        raise RuntimeError(run.stderr[-2000:])
    return run.stdout


def py_auroc(out: Path) -> dict:
    import numpy as np
    import pandas as pd
    import sklearn
    from sklearn.datasets import load_breast_cancer
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import train_test_split
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    x, y = load_breast_cancer(return_X_y=True)
    xtr, xte, ytr, yte = train_test_split(x, y, test_size=0.3, random_state=SEED, stratify=y)
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000, random_state=SEED)).fit(xtr, ytr)
    score = model.predict_proba(xte)[:, 1]
    pd.DataFrame({"y": yte, "score": score}).to_csv(out / "auroc_predictions.csv", index=False)
    rng = np.random.default_rng(SEED)
    boots = []
    while len(boots) < BOOT:
        i = rng.integers(0, len(yte), len(yte))
        if len(set(yte[i])) == 2:
            boots.append(roc_auc_score(yte[i], score[i]))
    row = {"auroc": roc_auc_score(yte, score), "ci_low": float(np.percentile(boots, 2.5)),
           "ci_high": float(np.percentile(boots, 97.5))}
    pd.DataFrame([row]).to_csv(out / "auroc_py.csv", index=False)
    return {"scikit-learn": sklearn.__version__, "n_test": int(len(yte))}


def py_de(out: Path) -> dict:
    import pandas as pd
    import pydeseq2
    from pydeseq2.dds import DeseqDataSet
    from pydeseq2.ds import DeseqStats

    counts = pd.read_csv(out / "airway_counts.csv", index_col=0).T
    meta = pd.read_csv(out / "airway_coldata.csv", index_col=0)
    dds = DeseqDataSet(counts=counts, metadata=meta, design="~cell + dex", ref_level=["dex", "untrt"],
                       refit_cooks=True, quiet=True)
    dds.deseq2()
    stats = DeseqStats(dds, contrast=["dex", "trt", "untrt"], alpha=0.05, quiet=True)
    stats.summary()
    res = stats.results_df
    pd.DataFrame({"gene": res.index, "log2FoldChange": res["log2FoldChange"].values,
                  "padj": res["padj"].values}).to_csv(out / "de_py.csv", index=False)
    return {"pydeseq2": pydeseq2.__version__, "genes": int(res.shape[0])}


def py_cox(out: Path) -> dict:
    import lifelines
    import pandas as pd
    from lifelines import CoxPHFitter

    d = pd.read_csv(out / "lung.csv")
    d["event"] = (d["status"] == 2).astype(int)
    cph = CoxPHFitter().fit(d[["time", "event", "age", "sex", "ph.ecog"]], "time", "event")
    s = cph.summary
    pd.DataFrame({"term": s.index, "hr": s["exp(coef)"].values, "ci_low": s["exp(coef) lower 95%"].values,
                  "ci_high": s["exp(coef) upper 95%"].values, "p": s["p"].values}).to_csv(out / "cox_py.csv",
                                                                                         index=False)
    return {"lifelines": lifelines.__version__, "n": int(len(d)), "events": int(d["event"].sum())}


def compare(pair: str, py_file: Path, r_file: Path) -> dict:
    spec = X.records.load(X.PAIRS)["pairs"][pair]
    sides = [X.Side({"output": f.name, "receipt_id": "public-replay"}, [], f.read_bytes(), None)
             for f in (py_file, r_file)]
    left, right = (X.table_rows(s, spec) for s in sides)
    required = [c for c in spec["required_columns"] if c != spec.get("match_on")]
    if spec.get("all_rows_must_match") and set(left) != set(right):
        return {"status": "INCOMPARABLE", "reasons": ["row identifiers differ"]}
    rows = [(a, right[k]) for k, a in left.items() if k in right
            and all(a[c] is not None and right[k][c] is not None for c in required)]
    if len(rows) < spec["min_rows"]:
        return {"status": "INCOMPARABLE", "reasons": [f"{len(rows)} matched rows"]}
    metrics, misses = X.METRICS[pair](rows, spec["thresholds"])
    metrics["matched_rows"] = len(rows)
    return {"status": "DISAGREE" if misses else "PASS", "reasons": misses, "metrics": metrics,
            "thresholds": spec["thresholds"]}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--out", required=True, type=Path)
    out = p.parse_args(argv).out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        r_de, r_cox = pool.submit(rscript, R_DE, out), pool.submit(rscript, R_COX, out)
        auroc_info = py_auroc(out)                     # writes the predictions pROC reads
        r_auroc = pool.submit(rscript, R_AUROC, out)
        r_de.result()
        de = pool.submit(py_de, out)
        r_cox.result()
        cox_info = py_cox(out)
        de_info = de.result()
        r_auroc.result()
    version = lambda name: (out / name).read_text().strip()  # noqa: E731
    result = {
        "python": platform.python_version(), "r_versions": [version(f) for f in
                                                            ("auroc_r.version", "de_r.version", "cox_r.version")],
        "pairs": {
            "auroc_sklearn_proc": dict(compare("auroc_sklearn_proc", out / "auroc_py.csv", out / "auroc_r.csv"),
                                       data="breast cancer (Wisconsin), scikit-learn copy", **auroc_info),
            "de_pydeseq2_deseq2": dict(compare("de_pydeseq2_deseq2", out / "de_py.csv", out / "de_r.csv"),
                                       data="airway (Bioconductor)", **de_info),
            "cox_lifelines_survival": dict(compare("cox_lifelines_survival", out / "cox_py.csv", out / "cox_r.csv"),
                                           data="lung (R survival)", **cox_info)}}
    (out / "twins.json").write_text(json.dumps(result, indent=2) + "\n")
    for pair, row in result["pairs"].items():
        print(f"{pair}: {row['status']}  {json.dumps(row.get('metrics'))}  {'; '.join(row['reasons'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
