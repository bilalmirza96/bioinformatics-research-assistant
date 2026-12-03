#!/usr/bin/env python3
"""Build the Kang 2018 (GSE96583, batch 2) test fixture from the authors' public cell metadata. Standard library only.

  python3 -I build_fixture.py <path to GSE96583_batch2.total.tsne.df.tsv.gz>

Reads only the metadata table (one row per droplet: donor `ind`, condition `stim`, the authors' cell-type label
`cell` and their demuxlet call `multiplets`). No count matrix is read. Keeps droplets the authors called
`singlet` and gave a cell type, then counts cells per donor, condition and cell type. Writes, beside this file:

  contrast_table.csv          16 rows (8 donors x ctrl, stim), the table `bra_gate.py contrast` reads
  intake.json                 the 16 samples, with the SHA-256 of the file read
  broken/contrast_table.csv   the same table with one donor's stimulated sample removed and a made-up `site`
                              column equal to the condition; it must fail the contrast check (C2, C3)

The download is refused when its SHA-256 differs from the one in SOURCE.md. question.json and design.json are
written by hand (see SOURCE.md); this script does not touch them.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHA256 = "1d57e72e92ca8695250e88cc0f1c3fa8c0be1175d974f8b427c58f1274dc6c09"
NAME = "GSE96583_batch2.total.tsne.df.tsv.gz"
URL = "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE96nnn/GSE96583/suppl/" + NAME
MATRIX_URL = "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE96nnn/GSE96583/matrix/GSE96583_series_matrix.txt.gz"
# The series matrix: one 10x lane per condition. Lane and stimulation cannot be told apart in this design.
LANE = {"ctrl": "GSM2560248", "stim": "GSM2560249"}
TIMEPOINT = "6 h ex vivo culture"   # both conditions; the series matrix gives no in-vivo treatment timing
SITE = "UCSF"                        # series matrix: one laboratory isolated and ran every sample
FIXED = ["sample", "patient", "group", "pair_id", "site", "batch", "regimen"]
BROKEN_DONOR = "1039"          # broken copy: this donor's stimulated sample is removed
FAKE_SITE = {"ctrl": "site_A", "stim": "site_B"}


def column(cell_type: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", cell_type.lower()).strip("_")


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    src = Path(argv[1])
    digest = hashlib.sha256(src.read_bytes()).hexdigest()
    if digest != SHA256:
        print(f"build_fixture: {src.name} has SHA-256 {digest}, expected {SHA256}; not the file in SOURCE.md")
        return 1
    counts: Counter = Counter()
    kept = dropped = 0
    with gzip.open(src, "rt", encoding="utf-8", newline="") as f:
        header = f.readline().rstrip("\n").split("\t")           # 7 names; each row has the barcode first
        assert header == ["tsne1", "tsne2", "ind", "stim", "cluster", "cell", "multiplets"], header
        for line in f:
            _, _, _, ind, stim, _, cell, mult = line.rstrip("\n").split("\t")
            if mult != "singlet" or cell == "NA":
                dropped += 1
                continue
            kept += 1
            counts[(ind, stim, column(cell))] += 1
    donors = sorted({k[0] for k in counts}, key=int)
    types = sorted({k[2] for k in counts})
    rows = []
    for d in donors:
        for g in ("ctrl", "stim"):
            row = {"sample": f"{d}_{g}", "patient": d, "group": g, "pair_id": d, "site": SITE, "batch": LANE[g],
                   "regimen": ""}
            row.update({t: counts[(d, g, t)] for t in types})
            rows.append(row)

    def write(path: Path, table: list[dict]) -> None:
        path.parent.mkdir(exist_ok=True)
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIXED + types, lineterminator="\n")
            w.writeheader()
            w.writerows(table)

    write(HERE / "contrast_table.csv", rows)
    broken = [dict(r, site=FAKE_SITE[r["group"]]) for r in rows if r["sample"] != f"{BROKEN_DONOR}_stim"]
    write(HERE / "broken" / "contrast_table.csv", broken)

    label = (f"{NAME} columns ind (donor), stim (condition); GEO series matrix !Sample_characteristics_ch1 "
             "'stimulated with' for the lane of each condition")
    intake = {
        "datasets": [{"id": "D1", "accession": "GSE96583", "metadata_source": MATRIX_URL, "organism": "human",
                      "assay": "10x Genomics Chromium single-cell RNA-seq, Cell Ranger 1.2 (series matrix)",
                      "raw_files": [{"path": f"data/raw/{NAME}", "sha256": digest, "copied_from": URL}]}],
        "samples": [{"sample_id": r["sample"], "dataset": "D1", "patient_id": r["patient"], "condition": r["group"],
                     "timepoint": TIMEPOINT, "tissue": "PBMC", "batch": r["batch"],
                     "label_source": label} for r in rows],
        "pairing": "paired",
        "metadata_verified": True,
        "label_exceptions": [],
    }
    (HERE / "intake.json").write_text(json.dumps(intake, indent=1) + "\n", encoding="utf-8")
    print(f"kept {kept} singlets with a cell type, dropped {dropped} (doublet, ambiguous or unlabelled); "
          f"{len(donors)} donors, {len(types)} cell types, {len(rows)} samples")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
