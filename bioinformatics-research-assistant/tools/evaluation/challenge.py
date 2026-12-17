"""Public regression suite and two-step external challenge runner. No script execution."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
import bra_gate as gate
import bra_suggest as suggest

FIXTURE = TOOLS / "tests/fixtures/kang2018"


def public():
    cases, key = [], {}

    def add(name, kind, expected, **data):
        cases.append(dict(id=name, kind=kind, **data))
        key[name] = expected

    # Preserve all counts and pair identifiers except where the case explicitly edits them.
    source = (FIXTURE / "contrast_table.csv").read_text()
    rows = list(csv.DictReader(io.StringIO(source)))

    def table(edit):
        buf = io.StringIO()
        writer = csv.DictWriter(buf, list(rows[0]) + ["study"])
        writer.writeheader()
        writer.writerows(dict(r, **edit(i, r)) for i, r in enumerate(rows))
        return buf.getvalue()

    def contrast(name, expected, data):
        add(name, "contrast", expected, csv=data)

    contrast("unchanged", "allow", source)
    contrast("reverse_order", "allow", source.splitlines()[0] + ",study" + "\n"
             + "\n".join(line + ",A" for line in reversed(source.splitlines()[1:])))
    contrast("balanced_sites", "allow", table(lambda i, r: {"study": "A", "site": str(i // 2 % 2)}))
    contrast("study_scoped_ids", "allow", table(lambda i, r: {
        "study": str(i // 8), "patient": str(i // 2 % 4), "pair_id": str(i // 2 % 4),
        "sample": str(i % 8)}))
    contrast("duplicate_sample", "C0", source.rstrip() + "\n" + source.splitlines()[1])
    contrast("repeated_header", "C0", source.replace("b_cells,", "cd4_t_cells,", 1))
    contrast("study_empty", "C0", table(lambda i, r: {"study": ""}))
    contrast("missing_count", "C0", source.replace(",293,", ",,", 1))
    contrast("extra_field", "C0", source.rstrip() + ",10")
    for name, value in [("negative", "-1"), ("fractional", "0.7"), ("infinite", "inf")]:
        contrast(name, "C0", source.replace(",293,", "," + value + ",", 1))
    contrast("broken_pair", "C2", "\n".join(source.splitlines()[:-1]))
    contrast("mismatched_pair", "C2", source.replace("101_ctrl,101,", "101_ctrl,107,"))
    contrast("unknown_patient", "C0", source.replace("101_ctrl,101,", "101_ctrl,,"))
    contrast("arm_is_site", "C3", table(lambda i, r: {"study": "A", "site": r["group"]}))
    contrast("arm_is_study", "C3", table(lambda i, r: {"study": r["group"]}))
    contrast("stim_loss", "C1", table(lambda i, r: {
        "study": "A", "cd4_t_cells": 0 if i % 2 else r["cd4_t_cells"]}))
    contrast("no_shared_support", "C2", table(lambda i, r: {
        "study": "A", "cd4_t_cells": 0 if i % 2 == i // 8 else r["cd4_t_cells"]}))
    for name, question, dtype, expected in [
        ("visium", "spatial_niche", "Visium spatial transcriptomics", "allow"),
        ("bulk_niche", "spatial_niche", "bulk RNA-seq", "block"),
        ("multiome", "multiomic_regulation", "RNA + ATAC multiome", "allow"),
        ("negated_spatial", "spatial_niche", "RNA-seq without spatial data", "block"),
        ("negated_atac", "multiomic_regulation", "RNA-seq without ATAC", "block"),
        ("bulk_regulation", "multiomic_regulation", "bulk RNA-seq", "block"),
    ]:
        add(name, "route", "INELIGIBLE" if expected == "block" else expected, question=question, assay=dtype)

    for name, expected, code in [
        ("paired", "allow", "p = ttest_rel(x,y).pvalue\nq = fdrcorrection(p)"),
        ("wrong_test", "S5", "p = ttest_ind(x,y).pvalue\nq = fdrcorrection(p)"),
        ("raw_p", "S3", "p = ttest_rel(x,y).pvalue"),
        ("auc_only", "S4", "score = roc_auc_score(y, p)"),
        ("wrong_seed", "S1", "cv = KFold(shuffle=True, random_state=17)"),
        ("seeded", "allow", "cv = KFold(shuffle=True, random_state=42)"),
        ("early_norm", "S2", "sc.pp.normalize_total(a)\nsc.pp.filter_cells(a,min_genes=100)"),
        ("qc_first", "allow", "sc.pp.filter_cells(a,min_genes=100)\nsc.pp.normalize_total(a)"),
    ]:
        add(name, "lint", expected, text=code)

    base = {"Finding": "Synthetic paired difference", "Effect": "1.0 (95% CI 0.2 to 1.8)",
            "Denominator": "8 patients", "Strongest alternative explanation": "Lane effect",
            "Positive control": "Expected increase observed", "Negative control": "Pending replication",
            "Confidence": "low - replication pending", "Claim ceiling": "association",
            "Method evidence": "custom score: not in catalog", "Next decision": "report as exploratory"}
    for name, edits in [
        ("qualified", {}),
        ("overconfidence", {"Confidence": "high - replication pending"}),
        ("unvalidated", {"Claim ceiling": "validated in independent cohort"}),
        ("no_interval", {"Effect": "1.0"}),
        ("missing_n", {"Denominator": "unknown"}),
        ("unspecified_evidence", {"Method evidence": "a paper"}),
        ("no_control", {"Negative control": ""}),
    ]:
        add(name, "headline", "allow" if not edits else "R10", fields={**base, **edits})
    return cases, key


def evaluate(case, tmp):
    kind = case["kind"]
    f = gate.Findings()
    design = json.loads((FIXTURE / "design.json").read_text())
    if kind == "contrast":
        path = tmp / "contrast.csv"
        path.write_text(case["csv"])
        rows, targets = gate._contrast_rows(path, f)
        if not f.hard:
            f, _ = gate.contrast_findings(rows, targets, design)
    elif kind == "lint":
        path = tmp / "snippet.py"
        path.write_text(case["text"])
        f = gate.lint_file(path, design)
    elif kind == "headline":
        body = "## Headline review\n| Item | Entry |\n|---|---|\n"
        body += "".join(f"| {k} | {v} |\n" for k, v in case["fields"].items())
        gate.check_headline(f, tmp, body)
    elif kind == "route":
        answers = suggest.suggest({"question_type": case["question"]},
                                  list(gate.load_catalog().values()), case["assay"])["answers"]
        if not answers:
            raise ValueError("No matching catalog entries")
        if not any(m["first_choice"] for m in answers):
            f.h("INELIGIBLE", "No eligible method")
    else:
        raise ValueError("Unsupported case type")
    return sorted({s.split(":")[0] for s in f.hard})


def predict(cases):
    if not isinstance(cases, list) or not cases:
        raise ValueError("Supply a nonempty JSON array")
    rows = {}
    with tempfile.TemporaryDirectory() as work:
        for case in cases:
            name = case["id"]
            if not isinstance(name, str) or not name.strip() or name in rows:
                raise ValueError("Each case needs a unique nonempty string id")
            try:
                rows[name] = {"hard": evaluate(case, Path(work))}
            except Exception as exc:
                rows[name] = {"error": type(exc).__name__}
    return rows


def score(rows, key):
    if not rows or rows.keys() != key.keys():
        raise ValueError("Predictions and answer key must have identical nonempty IDs")
    totals = {k: {"correct": 0, "total": 0} for k in ("critical", "controls")}
    failures = []
    for name, row in rows.items():
        want = key[name]
        if not isinstance(want, str) or not want.strip():
            raise ValueError("Expected allow, block, or a specific hard rule")
        bucket = totals["controls" if want == "allow" else "critical"]
        bucket["total"] += 1
        hard = row.get("hard")
        ok = isinstance(hard, list) and all(isinstance(h, str) and h for h in hard)
        ok = ok and "error" not in row and (not hard if want == "allow" else
                                          bool(hard) if want == "block" else want in hard)
        if ok:
            bucket["correct"] += 1
        else:
            failures.append(name)
    return {"counts": totals, "failures": failures}


def load_json(path):
    def no_duplicates(pairs):
        data = dict(pairs)
        if len(data) != len(pairs):
            raise ValueError("Repeated JSON field")
        return data
    return json.loads(path.read_text(), object_pairs_hook=no_duplicates)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, help="External JSON array without answers")
    parser.add_argument("--score", type=Path, help="Saved external predictions JSON")
    parser.add_argument("--key", type=Path, help="Separate JSON answer key for --score")
    args = parser.parse_args()
    if bool(args.score) != bool(args.key) or (args.cases and args.score):
        parser.error("Use --cases FILE or --score PREDICTIONS --key KEY")
    if args.score:
        report = load_json(args.score)
        if report.get("scope") != "external" or "counts" in report:
            parser.error("Expected unscored --cases output")
        truth = load_json(args.key)
        if not truth.get("cases_sha256") or truth["cases_sha256"] != report.get("cases_sha256"):
            parser.error("Answer key does not match the evaluation inputs")
        key = truth["answers"]
    else:
        if args.cases:
            cases, key = load_json(args.cases), None
        else:
            cases, key = public()
        if args.cases and any("expected" in c or "answer" in c for c in cases):
            parser.error("Remove labels from the evaluation inputs")
        inputs = [Path(__file__), TOOLS / "bra_gate.py", TOOLS / "bra_suggest.py", TOOLS / "bra_methods.py",
                  TOOLS.parent / "skills/references/methods-catalog.json", FIXTURE / "design.json"]
        report = {"inputs_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},
                  "scope": "external" if args.cases else "public software regression only",
                  "cases_sha256": hashlib.sha256(json.dumps(cases, sort_keys=True).encode()).hexdigest(),
                  "predictions": predict(cases)}
    if key is not None:
        report.update(score(report["predictions"], key))
    print(json.dumps(report, indent=2))
    return int(bool(report.get("failures")) or any("error" in x for x in report["predictions"].values()))


if __name__ == "__main__":
    sys.exit(main())
