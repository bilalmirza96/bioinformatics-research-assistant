"""Public Phase 16 controls only. Run from a folder containing the pinned originals."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import numpy as np
import pandas as pd
from scipy import sparse, io
from replay_s6 import bind, compare
from bra_records import digest

PINS = """
614f0e3e831c03dad88086e2d1e0bce9505d19b9ef2d567a6e97bc8e120a31c4  GSE127465_gene_names_human_41861.tsv.gz
74d07d798bb0dd09078e4bd19267c55541c29fa8752d102740d318fc90d503a5  GSE127465_human_cell_metadata_54773x25.tsv.gz
899ef3c67fc7505d4ce3f9d184897513a47bb9c3b2f06234a5dc3b52d6c3915b  GSE127465_human_counts_normalized_54773x41861.mtx.gz
9d017652a31a489c1f62cacc436936d48a5b07bb554fc0dbe602da7474532205  lung_cell_annotation.gz
b44a9c6635d0b59ec66b5eb6b40b40e7292c3a75aaf8afc4f933eb0550a26372  lung_raw_UMI_matrix.gz
11788bd5308c7de7a7ac89cd164d523b889ab465e7faa282c94315732be2f88b  target.rdata.gz
adb419505fe7fd7859a423ab089a1dd93f78fbbdf74b97488f5b8e73e712f57f  target.txt
"""


def verify(prefix):
    for line in PINS.strip().splitlines():
        pin, name = line.split()
        if name.startswith(prefix):
            with open(name, "rb") as f:
                if hashlib.file_digest(f, "sha256").hexdigest() != pin:
                    raise ValueError("Public input changed: " + name)


def tissue(study):
    if study == "kim":
        meta = pd.read_csv("lung_cell_annotation.gz", sep="\t", index_col=0)
        meta = meta[meta.Sample.str.startswith("LUNG_T")].copy()
        meta["Patient"] = meta.Sample
    else:
        meta = pd.read_csv("GSE127465_human_cell_metadata_54773x25.tsv.gz", sep="\t")
        meta.index = meta.index.astype(str)
        meta = meta[meta.Tissue == "tumor"]
    if not meta.index.is_unique or meta.Patient.isna().any():
        raise ValueError("Missing sample identities")
    return meta


def lung(root, study):
    verify("lung_" if study == "kim" else "GSE127465")
    meta = tissue(study)
    selection = np.sort(
        np.random.default_rng(42).choice(
            len(meta), min(len(meta), 16000), replace=False
        )
    )
    sample = meta.iloc[selection]
    if study == "kim":
        with gzip.open("lung_raw_UMI_matrix.gz", "rb") as f:
            cols = pd.Index(f.readline().decode().strip().split("\t")[1:])
            pos = cols.get_indexer(sample.index)
            if (pos < 0).any():
                raise ValueError("Missing Kim ID")
            genes, rows = [], []
            for line in f:
                g, values = line.split(b"\t", 1)
                v = np.fromstring(values, sep="\t", dtype=np.int32)
                if len(v) != len(cols):
                    raise ValueError("Misaligned counts")
                genes.append(g.decode())
                rows.append(sparse.csr_matrix(v[pos], dtype=np.float32))
            x = sparse.vstack(rows).T.tocsr()
    else:
        with gzip.open("GSE127465_gene_names_human_41861.tsv.gz", "rt") as f:
            genes = f.read().splitlines()
        x = (
            io.mmread("GSE127465_human_counts_normalized_54773x41861.mtx.gz")
            .tocsr()[sample.index.astype(int)]
            .astype(np.float32)
        )
    unique = ~pd.Index(genes).duplicated(keep=False)
    x = x[:, unique]
    depth = np.asarray(x.sum(axis=1)).ravel()
    if (depth <= 0).any():
        raise ValueError("Empty profiles")
    x = x.multiply((10000 / depth)[:, None]).tocsr()
    np.log1p(x.data, out=x.data)
    bind(
        root,
        study,
        x,
        pd.Index(genes)[unique].tolist(),
        sample.index.tolist(),
        sample.Patient.tolist(),
        "lung",
    )


def target_data():
    verify("target.")
    with tempfile.TemporaryDirectory() as directory:
        d = Path(directory)
        subprocess.run(
            [
                "Rscript",
                "--vanilla",
                "-e",
                """
library(Matrix)
d <- commandArgs(TRUE)[1]
load(gzcon(gzfile("target.rdata.gz","rb")))
stopifnot(inherits(df.small,"dgCMatrix"))
writeLines(rownames(df.small),file.path(d,"genes"))
writeLines(colnames(df.small),file.path(d,"ids"))
writeBin(df.small@i,file.path(d,"i"))
writeBin(df.small@p,file.path(d,"p"))
writeBin(df.small@x,file.path(d,"x"))
""",
                str(d),
            ],
            check=True,
        )
        genes = pd.Index((d / "genes").read_text().splitlines())
        ids = (d / "ids").read_text().splitlines()
        x = sparse.csr_matrix(
            (
                np.fromfile(d / "x", np.float64).astype(np.float32),
                np.fromfile(d / "i", np.int32),
                np.fromfile(d / "p", np.int32),
            ),
            shape=(len(ids), len(genes)),
        )
    obs = pd.read_csv(
        "target.txt", sep="\t", index_col="cell_id", dtype=str, keep_default_na=False
    )
    if not obs.index.is_unique or len(set(ids)) != len(ids) or "TP53" not in genes:
        raise ValueError("Check cell and gene identifiers")
    return x[:, genes != "TP53"], obs.loc[ids]


def target(root):
    from sklearn.model_selection import GroupKFold
    from sklearn.linear_model import SGDClassifier
    from sklearn.preprocessing import normalize
    from bra_malignancy import genomic_review

    x, meta = target_data()
    exact = meta["genotype.exact_match"].eq("TRUE")
    ref = (
        meta["genotype.classification"]
        .map(
            {
                "TP53_multihit_HOM": "multihit",
                "TP53_multihit_M2": "multihit",
                "preleukemic": "preleukemic",
            }
        )
        .where(exact)
        .fillna("unknown")
    )
    usable = ref != "unknown"
    y = ref[usable].to_numpy()
    donors = meta.donor[usable].to_numpy()
    ids = meta.index[usable].to_numpy()
    x = x[usable.to_numpy()]
    depth = np.asarray(x.sum(axis=1)).ravel()
    if (depth <= 0).any():
        raise ValueError("Empty cell")
    x = x.multiply((10000 / depth)[:, None]).tocsr()
    np.log1p(x.data, out=x.data)
    x = normalize(x)
    calls = np.full(len(y), "", dtype=object)
    folds = []
    for train, test in GroupKFold(n_splits=5).split(x, y, donors):
        source = sorted(set(donors[train]))
        model = SGDClassifier(
            loss="log_loss", class_weight="balanced", random_state=42, max_iter=1000
        )
        model.fit(x[train], y[train])
        candidates = model.predict(x[test]).tolist()
        payload = dict(
            candidates=candidates,
            cell_order=digest(ids[test].tolist()),
            training_donors=source,
        )
        rec = dict(payload=payload, sha256=digest(payload))
        if set(source) & set(donors[test]) or (calls[test] != "").any():
            raise ValueError("Fold leakage or duplicate predictions")
        calls[test] = candidates
        folds.append(rec["sha256"])
    root.mkdir()
    (root / "freeze.json").write_text(
        json.dumps(
            dict(order=digest(ids.tolist()), folds=folds, predictions=calls.tolist())
        )
    )
    info = dict(
        total=len(meta),
        excluded=int((~usable).sum()),
        folds=folds,
        donors=len(set(donors)),
        automatic_assignment=False,
    )
    if set(calls) != {"multihit", "preleukemic"}:
        raise ValueError("Incomplete fold coverage")
    rows = [
        dict(
            cell=i,
            donor=d,
            evidence="multihit_clone" if r == "multihit" else "precursor",
            qc_pass=True,
        )
        for i, d, r in zip(ids, donors, y)
    ]
    evidence = dict(
        rows=rows,
        sha256=digest(rows),
        assay="paired_targeted_genotype",
        origin="Zenodo 8060602 exact targeted multihit vs preleukemic annotations",
    )
    _, review = genomic_review(meta.index, meta.donor, ["all"] * len(meta), [evidence])
    info["genomic_support"] = review["populations"]["all"]
    mixed = sorted(set(donors[y == "multihit"]) & set(donors[y == "preleukemic"]))
    info["mixed_donors"] = len(mixed)
    for key in ["multihit", "preleukemic"]:
        label = key
        hit = y == label
        by = (
            pd.Series((calls[hit] == label).astype(float))
            .groupby(donors[hit])
            .mean()
            .values
        )
        info[key] = dict(
            cells=int(hit.sum()),
            donors=len(by),
            correct=int((calls[hit] == label).sum()),
            mixed_donor_mean=float(
                np.mean([np.mean(calls[hit & (donors == d)] == label) for d in mixed])
            )
            if mixed
            else None,
            donor_mean=float(by.mean()),
            donor_interval=np.quantile(
                np.random.default_rng(42).choice(by, size=(2000, len(by))).mean(axis=1),
                [0.025, 0.975],
            ).tolist(),
        )
    return info


def families(study, sample):
    if study == "kim":
        major = sample["Cell_type.refined"]
        minor = sample["Cell_subtype"]
        y = major.map(
            {
                "Endothelial cells": "END",
                "T/NK cells": "other",
                "B lymphocytes": "other",
                "MAST cells": "other",
            }
        )
        y.loc[
            major.eq("Fibroblasts")
            & minor.isin(
                ["COL13A1+ matrix FBs", "COL14A1+ matrix FBs", "Myofibroblasts"]
            )
        ] = "FIB"
        y.loc[
            major.eq("Myeloid cells")
            & minor.isin(["Alveolar Mac", "mo-Mac", "Pleural Mac", "Monocytes"])
        ] = "MYL"
        y.loc[major.eq("Myeloid cells") & minor.str.endswith("DCs", na=False)] = "DEN"
    else:
        major = sample["Major cell type"]
        minor = sample["Minor subset"]
        y = major.map(
            {
                "Endothelial cells": "END",
                "Fibroblasts": "FIB",
                "tpDC": "DEN",
                "tT cells": "other",
                "tB cells": "other",
                "tMast cells": "other",
                "tNK cells": "other",
                "tPlasma cells": "other",
            }
        )
        y.loc[minor.str.startswith("tDC", na=False)] = "DEN"
        y.loc[minor.str.match("t(Mac|Mono[0-9])", na=False)] = "MYL"
    return y.fillna("excluded").to_numpy()


def assess(root, study):
    from sklearn.metrics import roc_auc_score
    from bra_s6 import IDENTITY_CHECKS

    frame, report, binding = compare(root, study)
    sample = tissue(study).loc[frame.index]
    if sample.Patient.tolist() != binding["donor_ids"]:
        raise ValueError("Donor mismatch")
    truth = families(study, sample)
    results = {}
    for key, parent in IDENTITY_CHECKS.items():
        cols = [key, "identity::" + parent]
        if not set(cols) <= set(frame):
            results[key] = dict(gap="panel_unavailable")
            continue
        scores = frame[cols].to_numpy()
        positives = truth == key.split(".")[0]

        def contrast(mask):
            rows = []
            for donor in sorted(set(sample.Patient)):
                keep = (sample.Patient.to_numpy() == donor) & mask
                y = positives[keep]
                if y.any() and not y.all():
                    rows.append([roc_auc_score(y, x) for x in scores[keep].T])
            if not rows:
                return dict(gap="no_paired_comparator")
            a = np.array(rows)
            draws = (
                np.random.default_rng(42)
                .choice(a, size=(2000, len(a)), axis=0)
                .mean(axis=1)
            )
            return dict(
                donors=len(a),
                positives=int(positives.sum()),
                state=float(a[:, 0].mean()),
                identity=float(a[:, 1].mean()),
                delta=float((a[:, 1] - a[:, 0]).mean()),
                intervals=np.quantile(
                    np.column_stack([draws, draws[:, 1] - draws[:, 0]]),
                    [0.025, 0.975],
                    axis=0,
                ).T.tolist(),
            )

        results[key] = contrast(truth != "excluded")
        if parent in ("DEN.CD2", "MYL.MDM"):
            results[key]["myeloid_vs_dendritic"] = contrast(
                np.isin(truth, ["MYL", "DEN"])
            )
    return dict(
        study=study,
        profiles=len(frame),
        included=int((truth != "excluded").sum()),
        freeze=report["frozen_sha256"],
        scores=report["scores_sha256"],
        catalog=report["catalog_sha256"],
        comparisons=results,
    )


def paired_brain(root):
    """Revisit Phase 14 with author clone labels kept apart from RNA candidates."""
    import replay_glioma as g
    from bra_malignancy import genomic_review

    ids, record = g.predict(Path.cwd())
    root.mkdir()
    (root / "freeze.json").write_text(json.dumps(record))
    with gzip.open(g.verified(Path.cwd(), g.DNA), "rt") as f:
        paired = set(f.readline().strip().split("\t")[4:])
    ann = pd.read_csv(g.verified(Path.cwd(), g.CLONES), index_col="cellid")
    mapping = {
        "Normal cell": "host_control",
        **{f"GBM clone {i}": "tumor_clone" for i in (1, 2, 3)},
    }
    rows = [
        dict(
            cell=i,
            donor="brain",
            qc_pass=True,
            evidence=mapping[ann.at[i, "Clone_type"]],
        )
        for i in ids
        if i in paired and pd.notna(ann.at[i, "Clone_type"])
    ]
    dna = dict(
        rows=rows,
        sha256=digest(rows),
        assay="paired_scDNA",
        origin="GSE185269 Clone_type intersect paired DNA columns",
    )
    d = record["payload"]
    _, review = genomic_review(
        ids, ["brain"] * len(ids), d["populations"], [dna], d["candidates"]
    )
    from collections import Counter

    counts = Counter()
    for population in review["populations"].values():
        counts.update(population)
    return dict(reused=True, total=len(ids), counts=counts, review=review)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--study", choices=["target", "kim", "zil", "brain"], required=True
    )
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Use a fresh output directory")
    if args.study in ("kim", "zil"):
        lung(args.out, args.study)
        report = assess(args.out, args.study)
    else:
        report = (target if args.study == "target" else paired_brain)(args.out)
    (args.out / "summary.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )
