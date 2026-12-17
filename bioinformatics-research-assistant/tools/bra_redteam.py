"""Red-team packets, review status and author responses. Advisory only: nothing here blocks a run or a report.

    bra.py red-team packet  --root R --mode design|results [--report PATH]
    bra.py red-team status  --root R [--report PATH] [--json]
    bra.py red-team respond --root R --mode M --finding ID --quote "the author's words"

The `bra-red-team` agent reads only the packet (bra/red-team/<mode>/packet/). Its final JSON is saved by the
SubagentStop hook `hooks/bra_review_capture.py` into bra/red-team/<mode>/reviews/, never by the session it
reviews. A review is current while the packet's evidence hash still matches the project: the evidence covers
the design records, scripts, receipts, outputs, registry, crosscheck records and the report's headline tables,
not the report's prose, so editing wording does not make a review stale. Author decision 2026-12-17: the red
team never blocks anything; `status` and the report check only warn.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shutil
import sys

from bra_records import digest, file_hash, load, project, save, utc

MODES = ("design", "results")
SEVERITIES = ("CRITICAL", "HIGH", "MEDIUM", "LOW")
SERIOUS = ("CRITICAL", "HIGH")
BASE = "bra/red-team"
DESIGN_FILES = ("bra/project.json", "bra/intake.json", "bra/question.json", "bra/design.json")
REGISTRY = "Reports/OMICS_RESULTS_REGISTRY.json"
CROSSCHECK = "Reports/crosscheck.json"
TEXT_EXT = {".py", ".r", ".R", ".sh", ".qmd", ".rmd", ".Rmd", ".ipynb", ".json", ".csv", ".tsv", ".txt", ".md",
            ".yaml", ".yml"}
MATRIX_EXT = {".h5ad", ".h5", ".hdf5", ".mtx", ".rds", ".rda", ".rdata", ".loom", ".zarr", ".bam", ".cram",
              ".fastq", ".fq", ".gz", ".parquet", ".feather", ".pkl", ".pickle", ".npz", ".npy", ".mat"}
MAX_TABLE_BYTES = 2_000_000


def _excluded(rel: str, controlled: list[str]) -> str | None:
    p = Path(rel)
    if p.parts[:2] == ("data", "raw"):
        return "raw data"
    if p.suffix.lower() in MATRIX_EXT or any(s in MATRIX_EXT for s in (x.lower() for x in p.suffixes)):
        return "cell- or sample-level matrix"
    if any(rel == c or rel.startswith(c.rstrip("/") + "/") for c in controlled):
        return "controlled access"
    if p.suffix not in TEXT_EXT:
        return "not a text file"
    return None


def _controlled(root: Path) -> list[str]:
    intake = load(root / "bra/intake.json")
    paths = intake.get("controlled_paths") or []
    return [str(x).strip("/") for x in paths if isinstance(x, str)]


def _receipt_outputs(root: Path) -> list[str]:
    out = []
    for r in sorted((root / "bra/runs").glob("*.json")):
        try:
            rec = json.loads(r.read_text(encoding="utf8"))
        except ValueError:
            continue
        if rec.get("status") != "success":
            continue
        out += [o["path"] for o in rec.get("outputs") or [] if isinstance(o, dict) and o.get("path")]
    return out


def headline_tables(text: str) -> list:
    """The report's headline tables (R10), the part of the report a review is bound to."""
    import bra_gate as gate
    body = gate._section_deep(text, "Headline review") or ""
    return gate._tables(body)


def collect(root: Path, mode: str, report: str | None) -> tuple[list[str], list[dict]]:
    """Project-relative files that go into the packet, and files left out with the reason."""
    controlled = _controlled(root)
    wanted = list(DESIGN_FILES)
    wanted += [p.relative_to(root).as_posix() for p in sorted((root / "scripts").rglob("*")) if p.is_file()]
    if mode == "results":
        wanted += [p.relative_to(root).as_posix() for p in sorted((root / "bra/runs").glob("*.json"))]
        wanted += _receipt_outputs(root) + [REGISTRY, CROSSCHECK]
        if report:
            wanted.append(report)
    files, skipped = [], []
    for rel in dict.fromkeys(wanted):
        path = root / rel
        if not path.is_file():
            continue
        why = _excluded(rel, controlled)
        if why is None and path.stat().st_size > MAX_TABLE_BYTES:
            why = f"larger than {MAX_TABLE_BYTES} bytes"
        if why:
            skipped.append({"path": rel, "reason": why})
        else:
            files.append(rel)
    return files, skipped


def evidence(root: Path, mode: str, report: str | None) -> dict:
    files, skipped = collect(root, mode, report)
    hashes = {rel: file_hash(root / rel) for rel in files if rel != report}
    claims = headline_tables((root / report).read_text(encoding="utf8")) if report and (root / report).is_file() else []
    return {"mode": mode, "files": hashes, "skipped": skipped, "headline_tables": claims,
            "evidence_sha256": digest({"files": hashes, "claims": claims})}


def packet(root: Path, mode: str, report: str | None) -> Path:
    if mode == "results" and not report:
        raise ValueError("results mode needs --report")
    ev = evidence(root, mode, report)
    dest = root / BASE / mode / "packet"
    if dest.exists():
        shutil.rmtree(dest)
    files = list(ev["files"]) + ([report] if report and (root / report).is_file() else [])
    for rel in files:
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / rel, target)
    import bra_audit
    try:
        audit = bra_audit.audit(root, (), report)
    except Exception as exc:  # noqa: BLE001 - the packet still helps without the audit
        audit = {"error": f"{type(exc).__name__}: {exc}"}
    save(dest / "audit.json", audit)
    manifest = dict(ev, created=utc(), report=report, root=str(root),
                    note="Read only this folder. Files keep their project-relative paths.")
    save(dest / "manifest.json", manifest)
    return dest


def reviews(root: Path, mode: str) -> list[tuple[Path, dict]]:
    out = []
    for p in sorted((root / BASE / mode / "reviews").glob("*.json")):
        try:
            out.append((p, json.loads(p.read_text(encoding="utf8"))))
        except ValueError:
            continue
    return out


def responses(root: Path, mode: str) -> dict:
    return load(root / BASE / mode / "responses.json", {"responses": []})


def status(root: Path, report: str | None = None) -> dict:
    """Warnings only. Results mode is checked when a report is given; design mode always."""
    warnings, modes = [], {}
    for mode in MODES:
        if mode == "results" and not report:
            continue
        found = reviews(root, mode)
        now = evidence(root, mode, report)["evidence_sha256"]
        if not found:
            modes[mode] = {"state": "missing"}
            if mode == "results":
                warnings.append("no red-team review of the results (bra.py red-team packet --mode results, then "
                                "dispatch bra-red-team)")
            continue
        path, review = found[-1]
        current = review.get("evidence_sha256") == now
        answered = {r["finding"] for r in responses(root, mode)["responses"]}
        open_serious = [f.get("id") for f in review.get("findings") or []
                        if f.get("severity") in SERIOUS and f.get("id") not in answered]
        modes[mode] = {"state": "current" if current else "stale", "review": path.relative_to(root).as_posix(),
                       "findings": len(review.get("findings") or []), "open_serious": open_serious}
        if not current:
            warnings.append(f"{mode} red-team review is stale: the evidence changed since {path.name}")
        if open_serious:
            warnings.append(f"{mode} red-team findings without a fix or the author's response: "
                            + ", ".join(map(str, open_serious)) + " (list them in the report's limitations)")
    return {"advisory": True, "modes": modes, "warnings": warnings}


def respond(root: Path, mode: str, finding: str, quote: str) -> dict:
    if not quote.strip():
        raise ValueError("--quote needs the author's own words")
    found = reviews(root, mode)
    if not found:
        raise ValueError(f"no {mode} review to respond to")
    ids = {str(f.get("id")) for f in found[-1][1].get("findings") or []}
    if finding not in ids:
        raise ValueError(f"finding {finding} is not in the latest {mode} review")
    data = responses(root, mode)
    data["responses"].append({"finding": finding, "quote": quote, "review": found[-1][0].name, "time": utc()})
    save(root / BASE / mode / "responses.json", data)
    return data["responses"][-1]


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="bra.py red-team", description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("packet")
    a.add_argument("--root", required=True, type=Path)
    a.add_argument("--mode", required=True, choices=MODES)
    a.add_argument("--report")
    s = sub.add_parser("status")
    s.add_argument("--root", required=True, type=Path)
    s.add_argument("--report")
    s.add_argument("--json", action="store_true")
    r = sub.add_parser("respond")
    r.add_argument("--root", required=True, type=Path)
    r.add_argument("--mode", required=True, choices=MODES)
    r.add_argument("--finding", required=True)
    r.add_argument("--quote", required=True)
    args = p.parse_args(argv)
    try:
        root = project(args.root)
        if args.cmd == "packet":
            dest = packet(root, args.mode, args.report)
            print(f"packet: {dest}\nNext: dispatch the bra-red-team agent with mode {args.mode} and this path.")
        elif args.cmd == "status":
            st = status(root, args.report)
            if args.json:
                print(json.dumps(st, indent=2))
            else:
                for mode, row in st["modes"].items():
                    print(f"{mode}: {row['state']}" + (f", {row['findings']} findings, open serious: "
                                                       f"{row['open_serious'] or 'none'}" if "findings" in row else ""))
                for w in st["warnings"]:
                    print("  warn " + w)
        else:
            print(json.dumps(respond(root, args.mode, args.finding, args.quote), indent=2))
    except ValueError as exc:
        print(f"bra.py red-team: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
