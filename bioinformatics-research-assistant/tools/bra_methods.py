"""Offline evidence and input audit. Emits JSON without writing project files.

Optional bra/unavailable_inputs.json is a list of exact catalog input tokens
known unavailable for this question. Negative evidence can block a candidate.
No declaration of availability can override an inspection or authorize use.
--strict exits 1 for outstanding review items and 2 for invalid files.
"""
import argparse
import collections
import json
import re
import sys
from pathlib import Path

import bra_gate as G


def read_catalog(path):
    doc = json.loads(path.read_text(encoding="utf-8"))
    rows = doc.get("modules") if isinstance(doc, dict) else doc
    if not isinstance(rows, list) or not rows:
        raise ValueError("expected a nonempty module list")
    seen = set()
    for m in rows:
        if not isinstance(m, dict) or not isinstance(m.get("id"), str) or not m["id"].strip() or m["id"] in seen:
            raise ValueError("invalid or duplicate module ID")
        seen.add(m["id"])
        for field in ("input_contract", "question_types", "extends"):
            tokens = m.get(field, [])
            if not isinstance(tokens, list) or any(not isinstance(t, str) or not t.strip() for t in tokens):
                raise ValueError(f"{m['id']} invalid {field}")
        for field in ("benchmark", "paper", "package", "registry", "code_source"):
            if m.get(field) is not None and not isinstance(m[field], dict):
                raise ValueError(f"{m['id']} invalid {field}")
    return rows, doc.get("catalog_version") if isinstance(doc, dict) else None


def context(root, modules):
    if root is None:
        return {}
    if not (root / "bra").is_dir():
        raise ValueError("missing project bra directory")
    unavailable = G.unavailable_inputs(root, modules)
    inputs, issues = [], []
    if (root / G.INSPECTION_FILE).exists():
        check = G.check_inspection(root)
        issues = check.hard + [w for w in check.warn if "N2" in str(w)]
        if not issues:
            inputs = G.load(root, G.INSPECTION_FILE)["inputs"]
            if any(not e.get("files_read") for e in inputs):
                issues.append("Inspection lacks source file stamps. Reinspect before selection.")
                inputs = []
    return dict(inputs=inputs, issues=issues, intake=G.load(root, "bra/intake.json") or {},
                unavailable=unavailable)


def benchmark_status(m):
    b = m.get("benchmark") or {}
    doi = str(b.get("doi") or "").strip()
    finding = b.get("finding")
    if doi and not re.fullmatch(r"10\.\d{4,9}/\S+", doi):
        return "invalid_identifier"
    if not doi or not isinstance(finding, str) or not finding.strip():
        return "incomplete" if doi or finding else "missing"
    if doi.casefold() == str((m.get("paper") or {}).get("doi") or "").strip().casefold():
        return "same_as_method_paper"
    return "recorded_independence_unchecked"


def assess(m, ctx):
    contract = m.get("input_contract", [])
    missing = sorted(set(contract).intersection(ctx.get("unavailable", [])))
    check = G.method_input_check(m, ctx.get("inputs", []), ctx.get("intake", {}))
    coverage = "none" if not check["checked"] else "partial" if check["not_checked"] else "all_tokens"
    blocks = []
    if missing:
        blocks.append("Unavailable: " + ", ".join(missing))
    if check["checked"] and ctx.get("issues"):
        blocks.append("Refresh invalid inspection")
    elif check["missing"]:
        blocks.append("Check inputs: " + ", ".join(x["contract"] for x in check["missing"]))
    if check["declared"]:
        blocks.append("Verify declarations: " + ", ".join(x["contract"] for x in check["declared"]))
    tasks = []
    status = benchmark_status(m)
    if status != "recorded_independence_unchecked":
        tasks.append("obtain_independent_benchmark")
    else:
        tasks.append("review_independence_and_applicability")
    if not (m.get("package") or {}).get("version_tested"):
        tasks.append("verify_package_version")
    if not contract:
        tasks.append("define_input_contract")
    if check["not_checked"]:
        tasks.append("review_unchecked_inputs")
    if blocks:
        tasks.append("resolve_input_blocks")
    return dict(coverage=coverage, checked_tokens=check["checked"], unchecked=check["not_checked"],
                matched_input=check["input"], missing=check["missing"], declared=check["declared"],
                unavailable=missing, blocks=blocks, benchmark_status=status, tasks=tasks,
                contraindications=m.get("contraindications") or [], selection_authorized=False)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--catalog", type=Path, default=G.CATALOG)
    ap.add_argument("--root", type=Path)
    ap.add_argument("--strict", action="store_true", help="Fail while any scientific review remains open")
    a = ap.parse_args(argv)
    try:
        modules, version = read_catalog(a.catalog)
        ctx = context(a.root, modules)
        rows = [dict(id=m["id"], evidence_level=m.get("evidence_level", "unverified"),
                     benchmark=m.get("benchmark"), registry_status=(m.get("registry") or {}).get("evidence_status"),
                     **assess(m, ctx)) for m in modules]
        print(json.dumps(dict(catalog_version=version, catalog_sha256=G.sha256(a.catalog),
                              inspection_issues=ctx.get("issues", []),
                              coverage=collections.Counter(r["coverage"] for r in rows),
                              benchmark_status=collections.Counter(r["benchmark_status"] for r in rows),
                              tasks=collections.Counter(t for r in rows for t in r["tasks"]),
                              modules=rows), indent=2))
        return int(a.strict and any(r["tasks"] for r in rows))
    except (OSError, ValueError, AttributeError, TypeError, KeyError) as exc:
        print(f"bra_methods: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
