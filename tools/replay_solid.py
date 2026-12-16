"""Compare public scDNA clone profiles with donor-matched bulk WGS within histology."""

import hashlib
import io
import json
import subprocess
from pathlib import Path

import pandas as pd
from bra_malignancy import profile_concordance
from replay_atlas import verified
from scipy.stats import spearmanr


def profiles(folder):
    meta = pd.read_csv(
        verified(
            folder,
            "metacohort_clinical_data.tsv",
            "67abafa890100d6ea64b37d48a52c3c2aa3d67558a20bb557875e124151f105c",
        ),
        sep="\t",
    )
    bins = ["chr", "start", "end"]

    def read(path, cols):
        d = pd.read_csv(path, usecols=bins + cols + ["state"], dtype={"chr": str})
        return d[d.chr.isin(map(str, range(1, 23)))]

    d = read(
        verified(
            folder,
            "hscn_clones.csv.gz",
            "ff3899f9374ae6c76fd09dc69dec92f73ecfe614b06b4fa71fe9b70f583fc842",
        ),
        ["patient", "clone_id"],
    )
    if d.duplicated(["patient", "clone_id"] + bins).any():
        raise ValueError("Duplicate clone intervals")
    single = d.groupby(bins + ["patient"]).state.median().unstack()
    files = sorted(folder.glob("*_remixt.csv"))
    h = hashlib.sha256()
    for path in files:
        h.update(path.name.encode())
        h.update(path.read_bytes())
    if (
        h.hexdigest()
        != "f1f3b1a401c4cc371fb79f25bd0897e2196a9e27361118ea271c3b31d0a5462a"
    ):
        raise ValueError("Bulk input changed")
    bulk = pd.concat(
        {p.name.split("_")[0]: read(p, []).set_index(bins).state for p in files}, axis=1
    )
    info = (
        meta[meta["Patient ID"].isin(bulk.columns)][["Patient ID", "Cancer Type"]]
        .drop_duplicates()
        .set_index("Patient ID")
    )
    if not info.index.is_unique or set(info.index) != set(bulk.columns):
        raise ValueError("Ambiguous donor mapping")
    return {
        key: profile_concordance(single[g.index], bulk[g.index])
        for key, g in info.groupby("Cancer Type")
    }


def purity(folder):
    path = verified(
        folder,
        "purity.rda",
        "10ac8c857b39e939f24c21dd15821156590330da86fccff965d53cded17f91ce",
    )
    code = 'load(commandArgs(TRUE)[1]);write.table(Tumor.purity,stdout(),sep="\\t",quote=FALSE,row.names=FALSE)'
    text = subprocess.check_output(
        ["Rscript", "--vanilla", "-e", code, str(path)], text=True
    )
    m = pd.read_csv(io.StringIO(text), sep="\t", decimal=",")
    m = m[m["Sample.ID"].str[13:15] == "01"].sort_values("Sample.ID")
    m = m.assign(Patient=m["Sample.ID"].str[:12]).drop_duplicates("Patient")
    result = {}
    for cancer, g in m.groupby("Cancer.type"):
        a = g[["ABSOLUTE", "ESTIMATE"]].dropna()
        result[cancer] = dict(primary=len(g), paired=len(a))
        if len(a) > 2:
            result[cancer].update(
                rho=float(spearmanr(a.ABSOLUTE, a.ESTIMATE).statistic),
                mae=float((a.ABSOLUTE - a.ESTIMATE).abs().mean()),
            )
    return result


if __name__ == "__main__":
    print(
        json.dumps(
            dict(dna=profiles(Path(".")), tcga=purity(Path("."))),
            indent=2,
            allow_nan=False,
        )
    )
