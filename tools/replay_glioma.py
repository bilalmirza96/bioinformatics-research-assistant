"""Offline research comparison of RNA predictions with paired DNA clone assignments."""

import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(
    0,
    str(
        Path(__file__).resolve().parents[1] / "bioinformatics-research-assistant/tools"
    ),
)
from bra_records import digest
from bra_malignancy import evaluate_binary

SOURCE = "GSE84465_GBM_All_data.csv.gz"
META = "GSE84465_series_matrix.txt.gz"
TARGET = "GBM_RNA_gene_counts_matrix.csv.gz"
DNA = "GBM_scWGS_normalized_counts_matrix.txt.gz"
CLONES = "GBM_sample_annotation.csv.gz"
PINS = {
    SOURCE: "6431e67742c1f380412a29909bd9c9d297ee5a4966f9d43cdcd0ebff2eebc11e",
    META: "440b07f02aee47a0947f4d5fcf7cdb9b0af06d37ee5af027c57f6a4c34eb19c0",
    TARGET: "f2da844961cfaa0780f3d042ac8589a818f44174dc34daa34b80c7352634bec7",
    CLONES: "21458202798a1ee34e9a35357c881b30ba235a204ad1eabee7ed6fcd24fa5d4a",
    DNA: "6c09ae96972a365c1da363ef539573e45b6487b52919da21d3f0e4cd34e0b62e",
}


def verified(folder, name):
    path = folder / name
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != PINS[name]:
            raise ValueError("Unexpected input " + name)
    return path


def metadata(path):
    import pandas as pd

    fields = {}
    with gzip.open(path, "rt") as f:
        for row in csv.reader(f, delimiter="\t"):
            if row and row[0] == "!Sample_characteristics_ch1":
                fields[row[1].split(": ")[0]] = [v.split(": ", 1)[1] for v in row[1:]]
    frame = pd.DataFrame(fields)
    frame.index = frame["plate id"] + "." + frame.well
    if not frame.index.is_unique:
        raise ValueError("Repeated source cell")
    return frame


def matrix(frame):
    import numpy as np
    from scipy import sparse

    x = sparse.csr_matrix(frame.values.T, dtype=np.float32)
    depths = np.asarray(x.sum(axis=1)).ravel()
    if (depths <= 0).any() or (x.data < 0).any() or not np.isfinite(x.data).all():
        raise ValueError("Invalid count matrix")
    x = x.multiply((10000 / depths)[:, None]).tocsr()
    np.log1p(x.data, out=x.data)
    return x


def predict(folder, scaling="none", logistic=False):
    import pandas as pd
    from sklearn.linear_model import SGDClassifier
    from sklearn.preprocessing import normalize
    from bra_independent import discover

    source = pd.read_csv(verified(folder, SOURCE), sep=" ", index_col=0)
    target = pd.read_csv(verified(folder, TARGET), index_col=0)
    meta = metadata(verified(folder, META))
    if set(meta.index) != set(source.columns):
        raise ValueError("Source ID mismatch")
    meta = meta.loc[source.columns]
    labels = meta.neoplastic.map({"Regular": "normal", "Neoplastic": "malignant"})
    source = source.loc[~source.index.duplicated(keep=False)]
    target = target.loc[~target.index.duplicated(keep=False)]
    genes = sorted(set(source.index) & set(target.index))
    model = SGDClassifier(
        loss="log_loss", class_weight="balanced", random_state=42, max_iter=1000
    )

    if logistic:
        from sklearn.linear_model import LogisticRegression

        model = LogisticRegression(
            class_weight="balanced", max_iter=1000, random_state=42
        )

    def transform(frame):
        x = normalize(matrix(frame))
        if scaling != "none":
            from sklearn.preprocessing import StandardScaler

            x = StandardScaler(with_std=scaling == "zscore").fit_transform(x.toarray())
        return x

    train = transform(source.loc[genes, labels.notna()])
    model.fit(train, labels.dropna())
    fitted = pd.crosstab(labels.dropna().to_numpy(), model.predict(train)).to_dict(
        "index"
    )
    pred = model.predict(transform(target.loc[genes])).tolist()
    ids = target.columns.tolist()
    populations, _, _ = discover(
        matrix(target),
        target.index,
        ["GSE185269"] * len(ids),
        ["astrocytoma"] * len(ids),
        n_features=2000,
        n_pcs=30,
        neighbors=15,
        resolution=1,
        top_genes=10,
    )
    payload = dict(
        logistic=logistic,
        training_fit=fitted,
        scaling=scaling,
        candidates=pred,
        populations=populations,
        cell_order=digest(ids),
        training_donors=sorted(set(meta.loc[labels.notna(), "patient id"])),
        training_counts=labels.value_counts().to_dict(),
        excluded_training=int(labels.isna().sum()),
        features=len(genes),
        feature_hash=digest(genes),
        pins=PINS,
    )
    return ids, dict(payload=payload, sha256=digest(payload))


def score(folder, ids, record):
    import pandas as pd
    from sklearn.metrics import adjusted_rand_score

    with gzip.open(verified(folder, DNA), "rt") as f:
        paired = f.readline().strip().split("\t")[4:]
    ann = pd.read_csv(verified(folder, CLONES), index_col="cellid")
    if (
        len(set(paired)) != len(paired)
        or not ann.index.is_unique
        or set(ids) - set(ann.index)
    ):
        raise ValueError("Unexpected target IDs")
    clone = ann.loc[ids, "Clone_type"].where(lambda x: x.index.isin(paired))
    mapping = {
        "Normal cell": "normal",
        **{f"GBM clone {i}": "malignant" for i in (1, 2, 3)},
    }
    if set(clone.dropna()) - mapping.keys():
        raise ValueError("Unrecognized clone label")
    truth = clone.map(mapping).fillna("unknown")
    report = evaluate_binary(record, ids, ["GSE185269"] * len(ids), truth)
    d = record["payload"]
    calls = pd.Series(d["candidates"], index=ids)
    groups = pd.Series(d["populations"], index=ids)
    report.update(
        logistic=d["logistic"],
        training_fit=d["training_fit"],
        scaling=d["scaling"],
        training_counts=d["training_counts"],
        excluded_training=d["excluded_training"],
        training_donors=len(d["training_donors"]),
        features=d["features"],
        rna_cells=len(ids),
        paired_cells=int(clone.index.isin(paired).sum()),
        by_clone=pd.crosstab(clone, calls).to_dict("index"),
        discovery=pd.crosstab(clone, groups).to_dict("index"),
        clone_ari=adjusted_rand_score(clone.dropna(), groups[clone.notna()]),
    )
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument(
        "--scaling",
        choices=["none", "center", "zscore"],
        default="none",
        help="Exploratory only. Independently scale each study using unlabeled expression.",
    )
    p.add_argument(
        "--logistic",
        action="store_true",
        help="Exploratory comparison with batch logistic regression.",
    )
    args = p.parse_args()
    ids, record = predict(args.data, args.scaling, args.logistic)
    args.out.mkdir()
    (args.out / "freeze.json").write_text(json.dumps(record))
    report = score(args.data, ids, record)
    (args.out / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False))
    print(report["rates"])
