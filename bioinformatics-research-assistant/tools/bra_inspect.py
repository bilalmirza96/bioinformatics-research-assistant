#!/usr/bin/env python3
"""bra_inspect.py - read what an input file is, before any method is chosen. Writes bra/inspection.json.

  python3 bra_inspect.py <data path> [--root <project>] [--donor-key <obs column>] [--sample <n>]
                         [--r-facts <json written by the R recipe>] [--json]

<data path> is one of:
  .h5ad                      read with h5py (anndata reads odd obs encodings when importable). If h5py is not
                             importable the tool restarts itself with ~/.venvs/data/bin/python when that exists;
                             otherwise every fact is "unknown" and says why
  10x / Space Ranger folder  standard library only: matrix.mtx(.gz) header and first entries, features.tsv(.gz),
                             spatial/scalefactors_json.json, binned_outputs/square_NNNum folder names. A folder that
                             holds only a 10x .h5 matrix needs h5py
  10x .h5 matrix             h5py
  .rds                       not read (readRDS loads the whole object). Facts are "unknown: needs R"; run the R
                             recipe in skills/internal/intake/SKILL.md and pass its JSON with --r-facts
  .csv / .tsv / .txt (.gz)   standard library only: a counts table

Each fact is {"value", "status", "how"}:
  observed   read from the data by this tool
  declared   taken from a name or a label (an obs column called "patient", a folder called square_002um, the R
             recipe's report). True only if the name means what it says
  unknown    could not be established; "how" says why. The gate then blocks only the methods that need the fact

Facts: format, matrices (per matrix: dtype, shape, sample statistics), layers, count_provenance, counts_matrix,
n_cells, n_genes, donor_key, cells_per_donor, mito_prefix, spatial_platform, spatial_bin_size_um,
spatial_coordinates. The contract is checked by `bra_gate.py inspect`.

Count provenance: a sample of stored non-zero values (default 20,000, seed 42) is tested for whole numbers.
"integer" is evidence of raw counts, not proof: rounded, scaled-to-integer or downsampled data pass the same test.
"non_integer" is proof that the matrix is not raw counts.

The tool never builds a dense matrix and never reads a whole matrix: shapes and names come from headers, values
from a sample. In a gzip matrix.mtx the sample is the first entries (a gzip stream has no random access). A table
of at most 1 GB is read once, line by line, for its row count and row names; a larger one is read at its head only.

Running the tool again on the same path replaces that path's entry; other inputs stay.
Exit codes: 0 written, 2 usage or file error.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import gzip
import json
import os
import random
import re
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bra_gate as G  # noqa: E402

OUT = G.INSPECTION_FILE
SEED = G.SEED
DEFAULT_SAMPLE = 20000
DATA_PY = Path.home() / ".venvs/data/bin/python"
TABLE_FULL_SCAN = 1 << 30          # a table up to this size is read once in full; a larger one at its head only
TABLE_HEAD_ROWS = 5000
TABLE_SAMPLE_ROWS = 200
MAX_LAYERS = 8
MAX_DONORS_LISTED = 200
DONOR_NAMES = ("donor_id", "donor", "patient_id", "patient", "individual_id", "individual", "subject_id",
               "subject", "participant_id", "participant")
DONOR_LIKE = re.compile(r"donor|patient|individual|subject|participant", re.I)
SYMBOL_COLUMNS = ("feature_name", "gene_symbols", "gene_symbol", "symbol", "gene_name", "gene_short_name", "name")
ENSEMBL = re.compile(r"^ENS[A-Z]*G\d{6,}")
BIN_DIR = re.compile(r"^square_(\d{3})um$")
CAVEAT = "Whole numbers are evidence of raw counts, not proof (rounded or rescaled data pass the same test)."


def fact(value, status: str, how: str) -> dict:
    return {"value": value, "status": status, "how": how}


def unknown(how: str) -> dict:
    return fact(None, "unknown", how)


def blank_facts(why: str) -> dict:
    return {k: unknown(why) for k in G.INSPECTION_FACTS}


def _h5py():
    try:
        import h5py
        import numpy
        return h5py, numpy
    except ImportError:
        return None, None


def is_hdf5(p: Path) -> bool:
    """HDF5 by its signature, so an .h5ad with an odd file name is still read."""
    try:
        with open(p, "rb") as f:
            return f.read(8) == b"\x89HDF\r\n\x1a\n"
    except OSError:
        return False


def file_stamp(p: Path) -> dict:
    st = p.stat()
    return {"path": str(p), "size": st.st_size, "mtime_ns": st.st_mtime_ns}


# ----------------------------------------------------------------------------------------- shared pieces
def integer_verdict(values) -> dict:
    """values: non-zero numbers from a sample. Returns the statistics and the verdict for one matrix."""
    vals = [float(v) for v in values if v == v and v not in (float("inf"), float("-inf")) and v != 0]
    if not vals:
        return {"sampled": 0, "verdict": "unknown"}
    non_int = sum(1 for v in vals if v != round(v))
    lo, hi = min(vals), max(vals)
    return {"sampled": len(vals), "non_integer": non_int, "min": lo, "max": hi,
            "verdict": "integer" if non_int == 0 and lo >= 0 else "non_integer"}


def provenance_facts(matrices: dict, how_sampled: str) -> tuple[dict, dict]:
    """count_provenance and counts_matrix from the per-matrix verdicts. Any integer matrix makes the input usable
    for count models; the fact names which matrix it is."""
    ints = [k for k, m in matrices.items() if m.get("verdict") == "integer"]
    nons = [k for k, m in matrices.items() if m.get("verdict") == "non_integer"]
    if ints:
        k = ints[0]
        m = matrices[k]
        how = (f"{k}: {m['sampled']} non-zero values {how_sampled}, all whole numbers >= 0 (max {m['max']:g}). "
               + CAVEAT)
        if nons:
            how += f" Not counts: {', '.join(nons)}."
        return fact("integer", "observed", how), fact(k, "observed", "the first matrix whose sample is all whole numbers")
    if nons:
        k = nons[0]
        m = matrices[k]
        how = (f"{', '.join(nons)}: sampled values are not whole numbers (for example {k}: {m['non_integer']} of "
               f"{m['sampled']}, range {m['min']:g} to {m['max']:g}). These matrices are not raw counts.")
        return fact("non_integer", "observed", how), unknown("no sampled matrix holds whole numbers only")
    return unknown("no non-zero value could be sampled from any matrix"), unknown("no matrix was sampled")


def mito_fact(names: list[str], source: str) -> dict:
    up = sum(1 for g in names if g.startswith("MT-"))
    lo = sum(1 for g in names if g.startswith("mt-"))
    if up and up >= lo:
        return fact("MT-", "observed", f"{up} of {len(names)} gene names in {source} start with MT- (human-style symbols)")
    if lo:
        return fact("mt-", "observed", f"{lo} of {len(names)} gene names in {source} start with mt- (mouse-style symbols)")
    ens = sum(1 for g in names[:2000] if ENSEMBL.match(g))
    why = "the names are Ensembl ids" if ens > len(names[:2000]) / 2 else "mitochondrial genes may have been removed"
    return unknown(f"no gene name in {source} starts with MT- or mt- ({len(names)} names; {why}). "
                   "Mitochondrial QC needs a gene list instead of a prefix")


def donor_summary(counts: dict, col: str, why: str) -> tuple[dict, dict]:
    ns = sorted(counts.values())
    value = {"n_donors": len(ns), "min": ns[0], "median": statistics.median(ns), "max": ns[-1]}
    if len(ns) <= MAX_DONORS_LISTED:
        value["counts"] = dict(sorted(counts.items()))
    how = f"cells counted per value of obs['{col}']; a donor only if that column holds one value per person"
    return fact(col, "declared", why), fact(value, "declared", how)


def pick_donor_column(columns: list[str], asked: str | None) -> tuple[str | None, str]:
    if asked:
        if asked in columns:
            return asked, f"--donor-key {asked} (named by the caller)"
        return None, f"--donor-key {asked} is not an obs column; columns: {', '.join(columns[:40])}"
    low = {c.lower(): c for c in columns}
    hits = [low[n] for n in DONOR_NAMES if n in low] + [c for c in columns if DONOR_LIKE.search(c)]
    hits = list(dict.fromkeys(hits))
    if not hits:
        return None, ("no obs column is named like a donor (donor, patient, individual, subject, participant). "
                      f"Name it with --donor-key; columns: {', '.join(columns[:40])}")
    others = f"; other candidates: {', '.join(hits[1:])}" if len(hits) > 1 else ""
    return hits[0], f"obs column '{hits[0]}' is named like a donor key{others}. Not checked against the metadata"


def no_spatial(why: str) -> dict:
    return {"spatial_platform": fact("none", "observed", why),
            "spatial_bin_size_um": unknown("not spatial data: " + why),
            "spatial_coordinates": fact(False, "observed", why)}


# ----------------------------------------------------------------------------------------- h5 (h5ad, 10x h5)
def _strs(ds) -> list[str]:
    if hasattr(ds, "keys"):
        from anndata.io import read_elem
        values = read_elem(ds)
    else:
        values = ds[()].tolist()
    return [x.decode("utf-8", "replace") if isinstance(x, bytes) else str(x) for x in values]


def _matrix_shape(node, h5py):
    if isinstance(node, h5py.Dataset):
        return tuple(int(x) for x in node.shape)
    for key in ("shape", "h5sparse_shape"):
        if key in node.attrs:
            return tuple(int(x) for x in node.attrs[key])
    if "shape" in node:                                   # 10x h5: features x barcodes
        return tuple(int(x) for x in node["shape"][()])
    return None


def _sample_h5_matrix(node, n: int, rng: random.Random, h5py, np) -> dict:
    """Non-zero values from a sparse group (blocks of its data vector) or a dense dataset (single rows)."""
    if isinstance(node, h5py.Dataset):
        if node.ndim != 2 or not node.shape[0]:
            return {"dtype": str(node.dtype), "storage": "dense", "sampled": 0, "verdict": "unknown"}
        rows = sorted(rng.sample(range(node.shape[0]), min(64, node.shape[0])))
        got: list = []
        for r in rows:
            v = np.asarray(node[r, :]).ravel()
            got.extend(v[v != 0].tolist())
            if len(got) >= n:
                break
        out = integer_verdict(got[:n])
        out.update(dtype=str(node.dtype), storage="dense", read=f"{len(rows)} rows at most")
        return out
    if "data" not in node:
        return {"dtype": "?", "storage": "unreadable group", "sampled": 0, "verdict": "unknown"}
    data = node["data"]
    nnz = int(data.shape[0])
    if nnz <= n:
        vals = data[()].tolist()
    else:
        block = max(1, n // 32)
        starts = sorted(rng.randrange(0, nnz - block + 1) for _ in range(32))
        vals = []
        for s in starts:
            vals.extend(data[s:s + block].tolist())
    out = integer_verdict(vals)
    enc = node.attrs.get("encoding-type") or node.attrs.get("h5sparse_format") or "sparse"
    out.update(dtype=str(data.dtype), storage=enc.decode() if isinstance(enc, bytes) else str(enc), nnz=nnz)
    return out


def _obs_columns(obs, h5py) -> list[str]:
    if isinstance(obs, h5py.Dataset):                     # legacy compound table
        return [c for c in (obs.dtype.names or ()) if c != "index"]
    idx = obs.attrs.get("_index", "_index")
    idx = idx.decode() if isinstance(idx, bytes) else idx
    return [k for k in obs.keys() if k not in (idx, "__categories")]


def _column_counts(obs, col: str, h5py, np) -> dict | None:
    """Cells per value of one obs column, or None when the encoding is not one this tool reads."""
    from collections import Counter

    def dec(xs):
        return [x.decode("utf-8", "replace") if isinstance(x, bytes) else str(x) for x in xs]

    if isinstance(obs, h5py.Dataset):
        return dict(Counter(dec(obs.fields(col)[()].tolist())))
    node = obs[col]
    codes = cats = None
    if isinstance(node, h5py.Group):
        if "codes" in node and "categories" in node:
            codes, cats = node["codes"][()], _strs(node["categories"])
        else:
            try:                                          # nullable or other encodings: let anndata decode
                from anndata.io import read_elem
            except ImportError:
                try:
                    from anndata.experimental import read_elem
                except ImportError:
                    return None
            return dict(Counter(str(x) for x in list(read_elem(node))))
    elif "__categories" in obs and col in obs["__categories"]:
        codes, cats = node[()], _strs(obs["__categories"][col])
    if codes is not None:
        codes = np.asarray(codes)
        bc = np.bincount(codes[codes >= 0], minlength=len(cats))
        return {cats[i]: int(k) for i, k in enumerate(bc) if k}
    return dict(Counter(dec(node[()].tolist())))


def _var_names(var, h5py) -> tuple[list[str], str]:
    """Gene names for the mito test: the var index, or a symbol column when the index holds Ensembl ids."""
    if isinstance(var, h5py.Dataset):
        names = var.dtype.names or ()
        col = "index" if "index" in names else (names[0] if names else None)
        return ([x.decode("utf-8", "replace") if isinstance(x, bytes) else str(x)
                 for x in var.fields(col)[()].tolist()] if col else []), "var index"
    idx = var.attrs.get("_index", "_index")
    idx = idx.decode() if isinstance(idx, bytes) else idx
    names = _strs(var[idx]) if idx in var else []
    if names and not any(g.startswith(("MT-", "mt-")) for g in names):
        for c in SYMBOL_COLUMNS:
            if c not in var:
                continue
            node = var[c]
            alt = _strs(node["categories"]) if isinstance(node, h5py.Group) and "categories" in node else \
                _strs(node) if isinstance(node, h5py.Dataset) else []
            if any(g.startswith(("MT-", "mt-")) for g in alt):
                return alt, f"var['{c}']"
    return names, "var index"


def inspect_h5ad(path: Path, n: int, donor_key: str | None, rng: random.Random) -> tuple[dict, str]:
    h5py, np = _h5py()
    if h5py is None:
        return blank_facts("h5py is not importable in this Python; run the tool with ~/.venvs/data/bin/python"), "none"
    facts: dict = {}
    with h5py.File(path, "r") as f:
        targets = {}
        if "X" in f:
            targets["X"] = f["X"]
        if "raw" in f and "X" in f["raw"]:
            targets["raw/X"] = f["raw"]["X"]
        layer_names = sorted(f["layers"].keys()) if "layers" in f else []
        for name in layer_names[:MAX_LAYERS]:
            targets[f"layers/{name}"] = f["layers"][name]
        matrices = {}
        for key, node in targets.items():
            m = _sample_h5_matrix(node, n, rng, h5py, np)
            shp = _matrix_shape(node, h5py)
            m["shape"] = list(shp) if shp else None
            matrices[key] = m
        facts["format"] = fact("h5ad", "observed", "HDF5 file with the AnnData layout")
        facts["matrices"] = fact(matrices, "observed", f"dtype and shape from the HDF5 header; values from a sample of "
                                                       f"at most {n} stored non-zero values per matrix (seed {SEED})")
        how_layers = "keys of /layers" + ("; /raw present" if "raw" in f else "; no /raw")
        if len(layer_names) > MAX_LAYERS:
            how_layers += f"; only the first {MAX_LAYERS} layers were sampled"
        facts["layers"] = fact(layer_names, "observed", how_layers)
        facts["count_provenance"], facts["counts_matrix"] = provenance_facts(matrices, f"sampled at random (seed {SEED})")
        shp = matrices.get("X", {}).get("shape")
        if shp and len(shp) == 2:
            facts["n_cells"] = fact(shp[0], "observed", "rows of X (HDF5 header)")
            facts["n_genes"] = fact(shp[1], "observed", "columns of X (HDF5 header)")
        else:
            facts["n_cells"] = facts["n_genes"] = unknown("X has no readable shape")
        if "obs" in f:
            cols = _obs_columns(f["obs"], h5py)
            col, why = pick_donor_column(cols, donor_key)
            counts = _column_counts(f["obs"], col, h5py, np) if col else None
            if col and counts:
                facts["donor_key"], facts["cells_per_donor"] = donor_summary(counts, col, why)
            elif col:
                facts["donor_key"] = fact(col, "declared", why)
                facts["cells_per_donor"] = unknown(f"obs['{col}'] has an encoding this tool does not read")
            else:
                facts["donor_key"] = unknown(why)
                facts["cells_per_donor"] = unknown("no donor key")
        else:
            facts["donor_key"] = facts["cells_per_donor"] = unknown("the file has no /obs")
        if "var" in f:
            names, src = _var_names(f["var"], h5py)
            facts["mito_prefix"] = mito_fact(names, src) if names else unknown("var holds no names")
        else:
            facts["mito_prefix"] = unknown("the file has no /var")
        obsm = list(f["obsm"].keys()) if "obsm" in f else []
        key = next((k for k in ("spatial", "X_spatial") if k in obsm), None)
        has_uns = "uns" in f and "spatial" in f["uns"]
        if not key and not has_uns:
            facts.update(no_spatial("no obsm['spatial'] and no uns['spatial'] in the file"))
        else:
            facts["spatial_coordinates"] = fact(bool(key), "observed", f"obsm['{key}'] present" if key
                                                else "uns['spatial'] present but no obsm['spatial']")
            size = None
            if has_uns:
                for lib in f["uns"]["spatial"].values():
                    sf = lib.get("scalefactors") if isinstance(lib, h5py.Group) else None
                    if sf is not None and "bin_size_um" in sf:
                        size = float(sf["bin_size_um"][()])
                        break
            facts["spatial_platform"] = fact("Visium HD" if size else "unnamed spatial", "declared",
                                             "guess: uns['spatial'] scale factors hold bin_size_um" if size
                                             else "coordinates are present; the file does not name the platform")
            facts["spatial_bin_size_um"] = fact([size], "observed", "uns['spatial'] scalefactors bin_size_um") if size \
                else unknown("the file records no spot or bin size in micrometres; state the platform's size")
    return facts, f"h5py {h5py.__version__}"


def _tenx_h5_group(f):
    if "matrix" in f:
        return f["matrix"]
    for g in f.values():                                  # Cell Ranger v2: one group per genome
        if hasattr(g, "keys") and "data" in g and "indptr" in g:
            return g
    return None


def inspect_tenx_h5(path: Path, n: int, rng: random.Random) -> tuple[dict, str]:
    h5py, np = _h5py()
    if h5py is None:
        return blank_facts("a 10x .h5 matrix needs h5py; run the tool with ~/.venvs/data/bin/python"), "none"
    with h5py.File(path, "r") as f:
        g = _tenx_h5_group(f)
        if g is None:
            return blank_facts("no 10x matrix group (matrix/data, indices, indptr) in this .h5 file"), f"h5py {h5py.__version__}"
        m = _sample_h5_matrix(g, n, rng, h5py, np)
        shp = _matrix_shape(g, h5py)
        m["shape"] = list(shp) if shp else None
        names = _strs(g["features"]["name"]) if "features" in g and "name" in g["features"] else \
            _strs(g["gene_names"]) if "gene_names" in g else []
    facts = _per_library_facts({"matrix": m}, f"sampled at random (seed {SEED})", "10x_h5",
                               "HDF5 file with the 10x matrix layout", shp[1] if shp else None,
                               shp[0] if shp else None, names, "the .h5 feature names")
    return facts, f"h5py {h5py.__version__}"


# ----------------------------------------------------------------------------------------- 10x folders
def _per_library_facts(matrices: dict, how_sampled: str, fmt: str, fmt_how: str, n_cells, n_genes,
                       names: list[str], names_src: str) -> dict:
    facts = {"format": fact(fmt, "observed", fmt_how),
             "matrices": fact(matrices, "observed", "shape and type from the matrix header; values " + how_sampled),
             "layers": fact([], "observed", "this format holds one matrix and no layers")}
    facts["count_provenance"], facts["counts_matrix"] = provenance_facts(matrices, how_sampled)
    facts["n_cells"] = fact(n_cells, "observed", "barcodes (columns) in the matrix header") if n_cells is not None \
        else unknown("the matrix header gave no shape")
    facts["n_genes"] = fact(n_genes, "observed", "features (rows) in the matrix header") if n_genes is not None \
        else unknown("the matrix header gave no shape")
    why = ("this format holds no cell metadata. The donor of each library is samples[].patient_id in "
           "bra/intake.json")
    facts["donor_key"], facts["cells_per_donor"] = unknown(why), unknown(why)
    facts["mito_prefix"] = mito_fact(names, names_src) if names else unknown("no feature names were found")
    return facts


def _open_text(p: Path):
    return gzip.open(p, "rt", encoding="utf-8", errors="replace") if p.suffix == ".gz" \
        else open(p, encoding="utf-8", errors="replace")


def _first(d: Path, *names: str) -> Path | None:
    return next((d / x for x in names if (d / x).is_file()), None)


def read_mtx(p: Path, n: int) -> dict:
    """Header, size line and the first n entries of a Matrix Market file."""
    out: dict = {"file": p.name}
    vals = []
    with _open_text(p) as f:
        head = f.readline().split()
        out["field"] = head[3] if len(head) > 3 else "?"
        size = None
        for line in f:
            if line.startswith("%") or not line.strip():
                continue
            if size is None:
                size = [int(x) for x in line.split()[:3]]
                continue
            parts = line.split()
            if len(parts) >= 3:
                try:
                    vals.append(float(parts[2]))
                except ValueError:
                    pass
            if len(vals) >= n:
                break
    out.update(integer_verdict(vals))
    out.update(shape=size[:2] if size else None, nnz=size[2] if size and len(size) > 2 else None,
               dtype=f"MatrixMarket {out['field']}", storage="coordinate")
    return out


def _matrix_dir(d: Path) -> Path | None:
    if _first(d, "matrix.mtx.gz", "matrix.mtx"):
        return d
    for sub in ("filtered_feature_bc_matrix", "raw_feature_bc_matrix", "cell_feature_matrix"):
        if (d / sub).is_dir() and _first(d / sub, "matrix.mtx.gz", "matrix.mtx"):
            return d / sub
    return None


def _spatial_facts(base: Path, bin_dirs: list[Path], read: list[Path]) -> dict:
    """Platform guess, bin size and coordinates for a Space Ranger (or Xenium) output folder."""
    own = BIN_DIR.match(base.name)
    sp = base / "spatial" if (base / "spatial").is_dir() else \
        base.parent / "spatial" if (base.parent / "spatial").is_dir() and _first(base, "matrix.mtx.gz", "matrix.mtx") else None
    if own is None and BIN_DIR.match(base.parent.name) and sp is not None and sp.parent == base.parent:
        own = BIN_DIR.match(base.parent.name)
    sizes = sorted({int(BIN_DIR.match(b.name).group(1)) for b in bin_dirs} | ({int(own.group(1))} if own else set()))
    if (base / "experiment.xenium").is_file():
        cells = _first(base, "cells.parquet", "cells.csv.gz", "cells.csv")
        return {"spatial_platform": fact("Xenium", "declared", "guess: experiment.xenium is in the folder"),
                "spatial_bin_size_um": unknown("Xenium reports molecules and segmented cells, not bins"),
                "spatial_coordinates": fact(bool(cells), "observed", f"{cells.name} present" if cells
                                            else "no cells.parquet or cells.csv(.gz) in the folder")}
    if sp is None and not sizes:
        return no_spatial("no spatial/ folder and no square_NNNum folder next to the matrix")
    scale = {}
    seen = set()                                          # bin sizes read from scale factor files
    spatial_dirs = [b / "spatial" for b in bin_dirs] or ([sp] if sp is not None else [])
    for d in spatial_dirs:
        sf = d / "scalefactors_json.json"
        if not sf.is_file():
            continue
        try:
            scale = json.loads(sf.read_text(encoding="utf-8"))
            read.append(sf)
        except (OSError, json.JSONDecodeError):
            continue
        if isinstance(scale.get("bin_size_um"), (int, float)):
            seen.add(float(scale["bin_size_um"]))
    out = {}
    if seen and len(seen) >= max(1, len(bin_dirs)):
        out["spatial_bin_size_um"] = fact(sorted(seen), "observed", "bin_size_um in spatial/scalefactors_json.json"
                                          + (" of each square_NNNum folder" if bin_dirs else ""))
    elif sizes:
        names = ", ".join(f"square_{s:03d}um" for s in sizes)
        out["spatial_bin_size_um"] = fact([float(s) for s in sizes], "declared", f"read from the folder name(s) {names}, not from the data")
    else:
        out["spatial_bin_size_um"] = unknown("scalefactors_json.json holds pixel scale factors only, no size in micrometres; "
                                             "the spot size comes from the platform (standard Visium: state it)")
    hd = bool(sizes) or bool(seen)
    out["spatial_platform"] = fact("Visium HD" if hd else "Visium", "declared",
                                   "guess: square_NNNum folders or bin_size_um" if hd
                                   else "guess: a spatial/ folder with spot scale factors and no bins")
    pos = None
    for d in ([sp] if sp is not None else []) + spatial_dirs:
        pos = pos or (_first(d, "tissue_positions.parquet", "tissue_positions.csv", "tissue_positions_list.csv") if d.is_dir() else None)
    out["spatial_coordinates"] = fact(bool(pos), "observed", f"{pos.parent.name}/{pos.name} present (not parsed)" if pos
                                      else "no tissue_positions file in spatial/")
    return out


def inspect_folder(path: Path, n: int, rng: random.Random) -> tuple[dict, str, list[Path]]:
    read: list[Path] = []
    bins_root = path / "binned_outputs" if (path / "binned_outputs").is_dir() else path
    bin_dirs = sorted(d for d in bins_root.iterdir() if d.is_dir() and BIN_DIR.match(d.name))
    note = ""
    base = path
    if bin_dirs and _matrix_dir(path) is None:
        base = bin_dirs[-1]                               # the largest bins hold the smallest matrix
        note = (f" Read from {base.name} (the smallest matrix); every bin size comes from the same counts, "
                f"and n_cells counts bins of that size")
    mdir = _matrix_dir(base)
    reader = "stdlib"
    if mdir is None:
        h5 = _first(base, "filtered_feature_bc_matrix.h5", "raw_feature_bc_matrix.h5", "cell_feature_matrix.h5")
        if h5 is None:
            facts = blank_facts(f"no matrix.mtx(.gz) and no 10x .h5 matrix found under {path.name}")
        else:
            facts, reader = inspect_tenx_h5(h5, n, rng)
            read.append(h5)
    else:
        mtx = _first(mdir, "matrix.mtx.gz", "matrix.mtx")
        feats = _first(mdir, "features.tsv.gz", "features.tsv", "genes.tsv.gz", "genes.tsv")
        read += [p for p in (mtx, feats) if p]
        m = read_mtx(mtx, n)
        names = []
        if feats:
            with _open_text(feats) as f:
                for line in f:
                    parts = line.rstrip("\r\n").split("\t")
                    names.append(parts[1] if len(parts) > 1 else parts[0])
        shp = m.get("shape") or [None, None]
        facts = _per_library_facts({"matrix": m}, f"from the first {m.get('sampled', 0)} non-zero entries of {mtx.name} "
                                   "(not a random sample: the file is read from its start)", "10x_mtx",
                                   f"folder {mdir.name} with matrix.mtx, features and barcodes", shp[1], shp[0],
                                   names, feats.name if feats else "features")
    if facts["format"]["status"] != "unknown" and note:
        facts["format"]["how"] += "." + note
    facts.update(_spatial_facts(base, bin_dirs, read))
    if facts["spatial_platform"]["value"] not in (None, "none") and facts["format"]["status"] != "unknown":
        facts["format"]["value"] = "spaceranger" if facts["spatial_platform"]["value"] != "Xenium" else "xenium"
    return facts, reader, read


# ----------------------------------------------------------------------------------------- tables, rds
def inspect_table(path: Path, n: int, rng: random.Random) -> dict:
    full = path.stat().st_size <= TABLE_FULL_SCAN
    rows = up = lo = ens = 0
    keep: list[str] = []
    with _open_text(path) as f:
        header = f.readline().rstrip("\r\n")
        delim = "\t" if header.count("\t") >= max(1, header.count(",")) else ","
        cols = next(csv.reader([header], delimiter=delim), [])
        for line in f:
            if not line.strip():
                continue
            rows += 1
            name = line.split(delim, 1)[0].strip('"')
            up += name.startswith("MT-")
            lo += name.startswith("mt-")
            ens += bool(ENSEMBL.match(name))
            if len(keep) < TABLE_SAMPLE_ROWS:
                keep.append(line)
            else:                                         # reservoir sample of rows, seed 42
                j = rng.randrange(rows)
                if j < TABLE_SAMPLE_ROWS:
                    keep[j] = line
            if not full and rows >= TABLE_HEAD_ROWS:
                break
    vals: list[float] = []
    numeric_cols = 0
    for line in keep:
        cells = next(csv.reader([line.rstrip("\r\n")], delimiter=delim), [])[1:]
        nums = []
        for c in cells:
            try:
                nums.append(float(c))
            except ValueError:
                continue
        numeric_cols = max(numeric_cols, len(nums))
        vals.extend(v for v in nums if v != 0)
    rng.shuffle(vals)
    m = integer_verdict(vals[:n])
    scope = "the whole file, read once line by line" if full else f"the first {rows} rows only (file over 1 GB)"
    m.update(rows=rows if full else None, columns=len(cols), numeric_columns=numeric_cols, delimiter="tab" if delim == "\t" else "comma")
    how_sampled = f"from {len(keep)} rows sampled at random (seed {SEED}) over {scope}"
    head_names = [c.strip('"') for c in cols[1:]]
    h_up = sum(c.startswith("MT-") for c in head_names)
    h_lo = sum(c.startswith("mt-") for c in head_names)
    h_ens = sum(bool(ENSEMBL.match(c)) for c in head_names)
    axis = "rows" if (up or lo or ens > rows / 2) else "columns" if (h_up or h_lo or h_ens > len(head_names) / 2) else None
    facts = {"format": fact("table", "observed", f"delimited text, {m['delimiter']}-separated; {scope}"),
             "matrices": fact({"table": m}, "observed", "values " + how_sampled),
             "layers": fact([], "observed", "a table holds one matrix and no layers")}
    facts["count_provenance"], facts["counts_matrix"] = provenance_facts({"table": m}, how_sampled)
    if axis == "rows":
        facts["n_genes"] = fact(rows, "observed", "data rows; the first column holds gene names") if full \
            else unknown("the file is over 1 GB and was read at its head only")
        facts["n_cells"] = fact(numeric_cols, "observed", "numeric columns (samples or cells)")
        mito = fact("MT-", "observed", f"{up} row names start with MT-") if up and up >= lo else \
            fact("mt-", "observed", f"{lo} row names start with mt-") if lo else \
            unknown("no row name starts with MT- or mt- (Ensembl ids, or mitochondrial genes removed)")
    elif axis == "columns":
        facts["n_genes"] = fact(len(head_names), "observed", "columns after the first; the header holds gene names")
        facts["n_cells"] = fact(rows, "observed", "data rows (samples or cells)") if full \
            else unknown("the file is over 1 GB and was read at its head only")
        mito = mito_fact(head_names, "the header")
    else:
        why = (f"cannot tell which axis holds genes: {rows} rows read, {len(cols)} columns, and no name looks like "
               "a mitochondrial gene or an Ensembl id")
        facts["n_genes"], facts["n_cells"], mito = unknown(why), unknown(why), unknown(why)
    facts["mito_prefix"] = mito
    why = "a counts table holds no donor column; the donor of each sample is samples[].patient_id in bra/intake.json"
    facts["donor_key"], facts["cells_per_donor"] = unknown(why), unknown(why)
    facts.update(no_spatial("a delimited counts table holds no coordinates"))
    return facts


R_HINT = ("needs R: an .rds file is not read here (readRDS loads the whole object). Run the R recipe in "
          "skills/internal/intake/SKILL.md and pass its JSON with --r-facts")


def apply_r_facts(facts: dict, src: Path) -> None:
    try:
        doc = json.loads(src.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"bra_inspect: cannot read --r-facts {src}: {exc}") from exc
    if not isinstance(doc, dict):
        raise SystemExit("bra_inspect: --r-facts must hold one JSON object {fact: value}")
    for k, v in doc.items():
        if k not in G.INSPECTION_FACTS and k not in ("format", "counts_matrix", "matrices"):
            raise SystemExit(f"bra_inspect: --r-facts key '{k}' is not an inspection fact")
        if v is None:
            continue
        if k in ("spatial_bin_size_um", "layers") and not isinstance(v, list):
            v = [v]
        how = f"reported by the R recipe in {src.name}; not read by this tool"
        if k == "count_provenance" and v == "integer":
            how += ". " + CAVEAT
        facts[k] = fact(v, "declared", how)


# ----------------------------------------------------------------------------------------- main
def inspect_path(path: Path, n: int, donor_key: str | None, r_facts: Path | None) -> dict:
    rng = random.Random(SEED)
    name = path.name.lower()
    read = [path] if path.is_file() else []
    reader = "stdlib"
    if path.is_dir():
        facts, reader, read = inspect_folder(path, n, rng)
    elif name.endswith(".h5ad"):
        facts, reader = inspect_h5ad(path, n, donor_key, rng)
    elif name.endswith((".h5", ".hdf5")) or is_hdf5(path):
        h5py, _ = _h5py()
        tenx = False
        if h5py is not None:
            with h5py.File(path, "r") as f:
                tenx = "obs" not in f and _tenx_h5_group(f) is not None
        facts, reader = inspect_tenx_h5(path, n, rng) if tenx or (h5py is None and name.endswith((".h5", ".hdf5"))) \
            else inspect_h5ad(path, n, donor_key, rng)
    elif name.endswith(".rds"):
        facts = blank_facts(R_HINT)
        facts["format"] = fact("rds", "declared", "from the file extension")
    elif name.endswith((".csv", ".tsv", ".txt", ".csv.gz", ".tsv.gz", ".txt.gz")):
        facts = inspect_table(path, n, rng)
    else:
        raise SystemExit(f"bra_inspect: {path.name} is not an .h5ad, a 10x folder or .h5, an .rds or a csv/tsv table")
    if r_facts is not None:
        apply_r_facts(facts, r_facts)
    for k in G.INSPECTION_FACTS:
        facts.setdefault(k, unknown("not established for this format"))
    return {"format": facts["format"]["value"], "reader": reader, "seed": SEED, "sample_n": n,
            "inspected_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "files_read": [file_stamp(p) for p in read], "facts": facts}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="BRA input inspection")
    ap.add_argument("path")
    ap.add_argument("--root")
    ap.add_argument("--donor-key")
    ap.add_argument("--sample", type=int, default=DEFAULT_SAMPLE)
    ap.add_argument("--r-facts")
    ap.add_argument("--json", action="store_true", help="print the entry instead of the summary")
    raw = list(sys.argv[1:] if argv is None else argv)
    a = ap.parse_args(raw)
    path = Path(a.path).expanduser().resolve()
    if not path.exists():
        print(f"bra_inspect: {a.path} not found", file=sys.stderr)
        return 2
    if a.sample < 1:
        print("bra_inspect: --sample must be at least 1", file=sys.stderr)
        return 2
    needs_h5 = (path.is_dir() and _matrix_dir(path) is None) or (path.is_file() and is_hdf5(path))
    if needs_h5 and _h5py()[0] is None and argv is None and DATA_PY.is_file() \
            and os.environ.get("BRA_INSPECT_REEXEC") != "1" and Path(sys.executable).resolve() != DATA_PY.resolve():
        os.environ["BRA_INSPECT_REEXEC"] = "1"            # this Python lacks h5py: restart once in the data venv
        os.execv(str(DATA_PY), [str(DATA_PY), str(Path(__file__).resolve()), *raw])
    root = Path(a.root).expanduser().resolve() if a.root else G.find_root(path)
    try:
        entry = inspect_path(path, a.sample, a.donor_key, Path(a.r_facts).expanduser() if a.r_facts else None)
    except SystemExit as exc:
        print(exc, file=sys.stderr)
        return 2
    if root is not None and not (root / "bra" / "project.json").is_file():
        print(f"bra_inspect: {root} is not a BRA project (no bra/project.json)", file=sys.stderr)
        return 2

    def rel(p: str | Path) -> str:
        try:
            return Path(p).resolve().relative_to(root).as_posix() if root else str(p)
        except ValueError:
            return str(p)

    entry = {"path": rel(path), **entry}
    for fr in entry["files_read"]:
        fr["path"] = rel(fr["path"])
    if root is not None:
        out = root / OUT
        doc = G.load(root, OUT) or {}
        inputs = [e for e in doc.get("inputs") or [] if isinstance(e, dict) and e.get("path") != entry["path"]]
        out.write_text(json.dumps({"schema": 1, "tool": "bra_inspect.py", "inputs": inputs + [entry]}, indent=1) + "\n")
    if a.json:
        print(json.dumps(entry, indent=1))
    else:
        print(f"[inspect] {entry['path']} ({entry['format']}, reader {entry['reader']})")
        for k in list(G.INSPECTION_FACTS) + ["counts_matrix"]:
            fct = entry["facts"].get(k)
            if fct is None:
                continue
            v = fct["value"]
            if k == "cells_per_donor" and isinstance(v, dict):
                v = {x: v[x] for x in ("n_donors", "min", "median", "max")}
            print(f"  {fct['status']:<8} {k} = {json.dumps(v)}\n           {fct['how']}")
        print(f"written: {root / OUT}" if root is not None else "not written: no BRA project found (pass --root)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
