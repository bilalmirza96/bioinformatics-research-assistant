"""Collect project checks and open work without running code or modifying approvals."""
import argparse
import csv
import json
from pathlib import Path
import sys

import bra
import bra_gate as gate
import bra_methods as methods
import bra_review
import bra_split_audit
import bra_claims
import bra_runtime
import bra_redteam


def crosscheck_notes(root, keys):
    """Advisory notes from Reports/crosscheck.json for registered keys. Never blockers."""
    entries = gate.load(root, "Reports/crosscheck.json") or {}
    pending, warnings = [], []
    for key in sorted(keys):
        entry = entries.get(key)
        status = (entry or {}).get("status")
        why = "; ".join((entry or {}).get("reasons") or [])
        if entry is None:
            pending.append(f"{key}: no second-implementation record (bra.py crosscheck record, or not-run --reason)")
        elif status in ("DISAGREE", "INCOMPARABLE"):
            warnings.append(f"{key}: second implementation {status} ({why}); cap confidence at low and say so "
                            "with the claim")
        elif status in ("NOT_RUN", "MISSING_DEPENDENCY"):
            warnings.append(f"{key}: second implementation {status}: {why}")
    return {"pending": pending, "warnings": warnings}


def audit(root, scripts=(), report=None):
    if not (root / "bra/project.json").is_file():
        raise ValueError("missing bra/project.json")
    blockers, warnings, pending, guidance = [], [], [], []
    checked = []

    def collect(name, findings):
        checked.append(name)
        blockers.extend(f"{name}: {x}" for x in findings.hard)
        warnings.extend(f"{name}: {x}" for x in findings.warn)

    for name, check in (("intake", gate.check_intake), ("question", gate.check_question),
                        ("author-question", gate.check_question_approval), ("design", gate.check_design),
                        ("author-design", gate.check_approval), ("freeze", gate.freeze_for_status)):
        collect(name, check(root))
    design = gate.load(root, "bra/design.json") or {}
    if gate.needs_contrast(design):
        collect("post-QC contrast", gate.check_contrast(root))
    validation = root / "bra/split-audit.json"
    if validation.exists():
        checks = bra_split_audit.audit(json.loads(validation.read_text(encoding="utf8"),
                                                 object_pairs_hook=bra_split_audit.unique_object))
        checked.extend(checks["checked"])
        blockers.extend(checks["findings"])
    selected = design.get("methods") or []
    if not selected:
        pending.append("No module IDs mapped. Check tool contracts manually.")
    else:
        collect("inspection", gate.check_inspection(root))
        collect("methods", gate.check_methods(root, selected)[0])
        modules, _ = methods.read_catalog(gate.CATALOG)
        context = methods.context(root, modules)
        with (bra.REF / "skill-index.tsv").open(encoding="utf8") as f:
            index = {r["name"]: r for r in csv.DictReader(f, delimiter="\t")}
        for m in modules:
            if m["id"] not in selected:
                continue
            mid = m["id"]
            evidence = methods.assess(m, context)
            blockers.extend(f"{mid}: {x}" for x in evidence["blocks"])
            guidance.extend(f"{mid}: {x}" for x in evidence["tasks"])
            if m.get("evidence_level") == "unverified":
                blockers.append(f"{mid}: unverified evidence")
            if m.get("pack_skill"):
                row = index.get(m["pack_skill"])
                if not row or bra.resolve(row)["source"] != "match":
                    blockers.append(f"{mid}: missing or changed skill document")
    run_scripts = set(scripts)
    required_files = set(scripts) | {"bra/design.json", "bra/question.json"}
    required_claims = set()
    if validation.exists():
        required_files.add("bra/split-audit.json")
    if report:
        path = (root / report).resolve(strict=True)
        if not path.is_relative_to(root):
            raise ValueError("report outside project")
        collect("report", gate.check_report(root, path))
        required_files.add(path.relative_to(root).as_posix())
        results = (gate.load(root, gate.REGISTRY) or {}).get("results", {})
        required_claims = {k for k, item in results.items()
                           if item.get("current", {}).get("status") != "retired"}
        for key in sorted(required_claims):
            current = results[key]["current"]
            run_scripts.add(current["script"])
            source = (root / current["source_file"]).resolve(strict=True)
            if not source.is_relative_to(root) or source.relative_to(root).parts[0] not in gate.OUTPUT_DIRS:
                raise ValueError(f"invalid claim source for {key}")
            state = bra_claims.match(source, current.get("source_key"), current["value"])
            if state == "manual":
                pending.append(f"{key}: check source value manually")
            elif state != "matched":
                blockers.append(f"{key}: source value {state}")
    # Code checks the red team relies on (plan step 3): every script behind a run or a registered result
    # passes the rigor lint (seeds, QC order, BH, AUROC bootstrap CI, paired tests, cell states, doublets).
    for script in sorted(run_scripts):
        path = root / script
        if path.is_file():
            lint = gate.lint_file(path, design or None)
            blockers.extend(f"lint {script}: {x}" for x in lint.hard)
            warnings.extend(f"lint {script}: {x}" for x in lint.warn)
    # Second implementation (advisory): each active registered result has a crosscheck record.
    notes = crosscheck_notes(root, required_claims)
    pending.extend(notes["pending"])
    warnings.extend(notes["warnings"])
    # Advisory only (author decision 2026-12-17): red-team status adds warnings, never blockers.
    rel_report = (root / report).resolve().relative_to(root).as_posix() if report else None
    warnings.extend(f"red-team: {w}" for w in bra_redteam.status(root, rel_report)["warnings"])
    for script in sorted(run_scripts):
        record = bra_runtime.audit(root, script)
        checked.append(script)
        blockers.extend(f"{script}: {x}" for x in record["issues"])
    directory = root / "bra/reviews"
    reviews = {}
    if directory.exists():
        for folder in sorted(directory.iterdir()):
            if folder.is_dir():
                row = bra_review.run(argparse.Namespace(root=root, id=folder.name, action="status", head=None))
                reviews[folder.name] = dict(state=row["state"], head=row["head"])
                if row["state"] == "signed":
                    required_files.difference_update(row["snapshot"]["files"])
                    required_claims.difference_update(row["snapshot"]["claims"])
                elif row["events"][-1]["action"] != "sign":
                    pending.append(f"review {folder.name}: {row['state']}")
    for item in sorted(required_files | {f"claim {k}" for k in required_claims}):
        pending.append(f"Current independent review missing for {item}")
    return dict(state="blocked" if blockers else "review" if warnings or pending else "checks_complete",
                checked=checked, blockers=blockers, warnings=warnings, pending=pending, reviews=reviews, method_guidance=guidance,
                next=next(iter(blockers + pending + warnings), "Confirm scope with the author"),
                limit="Read-only triage. Run checks cover requested scripts and active registry scripts when auditing a report. No permission to execute or publish.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", required=True, type=Path)
    p.add_argument("--script", action="append", default=[])
    p.add_argument("--report")
    a = p.parse_args()
    try:
        result = audit(a.root.resolve(strict=True), a.script, a.report)
    except (ValueError, TypeError, KeyError, AttributeError, IndexError, OSError, RuntimeError) as exc:
        result = {"state": "blocked", "error": str(exc)}
    print(json.dumps(result, indent=2))
    return {"blocked": 2, "review": 1, "checks_complete": 0}[result["state"]]


if __name__ == "__main__":
    sys.exit(main())
