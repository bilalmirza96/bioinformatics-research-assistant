"""Exercise the crosscheck CLI with project files and BRA-format run receipts."""
import csv
import datetime as dt
import json
import os
from pathlib import Path

import pytest

from test_bra import make_project, sha
import bra_crosscheck as crosscheck


AUROC = "auroc_sklearn_proc"
DE = "de_pydeseq2_deseq2"
COX = "cox_lifelines_survival"
KEY = "headline.1"
CONTRACTS = {
    AUROC: {"positive_class": "case", "n": 40, "prediction_column": "score"},
    DE: {"design": "~ group", "contrast": ["group", "A", "B"], "reference_level": "B",
         "gene_universe": "panel-v1"},
    COX: {"formula": "Surv(time, event) ~ dose + age", "ties": "efron"},
}


@pytest.fixture
def root(tmp_path):
    return make_project(tmp_path)


def write_side(root, side, pair, columns, rows, *, meta=None, inputs=None, receipt=True,
               include_meta=True, bind_meta=True, exit_status=0):
    script = root / f"scripts/{side}.py"
    script.write_text(f"# {side}\n")
    output = root / ("Reports/primary.csv" if side == "primary" else "Reports/second.tsv")
    with output.open("w", newline="") as stream:
        writer = csv.writer(stream, delimiter="," if output.suffix == ".csv" else "\t")
        writer.writerow(columns)
        writer.writerows(rows)
    files = [output]
    if include_meta:
        sidecar = Path(str(output) + ".meta.json")
        sidecar.write_text(json.dumps(CONTRACTS[pair] if meta is None else meta))
        if bind_meta:
            files.append(sidecar)
    if receipt:
        raw = "data/raw/counts.h5"
        rid = f"{side}-20261217T120000Z"
        outputs = [{"path": p.relative_to(root).as_posix(), "size": p.stat().st_size,
                    "mtime_ns": p.stat().st_mtime_ns, "sha256": sha(p)} for p in files]
        data = dict(id=rid, script=script.relative_to(root).as_posix(), script_sha256=sha(script),
                    status="success" if exit_status == 0 else "failed", exit_status=exit_status,
                    end_utc="2026-12-17T12:00:00Z", outputs=outputs,
                    inputs=[{"path": raw, "sha256": sha(root / raw)}] if inputs is None else inputs)
        runs = root / "bra/runs"
        runs.mkdir(exist_ok=True)
        (runs / f"{rid}.json").write_text(json.dumps(data))


def run_record(root, pair):
    return crosscheck.main(["record", "--root", str(root), "--key", KEY, "--pair", pair,
                            "--primary-script", "scripts/primary.py", "--primary", "Reports/primary.csv",
                            "--second-script", "scripts/second.py", "--second", "Reports/second.tsv"])


def report(root):
    return json.loads((root / "Reports/crosscheck.json").read_text())


def record(root, pair, status):
    assert run_record(root, pair) == 0
    entry = report(root)[KEY]
    assert entry["status"] == status
    if status != "PASS":
        assert entry["reasons"]
    return entry


@pytest.mark.parametrize(("values", "status"), [
    ((0.8500005, 0.7805, 0.9105), "PASS"),
    ((0.850002, 0.78, 0.91), "DISAGREE"),
    ((0.85, 0.782, 0.91), "DISAGREE"),
    ((0.85, 0.78, 0.912), "DISAGREE"),
])
def test_auroc(root, values, status):
    columns = ["auroc", "ci_low", "ci_high"]
    write_side(root, "primary", AUROC, columns, [(0.85, 0.78, 0.91)])
    write_side(root, "second", AUROC, columns, [values])
    entry = record(root, AUROC, status)
    assert entry["metrics"]["ci_low_abs_diff"] == pytest.approx(abs(values[1] - 0.78))
    assert entry["metrics"]["ci_high_abs_diff"] == pytest.approx(abs(values[2] - 0.91))
    assert entry["thresholds"]["auroc_abs_diff"] == 1e-6
    assert (entry["key"], entry["pair"], entry["kind"]) == (KEY, AUROC, "twin")
    assert dt.datetime.fromisoformat(entry["time"]).utcoffset() == dt.timedelta(0)
    for side, suffix in (("primary", "csv"), ("second", "tsv")):
        name = f"Reports/{side}.{suffix}"
        assert entry[side] == {"script": f"scripts/{side}.py", "output": name,
                               "sha256": sha(root / name), "receipt_id": f"{side}-20261217T120000Z"}


def test_optional_ci_and_input_set_order(root):
    inputs = [{"path": path, "sha256": sha(root / path)} for path in ("bra/design.json", "data/raw/counts.h5")]
    write_side(root, "primary", AUROC, ["auroc", "ci_low"], [(0.8, "NaN")], inputs=inputs)
    write_side(root, "second", AUROC, ["auroc"], [(0.8,)], inputs=list(reversed(inputs)) + inputs[:1])
    assert record(root, AUROC, "PASS")["metrics"]["ci_low_abs_diff"] is None


@pytest.mark.parametrize(("change", "status"), [
    ("none", "PASS"), ("reverse_lfc", "DISAGREE"), ("shift_lfc", "DISAGREE"), ("change_sig", "DISAGREE"),
])
def test_de_matched_genes(root, change, status):
    columns = ["gene", "log2FoldChange", "padj"]
    rows = [(f"g{i}", i // 2, 0.05) for i in range(100)]
    write_side(root, "primary", DE, columns, rows + [("only-left", 5, 0.01), ("no-lfc", "", 0.001)])
    other = []
    for gene, lfc, padj in reversed(rows):
        if change == "reverse_lfc":
            lfc = -lfc
        if change == "shift_lfc":
            lfc += 0.02
        other.append((gene, lfc, 0.001 if change == "change_sig" else padj))
    write_side(root, "second", DE, columns, other + [("only-right", 6, "NA"), ("no-lfc", 1, 0.9)])
    metrics = record(root, DE, status)["metrics"]
    assert metrics["matched_rows"] == 100
    assert metrics["spearman_lfc"] == pytest.approx(-1 if change == "reverse_lfc" else 1)
    assert metrics["jaccard_sig"] == (0 if change == "change_sig" else 1)
    if change == "shift_lfc":
        assert metrics["median_abs_lfc_diff"] == pytest.approx(0.02)


def test_average_ranks():
    assert crosscheck.average_ranks([8, 2, 8, 5, 8, 2]) == [5, 1.5, 5, 3, 5, 1.5]


@pytest.mark.parametrize(("column", "value", "status"), [
    ("hr", 2.00015, "PASS"), ("hr", 2.0004, "DISAGREE"), ("ci_low", 1.25, "DISAGREE"),
    ("ci_high", 2.85, "DISAGREE"), ("p", 1e-8, "PASS"), ("p", 2e-8, "DISAGREE"),
])
def test_cox_matched_terms(root, column, value, status):
    columns = ["term", "hr", "ci_low", "ci_high", "p"]
    dose = ["dose", 2.0, 1.2, 2.8, 0.0]
    age = ["age", 1.1, 1.0, 1.2, 0.032]
    write_side(root, "primary", COX, columns, [dose, age])
    dose[columns.index(column)] = value
    write_side(root, "second", COX, columns, [age, dose])
    metrics = record(root, COX, status)["metrics"]
    assert metrics["matched_rows"] == 2
    assert metrics[column + "_rel_diff"] > 0


@pytest.mark.parametrize(("problem", "message"), [
    ("input-path", "input"), ("input-hash", "input"), ("contract", "n differs"),
    ("no-meta", "Missing contract"), ("missing-field", "prediction_column"),
    ("column", "auroc"), ("two-rows", "one AUROC row"),
])
def test_incomparable(root, problem, message):
    columns, rows = ["auroc"], [(0.85,)]
    write_side(root, "primary", AUROC, columns, rows)
    options = {}
    if problem.startswith("input"):
        raw = "data/raw/counts.h5"
        options["inputs"] = [{"path": "other" if problem == "input-path" else raw,
                              "sha256": "a" * 64 if problem == "input-hash" else sha(root / raw)}]
    elif problem == "contract":
        options["meta"] = dict(CONTRACTS[AUROC], n=41)
    elif problem == "no-meta":
        options["include_meta"] = False
    elif problem == "missing-field":
        options["meta"] = {"positive_class": "case", "n": 40}
    elif problem == "column":
        columns = ["auc"]
    elif problem == "two-rows":
        rows *= 2
    write_side(root, "second", AUROC, columns, rows, **options)
    assert message in " ".join(record(root, AUROC, "INCOMPARABLE")["reasons"])


def test_cox_missing_term_is_incomparable(root):
    columns = ["term", "hr", "ci_low", "ci_high", "p"]
    dose = ["dose", 2.0, 1.2, 2.8, 0.01]
    write_side(root, "primary", COX, columns, [dose, ["age", 1.1, 1.0, 1.2, 0.032]])
    write_side(root, "second", COX, columns, [dose])
    entry = record(root, COX, "INCOMPARABLE")
    assert "age" in entry["reasons"][0]


def test_de_too_few_complete_matches(root):
    columns = ["gene", "log2FoldChange", "padj"]
    rows = [(str(i), i, 0.1) for i in range(100)]
    write_side(root, "primary", DE, columns, rows)
    rows[-1] = ("99", 4, "NA")
    write_side(root, "second", DE, columns, rows)
    assert record(root, DE, "INCOMPARABLE")["metrics"]["matched_rows"] == 99


@pytest.mark.parametrize(("problem", "message"), [
    ("no-receipt", "no run receipt"), ("failed", "failed"), ("output-changed", "SHA-256"),
    ("meta-unbound", ".meta.json"), ("meta-changed", "SHA-256"),
])
def test_receipt_refusal_writes_nothing(root, capsys, problem, message):
    columns, rows = ["auroc"], [(0.85,)]
    write_side(root, "primary", AUROC, columns, rows)
    write_side(root, "second", AUROC, columns, rows, receipt=problem != "no-receipt",
               bind_meta=problem != "meta-unbound", exit_status=int(problem == "failed"))
    if problem.endswith("changed"):
        name = "Reports/second.tsv" if problem == "output-changed" else "Reports/second.tsv.meta.json"
        path = root / name
        stat = path.stat()
        path.write_bytes(path.read_bytes().replace(b"0.85", b"0.75").replace(b"case", b"ctrl"))
        os.utime(path, ns=(stat.st_atime_ns, stat.st_mtime_ns))
    assert run_record(root, AUROC) == 2
    assert message in capsys.readouterr().err
    assert not (root / "Reports/crosscheck.json").exists()


def test_history_not_run_and_status(root, capsys):
    def skip(key, reason, *args):
        return crosscheck.main(["not-run", "--root", str(root), "--pair", AUROC, "--key", key,
                                "--reason", reason, *args])

    assert skip(KEY, "Awaiting predictions") == 0
    assert skip("independent.key", "Deferred") == 0
    initial = report(root)[KEY]
    assert initial["status"] == "NOT_RUN" and initial["reasons"] == ["Awaiting predictions"]
    assert skip(KEY, "R unavailable", "--missing-dependency") == 0
    second = report(root)[KEY]
    assert second["status"] == "MISSING_DEPENDENCY" and second["history"] == [initial]
    for side in ("primary", "second"):
        write_side(root, side, AUROC, ["auroc"], [(0.75,)])
    current = record(root, AUROC, "PASS")
    assert current["history"] == [initial, {k: v for k, v in second.items() if k != "history"}]
    path = root / "Reports/crosscheck.json"
    previous = path.read_bytes()
    assert skip(KEY, "  ") == 2
    (root / "Reports/primary.csv").write_text("auroc\n0.1\n")
    assert run_record(root, AUROC) == 2
    assert path.read_bytes() == previous

    capsys.readouterr()
    args = ["status", "--root", str(root)]
    assert crosscheck.main(args + ["--json"]) == 0
    assert json.loads(capsys.readouterr().out) == report(root)
    assert crosscheck.main(args) == 0
    output = capsys.readouterr().out
    assert KEY in output and "PASS" in output and "independent.key" in output and "NOT_RUN" in output
