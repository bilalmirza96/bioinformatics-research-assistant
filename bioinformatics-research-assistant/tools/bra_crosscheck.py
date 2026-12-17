#!/usr/bin/env python3
"""Second-implementation check: compare two receipted result tables against a fixed pair contract.

    bra.py crosscheck record  --root R --key KEY --pair PAIR --primary-script S1 --primary OUT1 \
                              --second-script S2 --second OUT2
    bra.py crosscheck not-run --root R --key KEY --pair PAIR --reason TEXT [--missing-dependency]
    bra.py crosscheck status  --root R [--json]

Both results come from approved project scripts with successful run receipts; BRA writes no algorithm here.
Statuses: PASS, DISAGREE, INCOMPARABLE, NOT_RUN, MISSING_DEPENDENCY. Results go to Reports/crosscheck.json.
Pairs, contracts and tolerances (fixed before any run): skills/references/crosscheck-pairs.json.
Advisory: a DISAGREE caps the headline's confidence at low and is stated with the claim; nothing is blocked.
"""
import argparse
import csv
from dataclasses import dataclass
import hashlib
import io
import json
import math
from pathlib import Path
import statistics
import sys

import bra_gate as gate
import bra_records as records


PAIRS = Path(__file__).resolve().parents[1] / "skills/references/crosscheck-pairs.json"
REPORT = "Reports/crosscheck.json"


@dataclass
class Side:
    provenance: dict
    inputs: list | None
    table: bytes
    meta: bytes | None


def verified_bytes(root, name, receipt):
    matches = [o for o in receipt["outputs"] if o["path"] == name]
    if len(matches) != 1:
        raise ValueError(f"{name} needs one output hash in receipt {receipt['id']}")
    content = records.local_path(root, name).read_bytes()
    digest = hashlib.sha256(content).hexdigest()
    if digest != matches[0].get("sha256"):
        raise ValueError(f"{name} SHA-256 differs from receipt {receipt['id']}")
    return content, digest


def read_side(root, script, output):
    script = gate.script_rel(root, script)
    output = gate.script_rel(root, output)
    records.local_path(root, script)
    records.local_path(root, output)
    receipt, problem = gate.receipt_for_output(root, script, output)
    if receipt is None:
        raise ValueError(problem)
    table, digest = verified_bytes(root, output, receipt)
    meta = None
    name = output + ".meta.json"
    if records.local_path(root, name).exists():
        meta, _ = verified_bytes(root, name, receipt)
    provenance = dict(script=script, output=output, sha256=digest, receipt_id=receipt["id"])
    return Side(provenance, receipt.get("inputs"), table, meta)


def input_hashes(side):
    if not isinstance(side.inputs, list):
        raise ValueError(f"Missing input hash list in receipt {side.provenance['receipt_id']}")
    hashes = set()
    for item in side.inputs:
        if not isinstance(item, dict) or not all(isinstance(item.get(k), str) and item[k]
                                                 for k in ("path", "sha256")):
            raise ValueError(f"Incomplete input hash in receipt {side.provenance['receipt_id']}")
        hashes.add((item["path"], item["sha256"]))
    return hashes


def contract(side):
    if side.meta is None:
        return {}
    data = json.loads(side.meta)
    if not isinstance(data, dict):
        raise ValueError(f"Expected a contract object in {side.provenance['output']}.meta.json")
    return data


def number(value):
    if value is None or value.strip().lower() in ("", "na", "nan"):
        return None
    parsed = float(value)
    if not math.isfinite(parsed):
        raise ValueError(f"Non-finite numeric value {value!r}")
    return parsed


def table_rows(side, pair):
    output = side.provenance["output"]
    delimiter = {".csv": ",", ".tsv": "\t"}.get(Path(output).suffix.lower())
    if delimiter is None:
        raise ValueError(f"{output} needs a .csv or .tsv extension")
    reader = csv.DictReader(io.StringIO(side.table.decode("utf-8-sig"), newline=""),
                            delimiter=delimiter, strict=True)
    header = reader.fieldnames or []
    required = pair["required_columns"]
    missing = [column for column in required if column not in header]
    if missing:
        raise ValueError(f"{output} missing required columns: {', '.join(missing)}")
    if len(header) != len(set(header)):
        raise ValueError(f"Duplicate column name in {output}")

    rows = {}
    key = pair.get("match_on")
    for i, row in enumerate(reader):
        if None in row:
            raise ValueError(f"Extra fields at line {reader.line_num} in {output}")
        label = row[key] if key else i
        if key and (not label or not label.strip()):
            continue
        if label in rows:
            raise ValueError(f"Duplicate {key} {label!r} in {output}")
        rows[label] = {c: number(row.get(c)) for c in required + pair.get("optional_columns", [])
                       if c != key}
    if key is None and len(rows) != 1:
        raise ValueError(f"{output} must contain one AUROC row, found {len(rows)}")
    return rows


def average_ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    ranks = [0.0] * len(values)
    start = 0
    while start < len(order):
        end = start + 1
        while end < len(order) and values[order[end]] == values[order[start]]:
            end += 1
        for index in order[start:end]:
            ranks[index] = (start + 1 + end) / 2
        start = end
    return ranks


def auroc_metrics(rows, thresholds):
    left, right = rows[0]
    metrics, misses = {}, []
    for column in ("auroc", "ci_low", "ci_high"):
        name = column + "_abs_diff"
        diff = None
        if left[column] is not None and right[column] is not None:
            diff = abs(left[column] - right[column])
            if diff > thresholds[name]:
                misses.append(f"{name} exceeds {thresholds[name]}")
        metrics[name] = diff
    return metrics, misses


def de_metrics(rows, thresholds):
    left = [a["log2FoldChange"] for a, b in rows]
    right = [b["log2FoldChange"] for a, b in rows]
    try:
        rho = statistics.correlation(average_ranks(left), average_ranks(right))
    except statistics.StatisticsError:  # Constant ranks have no correlation.
        rho = None
    cutoff = thresholds["padj_cutoff"]
    sig_left = {i for i, (a, b) in enumerate(rows) if a["padj"] < cutoff}
    sig_right = {i for i, (a, b) in enumerate(rows) if b["padj"] < cutoff}
    union = sig_left | sig_right
    jaccard = len(sig_left & sig_right) / len(union) if union else 1.0
    median = statistics.median(abs(a - b) for a, b in zip(left, right))
    metrics = dict(spearman_lfc=rho, median_abs_lfc_diff=median, jaccard_sig=jaccard)
    misses = []
    if rho is None or rho < thresholds["spearman_lfc"]:
        misses.append("spearman_lfc is undefined or below threshold")
    if median > thresholds["median_abs_lfc_diff"]:
        misses.append("median_abs_lfc_diff exceeds threshold")
    if jaccard < thresholds["jaccard_sig"]:
        misses.append("jaccard_sig is below threshold")
    return metrics, misses


def cox_metrics(rows, thresholds):
    metrics, misses = {}, []
    for column in ("hr", "ci_low", "ci_high", "p"):
        name = column + "_rel_diff"
        worst = 0.0
        failed = False
        for left, right in rows:
            a, b = left[column], right[column]
            scale = max(abs(a), abs(b))
            worst = max(worst, abs(a - b) / scale if scale else 0.0)
            if not math.isclose(a, b, rel_tol=thresholds[name], abs_tol=thresholds["abs_floor"]):
                failed = True
        metrics[name] = worst
        if failed:
            misses.append(f"{column} exceeds both relative and absolute tolerances")
    return metrics, misses


METRICS = {"auroc_sklearn_proc": auroc_metrics, "de_pydeseq2_deseq2": de_metrics,
           "cox_lifelines_survival": cox_metrics}


def compare(pair_name, pair, primary, second):
    try:
        if input_hashes(primary) != input_hashes(second):
            raise ValueError("Receipt input paths or hashes differ")
        left_meta, right_meta = contract(primary), contract(second)
        for field in pair["contract_fields"]:
            values = (left_meta.get(field), right_meta.get(field))
            if any(v is None or (isinstance(v, str) and not v.strip()) for v in values):
                raise ValueError(f"Missing contract field {field}")
            if values[0] != values[1]:
                raise ValueError(f"Contract field {field} differs")
        left, right = table_rows(primary, pair), table_rows(second, pair)
        required = [c for c in pair["required_columns"] if c != pair.get("match_on")]
        if pair.get("all_rows_must_match") and set(left) != set(right):
            raise ValueError("Row identifiers differ: " + ", ".join(sorted(map(str, set(left) ^ set(right)))))
        rows = [(a, right[k]) for k, a in left.items() if k in right
                and all(a[c] is not None and right[k][c] is not None for c in required)]
    except (ValueError, csv.Error) as exc:
        return "INCOMPARABLE", [str(exc)], {}
    if len(rows) < pair["min_rows"]:
        return "INCOMPARABLE", [f"Need {pair['min_rows']} matched rows, found {len(rows)}"], {"matched_rows": len(rows)}
    metrics, misses = METRICS[pair_name](rows, pair["thresholds"])
    metrics["matched_rows"] = len(rows)
    return "DISAGREE" if misses else "PASS", misses, metrics


def record(args, root, pair):
    empty = dict.fromkeys(("script", "output", "sha256", "receipt_id"))
    entry = dict(key=args.key, pair=args.pair, kind=pair["kind"], thresholds=pair["thresholds"],
                 primary=empty, second=empty)
    if args.command == "record":
        primary = read_side(root, args.primary_script, args.primary)
        second = read_side(root, args.second_script, args.second)
        status, reasons, metrics = compare(args.pair, pair, primary, second)
        entry.update(primary=primary.provenance, second=second.provenance)
    else:
        if not args.reason.strip():
            raise ValueError("--reason must be non-empty")
        status = "MISSING_DEPENDENCY" if args.missing_dependency else "NOT_RUN"
        reasons, metrics = [args.reason.strip()], {}
    entry.update(status=status, reasons=reasons, metrics=metrics, time=records.utc())
    path = records.local_path(root, REPORT)
    with records.locked(root, "crosscheck"):
        entries = records.load(path)
        if args.key in entries:
            previous = entries[args.key]
            entry["history"] = previous.pop("history", []) + [previous]
        entries[args.key] = entry
        records.save(path, entries)
    print(f"{args.key}\t{status}")


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("record")
    skip = commands.add_parser("not-run")
    status = commands.add_parser("status")
    for command in (run, skip, status):
        command.add_argument("--root", required=True)
    for command in (run, skip):
        command.add_argument("--key", required=True)
        command.add_argument("--pair", required=True, choices=METRICS)
    for flag in ("--primary-script", "--primary", "--second-script", "--second"):
        run.add_argument(flag, required=True)
    skip.add_argument("--reason", required=True)
    skip.add_argument("--missing-dependency", action="store_true")
    status.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        root = records.project(args.root)
        if args.command == "status":
            entries = records.load(records.local_path(root, REPORT))
            if args.json:
                print(json.dumps(entries, indent=2))
            else:
                for key, entry in sorted(entries.items()):
                    print(f"{key}\t{entry['pair']}\t{entry['status']}\t{' / '.join(entry['reasons'])}")
        else:
            record(args, root, records.load(PAIRS)["pairs"][args.pair])
    except (OSError, ValueError) as exc:
        print(f"bra_crosscheck: refused: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
