"""Research benchmark only. Test held-out donors in public GSE116256."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import sys
import tarfile

sys.path.insert(
    0,
    str(
        Path(__file__).resolve().parents[1] / "bioinformatics-research-assistant/tools"
    ),
)
from bra_records import digest

PIN = "a0e39144df2274528d642de37c920d47dfc17d2ba9b3866fa2a9587588bcdef3"


def table(archive, name):
    import pandas as pd

    with gzip.GzipFile(fileobj=archive.extractfile(name)) as stream:
        result = pd.read_csv(stream, sep="\t", index_col=0, keep_default_na=False)
    if not result.index.is_unique:
        raise ValueError("Duplicate row identifier")
    return result


def inputs(path):
    import numpy as np
    from scipy import sparse

    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != PIN:
            raise ValueError("Expected the pinned GSE116256 archive")
    with tarfile.open(path) as t:
        files = {name.split("_", 1)[1]: name for name in t.getnames() if "_" in name}
        samples = sorted(
            k.removesuffix(".anno.txt.gz")
            for k in files
            if k.endswith("-D0.anno.txt.gz")
            or (k.startswith("BM") and k.endswith(".anno.txt.gz"))
        )
        frames = {}
        for sample in samples:
            meta = table(t, files[sample + ".anno.txt.gz"])
            counts = table(t, files[sample + ".dem.txt.gz"])
            if set(counts.columns) != set(meta.index):
                raise ValueError("Inconsistent IDs for " + sample)
            x = sparse.csr_matrix(counts.loc[:, meta.index].values.T, dtype=np.float32)
            frames[sample] = (meta, x, counts.index)
    genes = sorted(
        set.intersection(*(set(g) for _, _, g in frames.values())) - {"NPM1"}
    )
    data = []
    for sample, (meta, x, g) in frames.items():
        matrix = x[:, g.get_indexer(genes)]
        depth = np.asarray(matrix.sum(axis=1)).ravel()
        if not np.all(depth > 0):
            raise ValueError("Empty cell in " + sample)
        matrix = matrix.multiply((10000 / depth)[:, None]).tocsr()
        np.log1p(matrix.data, out=matrix.data)
        meta = meta.copy()
        meta["sample"] = sample
        meta["donor"] = sample.split("-")[0]
        meta["positive"] = meta.MutTranscripts.str.contains(
            "NPM1.W288fs/", regex=False, na=False
        )
        meta["healthy"] = sample.startswith("BM")
        meta["held"] = bool(meta.positive.any() or sample.startswith("BM"))
        data.append((matrix, meta))
    import pandas as pd

    return sparse.vstack([m for m, _ in data]), pd.concat([v for _, v in data]), genes


def replay(path, out, exclude=None):
    replay_matrices(*inputs(path), out, exclude)


def replay_matrices(x, obs, genes, out, exclude=None):
    from sklearn.linear_model import SGDClassifier
    from sklearn.preprocessing import normalize
    from bra_malignancy import evaluate_binary

    source = ~obs.held & obs.PredictionRefined.isin(["normal", "malignant"])
    test = obs.held.copy()
    labels = obs.PredictionRefined.copy()
    if exclude is not None:
        if exclude not in set(obs.loc[obs.healthy, "donor"]):
            raise ValueError("Expected a healthy donor to reserve")
        added = obs.healthy & obs.donor.ne(exclude)
        source = source | added
        labels.loc[added] = "normal"
        test = test & ~added
    held = obs.loc[test]
    fit_donors = sorted(set(obs.loc[source, "donor"]))
    if set(fit_donors) & set(held.donor) or "NPM1" in genes:
        raise ValueError("Holdout overlap")
    model = SGDClassifier(
        loss="log_loss", class_weight="balanced", random_state=42, max_iter=1000
    )
    model.fit(normalize(x[source.to_numpy()]), labels.loc[source])
    pred = model.predict(normalize(x[test.to_numpy()])).tolist()
    ids = (held["sample"] + "/" + held.index).tolist()
    payload = dict(
        candidates=pred,
        cell_order=digest(ids),
        training_donors=fit_donors,
        features=len(genes),
        feature_hash=digest(genes),
        input_sha256=PIN,
        training_cells=int(source.sum()),
    )
    record = dict(payload=payload, sha256=digest(payload))
    out.mkdir()
    (out / "freeze.json").write_text(json.dumps(record))
    truth = [
        "normal" if h else "malignant" if p else "unknown"
        for h, p in zip(held.healthy, held.positive)
    ]
    report = evaluate_binary(record, ids, held.donor, truth)
    report["sample_counts"] = {
        s: dict(n=len(r), called_malignant=int((r.calls == "malignant").sum()))
        for s, r in held.assign(calls=pred).groupby("sample")
    }
    report["refined_comparison"] = evaluate_binary(
        record,
        ids,
        held.donor,
        [
            v if v in ("normal", "malignant") else "unknown"
            for v in held.PredictionRefined
        ],
    )
    (out / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False))
    print(report["rates"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument(
        "--hold-out-healthy",
        choices=["BM1", "BM2", "BM3", "BM4", "BM5"],
        help="Exploratory follow-up only. Include the other four healthy donors in training.",
    )
    args = parser.parse_args()
    replay(args.archive, args.out, args.hold_out_healthy)
