"""Offline GSE132465 development replay. See docs/reviews/phase13.md for exact inputs."""

import argparse
import gzip
import hashlib
import json
import os
import sys
import zlib
from pathlib import Path

sys.path.insert(
    0,
    str(
        Path(__file__).resolve().parents[1]
        / "bioinformatics-research-assistant"
        / "tools"
    ),
)

from bra_records import digest
from bra_transfer import audit_predictions, control, pair_control

# These checks cover the exact public inputs, including the HDF5 chunk layout.
PINS = """f435bb2651ff5297d0c24a99daf58850ed67ae1ed6c5ef05fad48fa3f0186670  GSE178341.h5
42ed840feb62aec786f092a18ea8c0cb88d07f919df207cc8f12dc2b08e96699  GSE178341_cluster.csv.gz
0452149b0bcff9660951de87913b82a4d72784c08d0c782e49395f756a4b9853  GSE178341_metatables.csv.gz
583c7d9b150b5919737a767b57cfecfd1fa6d472903ead9b4d8052aff3792241  wu/count_matrix_barcodes.tsv
a2a40b1ea2eab43ccf784d25fa25467be6dd05897bf551f2459e172442048d88  wu/count_matrix_genes.tsv
0de970612a7559e6fdbb7d66bf899275155561e5becc79d5bd0575df40b3f9a4  wu/count_matrix_sparse.mtx
2de14f17546839a859464aba6f29de5575b96cb79351c4604c9286f15969e268  wu/metadata.csv
deff856c7fe1d2c845af5b31e1c65a1dd95ea29541772a66c89bda3aaa8c0666  GSE132465-counts.gz
4bf2ebdadc88da53b0c46e654a6576e841925addc25c981d7cdbc0d988b4677c  GSE132465-meta.gz"""


def verify():
    for line in PINS.strip().splitlines():
        token, path = line.split()
        with open(path, "rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != token:
                raise ValueError("Unexpected public input: " + path)


def choose(n):
    return np.sort(np.random.default_rng(20261216).choice(n, 24000, replace=False))


def wu():
    genes = Path("wu/count_matrix_genes.tsv").read_text().splitlines()
    bars = np.array(Path("wu/count_matrix_barcodes.tsv").read_text().splitlines())
    selected = choose(len(bars))
    lookup = np.full(len(bars), -1, np.int32)
    lookup[selected] = np.arange(len(selected))
    parts = []
    n = 0
    for part in pd.read_csv(
        "wu/count_matrix_sparse.mtx",
        sep=" ",
        skiprows=2,
        header=None,
        dtype=np.int32,
        chunksize=2500000,
    ):
        n += len(part)
        ids = lookup[part[1].values - 1]
        mask = ids >= 0
        parts.append(
            np.array([ids[mask], part[0].values[mask] - 1, part[2].values[mask]])
        )
    assert n == 177994136
    r, c, v = np.concatenate(parts, axis=1)
    x = sp.csr_matrix((v.astype(np.float32), (r, c)), shape=(len(selected), len(genes)))
    del r, c, v, parts
    bars = bars[selected]
    donor = [s.split("_")[0] for s in bars]

    return x, genes, bars, donor


def subset(file, ds, positions):
    # GEO matrix contains 3-4 GiB uncompressed, byte-shuffled HDF5 chunks.
    assert ds.ndim == 1 and ds.id.get_create_plist().get_nfilters() == 2
    assert ds.shuffle and ds.compression == "gzip"
    block = ds.chunks[0]
    size = ds.dtype.itemsize
    dest = np.empty((len(positions), size), dtype=np.uint8)
    assert (
        positions[0] >= 0
        and positions[-1] < len(ds)
        and np.all(positions[1:] > positions[:-1])
    )
    for j in range(ds.id.get_num_chunks()):
        ch = ds.id.get_chunk_info(j)
        origin = ch.chunk_offset[0]
        assert not ch.filter_mask and origin == j * block
        file.seek(ch.byte_offset)
        remaining = ch.size
        stream = zlib.decompressobj()
        at = 0
        while remaining:
            b = file.read(min(remaining, 65536))
            assert b
            remaining -= len(b)
            raw = stream.decompress(b)
            end = at + len(raw)
            while at < end:
                plane, offset = divmod(at, block)
                count = min(end - at, block - offset)
                i, k = np.searchsorted(
                    positions,
                    np.array(
                        [origin + offset, origin + offset + count],
                        dtype=positions.dtype,
                    ),
                )
                if k > i:
                    start = len(raw) - (end - at)
                    dest[i:k, plane] = np.frombuffer(raw, np.uint8, count, start)[
                        positions[i:k] - (origin + offset)
                    ]
                at += count
        assert stream.eof and at == block * size
    return dest.view(ds.dtype).ravel()


def read(choose):
    with h5py.File("GSE178341.h5") as h, open("GSE178341.h5", "rb") as file:
        m = h["matrix"]
        p = m["indptr"][:].astype(np.int64)
        keep = choose(len(p) - 1)
        bars = m["barcodes"].asstr()[:][keep]
        features = m["features/name"].asstr()[:].tolist()
        assert m["shape"][:].tolist() == [len(features), len(p) - 1]
        sizes = p[keep + 1] - p[keep]
        ptr = np.r_[0, sizes.cumsum()]
        pos = np.arange(ptr[-1], dtype=np.int32)
        pos += np.repeat((p[keep] - ptr[:-1]).astype(np.int32), sizes)
        data = subset(file, m["data"], pos).astype(np.float32)
        idx = subset(file, m["indices"], pos)
        assert (
            np.isfinite(data).all()
            and (data >= 0).all()
            and (data == np.floor(data)).all()
        )
        x = sp.csr_matrix((data, idx, ptr), shape=(len(keep), len(features)))
        x.check_format(full_check=True)
        assert x.has_canonical_format
        return x, features, bars, [s.split("_")[0] for s in bars]


def crc():
    with gzip.open("GSE132465-counts.gz", "rb") as f:
        cells = f.readline().decode().strip().split("\t")[1:]
        genes = []
        indices = []
        vals = []
        p = [0]
        for line in f:
            gene, values = line.split(b"\t", 1)
            genes.append(gene.decode())
            a = np.fromstring(values, dtype=np.int32, sep="\t")
            assert a.size == len(cells) and a.min() >= 0
            idx = np.flatnonzero(a).astype(np.int32)
            indices.append(idx)
            vals.append(a[idx].astype(np.float32))
            p.append(p[-1] + len(idx))
    x = sp.csc_matrix(
        (np.concatenate(vals), np.concatenate(indices), np.array(p)),
        shape=(len(cells), len(genes)),
    ).tocsr()

    return x, genes, cells, None


def normalize(x):
    depth = np.asarray(x.sum(axis=1)).ravel()
    assert np.all(depth > 0)
    x = x.multiply((10000 / depth)[:, None]).tocsr()
    np.log1p(x.data, out=x.data)

    return x


def source_labels(study, bars, donors):
    samples = pd.DataFrame({"bar": bars})
    if study == "wu":
        m = pd.read_csv("wu/metadata.csv", index_col=0).loc[samples.bar]
        assert np.array_equal(m["orig.ident"].to_numpy(), donors)

        def group(v):
            for prefix, code in [
                ("T cells", "TCL"),
                ("Cycling T", "TCL"),
                ("NKT", "TCL"),
                ("NK cells", "NKC"),
                ("B cells", "BPL"),
                ("Plasmablasts", "BPL"),
                ("Cancer", "MAL"),
                ("Endothelial", "END"),
                ("CAFs", "FIB"),
                ("PVL", "MUR"),
                ("Cycling PVL", "MUR"),
                ("DCs", "DEN"),
                ("Macrophage", "MYL"),
                ("Monocyte", "MYL"),
                ("Cycling_Myeloid", "MYL"),
                ("Luminal", "HOS"),
                ("Mature Luminal", "HOS"),
                ("Myoepithelial", "HOS"),
            ]:
                if v.startswith(prefix):
                    return code
            raise ValueError(v)

        truth = m.celltype_minor.map(group).to_numpy()

    else:
        m = pd.read_csv("GSE178341_cluster.csv.gz", index_col=0).loc[samples.bar]
        assert np.array_equal(
            pd.read_csv(
                "GSE178341_metatables.csv.gz",
                index_col=0,
                usecols=["cellID", "PatientTypeID"],
            )
            .loc[samples.bar, "PatientTypeID"]
            .str.split("_")
            .str[0]
            .to_numpy(),
            donors,
        )
        original = m.clMidwayPr.to_numpy()
        mapping = {
            "Epi": "EPI",
            "Plasma": "BPL",
            "B": "BPL",
            "TCD4": "TCL",
            "TCD8": "TCL",
            "Tgd": "TCL",
            "TZBTB16": "TCL",
            "Macro": "MYL",
            "Mono": "MYL",
            "Granulo": "MYL",
            "Endo": "END",
            "DC": "DEN",
            "Fibro": "FIB",
            "NK": "NKC",
            "Mast": "MST",
            "Peri": "MUR",
            "SmoothMuscle": "MUR",
            "ILC": "OTH",
            "Schwann": "OTH",
        }
        truth = np.array([mapping[v] for v in original])

    return ["OUT" if v in ("MAL", "HOS", "EPI", "OTH") else v for v in truth]


def target_labels(cells):
    a = pd.read_csv("GSE132465-meta.gz", sep="\t", index_col=0)
    t = a.Cell_subtype
    y = a.Cell_type.map(
        {
            "B cells": "BPL",
            "T cells": "TCL",
            "Myeloids": "MYL",
            "Mast cells": "MST",
            "Epithelial cells": "OUT",
        }
    ).fillna("?")
    y[t == "NK cells"] = "NKC"
    y[t == "cDC"] = "DEN"
    y[t == "Unknown"] = "?"
    y[t.isin(["Smooth muscle cells", "Pericytes"])] = "MUR"
    y[t.str.endswith("ECs")] = "END"
    y[t.isin(["Stromal 1", "Stromal 2", "Stromal 3", "Myofibroblasts"])] = "FIB"

    if a.index.tolist() != cells:
        raise ValueError("Check target cell order")
    return y.tolist(), a.Patient.tolist()


def save(out, name, payload):
    record = {"payload": payload, "sha256": digest(payload)}
    with (out / (name + ".json")).open("x") as f:
        json.dump(record, f, allow_nan=False)
    return record


def run(out):
    verify()
    data = {}
    groups = []
    donors = []
    for name in ("wu", "pelka", "crc"):
        print("Preparing", name, flush=True)
        x, genes, ids, donor = (
            wu() if name == "wu" else read(choose) if name == "pelka" else crc()
        )
        data[name] = (
            normalize(x),
            anndata.utils.make_index_unique(pd.Index(genes)).tolist(),
        )
        if donor is not None:
            groups.extend(source_labels(name, ids, donor))
            donors.extend(name + "/" + v for v in donor)
        else:
            cells = list(ids)
        del x
    common = sorted(set.intersection(*(set(v[1]) for v in data.values())))
    projected = {
        s: v[0][:, pd.Index(v[1]).get_indexer(common)] for s, v in data.items()
    }
    del data
    train = sp.vstack([projected["wu"], projected["pelka"]])
    target = projected["crc"]
    del projected
    records = {}
    for arm in ("ordinary", "balanced"):
        result = control(train, groups, donors, target, balanced=arm == "balanced")
        result.update(
            cell_order=digest(cells), gene_hash=digest(common), features=len(common)
        )
        records[arm] = save(out, arm, result)
    follow = pair_control(
        train,
        groups,
        donors,
        target,
        records["balanced"]["payload"]["candidates"],
        [("NKC", "TCL"), ("DEN", "MYL"), ("FIB", "MUR")],
    )
    follow.update(
        cell_order=digest(cells),
        gene_hash=digest(common),
        parent=records["balanced"]["sha256"],
    )
    records["pair"] = save(out, "pair", follow)
    truth, patients = target_labels(cells)
    for arm, record in records.items():
        result = audit_predictions(record, cells, truth, patients)
        save(out, arm + "-audit", result)
        print(arm, result["macro_f1"], record["sha256"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run without optimization to retain input checks")
    import anndata
    import h5py
    import numpy as np
    import pandas as pd
    import scipy.sparse as sp

    out = args.out.resolve()
    out.mkdir()
    os.chdir(args.data)
    run(out)
