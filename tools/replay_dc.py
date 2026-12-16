"""Frozen discovery followed by independent CRC author-label comparison."""

import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd
from replay_atlas import verified
from replay_s6 import bind
from scipy import sparse


def crc(folder):
    m = pd.read_csv(
        verified(
            folder,
            "Metadata.gz",
            "f0140e506562725bd9ce2de633d970a53c214af5b1533d29459500ad974a1698",
        ),
        sep="\t",
        index_col="CellName",
    )
    return m[m.Tissue.eq("T")]


def prepare(folder, root):
    m = crc(folder)
    sample = m.iloc[
        np.sort(
            np.random.default_rng(42).choice(len(m), min(len(m), 16000), replace=False)
        )
    ]
    with gzip.open(
        verified(
            folder,
            "TPM.gz",
            "2ef42942d4d9f6283ceb46f7cebeeb50a8ae56c14435989f7930bee8747ca1fd",
        ),
        "rb",
    ) as f:
        cols = pd.Index(f.readline().decode().replace('"', "").split())
        pos = cols.get_indexer(sample.index)
        if (pos < 0).any() or not sample.index.is_unique:
            raise ValueError("CRC cell mismatch")
        genes, rows = [], []
        for line in f:
            g, values = line.split(b" ", 1)
            v = np.fromstring(values, sep=" ", dtype=np.float32)
            if len(v) != len(cols):
                raise ValueError("CRC width")
            genes.append(g.decode().strip('"'))
            rows.append(sparse.csr_matrix(v[pos]))
    unique = ~pd.Index(genes).duplicated(keep=False)
    x = sparse.vstack(rows).T.tocsr()[:, unique]
    bind(
        root,
        "crc",
        x,
        pd.Index(genes)[unique].tolist(),
        sample.index.tolist(),
        sample.Sample.tolist(),
        "colon",
    )


FEATURES = [
    "identity::" + p
    for p in (
        "DEN.CD2",
        "DEN.CD1",
        "DEN.PDC",
        "DEN.MRG",
        "MYL.MON",
        "MYL.RTM",
        "MYL.MDM",
    )
]


def features(root, study):
    from bra_s6 import score

    b = json.loads((root / "binding.json").read_text())
    x = sparse.load_npz(root / "x.npz")
    frame, report = score(
        root, study, log_expression=x, study_ids=[study] * len(b["labels"]), **b
    )
    from bra_s6 import DC_COLUMN

    return frame[FEATURES + [DC_COLUMN]].copy(), b["frozen_sha256"]


def evaluate(lung, root):
    from contextlib import chdir

    import replay_genomic as old
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score

    training = []
    pins = {}
    for study in ["kim", "zil"]:
        f, pins[study] = features(lung / (study + "2"), study)
        with chdir(lung):
            old.verify("lung_" if study == "kim" else "GSE127465")
            f["target"] = old.families(study, old.tissue(study).loc[f.index])
        training.append(f[f.target.isin(["MYL", "DEN"])])
    train = pd.concat(training)
    model = LogisticRegression(
        class_weight="balanced", random_state=42, max_iter=1000
    ).fit(train[FEATURES], train.target == "DEN")
    f, pins["crc"] = features(root, "crc")
    from bra_s6 import DC_COLUMN

    f["combined"] = f[DC_COLUMN]
    np.testing.assert_allclose(
        f["combined"], model.decision_function(f[FEATURES]), atol=1e-6
    )
    m = crc(Path(".")).loc[f.index]
    f["patient"] = m.Sample
    f["type"] = m.Sub_ClusterID
    f = f[f.type.isin([f"hM{i:02}" for i in range(2, 14)])]
    result = {}
    for label, types in [
        ("all", ["hM02", "hM03", "hM04"]),
        ("pDC", ["hM02"]),
        ("cDC2", ["hM03"]),
        ("cDC1", ["hM04"]),
    ]:
        data = f[f.type.isin(types) | f.type.ge("hM05")]
        rows = []
        for _, g in data.groupby("patient"):
            y = g.type.isin(types)
            if y.nunique() == 2:
                rows.append([roc_auc_score(y, g[c]) for c in (FEATURES[0], "combined")])
        a = np.asarray(rows)
        change = a[:, 1] - a[:, 0]
        result[label] = dict(
            paired_patients=len(a),
            positive=int(data.type.isin(types).sum()),
            negative=int(data.type.ge("hM05").sum()),
            baseline=a[:, 0].mean(),
            combined=a[:, 1].mean(),
            delta_ci=np.quantile(
                np.random.default_rng(42).choice(change, (2000, len(a))).mean(axis=1),
                [0.025, 0.975],
            ).tolist(),
        )
    return dict(
        weights=model.coef_[0].tolist(),
        intercept=model.intercept_[0],
        frozen=pins,
        training=train.target.value_counts().to_dict(),
        test_patients=f.patient.nunique(),
        comparisons=result,
    )


if __name__ == "__main__":
    import sys

    root = Path("crc17")
    if not root.exists():
        prepare(Path("."), root)
    print(json.dumps(evaluate(Path(sys.argv[1]), root), indent=2, allow_nan=False))
