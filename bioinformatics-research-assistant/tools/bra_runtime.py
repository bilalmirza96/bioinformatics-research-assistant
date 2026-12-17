"""Read-only resource estimates, environment comparison and recovery diagnostics.

Redirect snapshot JSON outside bra/ and scripts/ before a run. Compare it later
using snapshot --compare FILE. This describes the calling Python environment.
It never runs project code, retries a job, issues approvals or writes receipts.
"""
import argparse
import datetime as dt
import bra_gate as gate
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys


def memory():
    """Estimate currently available bytes. Respect a visible Linux cgroup v2 cap."""
    try:
        if sys.platform == "darwin":
            lines = subprocess.check_output(["/usr/bin/vm_stat"], timeout=5, text=True)
            size = int(re.search(r"page size of (\d+)", lines)[1])
            return size * sum(int(n) for n in re.findall(r"Pages (?:free|inactive):\s+(\d+)", lines))
        if sys.platform.startswith("linux"):
            available = int(re.search(r"MemAvailable:\s+(\d+)", Path("/proc/meminfo").read_text())[1]) * 1024
            cg = Path("/sys/fs/cgroup")
            if (cg / "memory.max").is_file():
                cap = (cg / "memory.max").read_text().strip()
                if cap != "max":
                    available = min(available, max(0, int(cap) - int((cg / "memory.current").read_text())))
            return available
    except (OSError, ValueError, TypeError, subprocess.SubprocessError):
        pass
    return None


def plan(root, rows, columns, copies, bytes_per_value, scratch_bytes):
    if min(rows, columns, copies, bytes_per_value) <= 0 or scratch_bytes < 0:
        raise ValueError("matrix dimensions, copies and bytes per value must be positive, scratch nonnegative")
    need = rows * columns * copies * bytes_per_value
    ram, disk = memory(), shutil.disk_usage(root).free
    issues = []
    if ram is None:
        issues.append("available memory unknown")
    elif need > ram:
        issues.append("matrix allocation exceeds available memory")
    if scratch_bytes > disk:
        issues.append("scratch estimate exceeds free project disk")
    return {"matrix_bytes": need, "available_memory_bytes": ram, "free_disk_bytes": disk,
            "scratch_bytes": scratch_bytes, "issues": issues,
            "limit": "Dense copies only. Excludes other allocations, GPU, quotas and concurrent jobs."}


def local(root, name):
    p = Path(name)
    if p.is_absolute() or ".." in p.parts or not p.parts:
        raise ValueError("expected project-relative path")
    path = root / p
    if path.resolve() != path:
        raise ValueError("symlink in project path")
    return path


def digest(path):
    if not path.is_file():
        raise ValueError(f"missing regular file {path.name}")
    h = hashlib.sha256()
    with path.open("rb") as f:
        before = os.fstat(f.fileno())
        for block in iter(lambda: f.read(1048576), b""):
            h.update(block)
    after = path.stat()
    if (before.st_ino, before.st_size, before.st_mtime_ns) != (after.st_ino, after.st_size, after.st_mtime_ns):
        raise ValueError("file changed while hashing")
    return h.hexdigest()


def snapshot(root, compare=None):
    files = {}
    for pattern in ("bra/*.json", "bra/approvals/*.json", "scripts/**/*", "*.lock", "renv.lock",
                    "requirements*.txt", "environment*.yml", "pyproject.toml"):
        for path in sorted(root.glob(pattern)):
            if path.is_dir() or "__pycache__" in path.parts:
                continue
            rel = path.relative_to(root).as_posix()
            files[rel] = digest(local(root, rel))
    record = {"schema": 1, "python": platform.python_version(), "platform": platform.platform(),
              "machine": platform.machine(), "files": files,
              "tools": {p.name: digest(p) for p in sorted(Path(__file__).parent.glob("bra*.py"))},
              "packages": sorted((d.metadata.get("Name") or "?") + "==" + str(d.version)
                                 for d in importlib.metadata.distributions())}
    result = {"record": record, "issues": [], "changed": [],
              "limit": "Calling Python, BRA tools, project records, scripts and lockfiles only. Audit raw data separately."}
    if compare:
        old = json.loads(compare.read_text(encoding="utf8"))["record"]
        if old["schema"] != 1:
            raise ValueError("unknown snapshot schema")
        for key, value in record.items():
            if value == old[key]:
                continue
            if isinstance(value, dict):
                result["changed"].extend(key + "/" + k for k in sorted(value.keys() | old[key].keys())
                                         if value.get(k) != old[key].get(k))
            else:
                result["changed"].append(key)
        if result["changed"]:
            result["issues"].append("snapshot drift")
    return result


def audit(root, script):
    """Inspect the last run. Never fall back past failed, incomplete or ambiguous receipts."""
    source = local(root, script)
    if Path(script).parts[0] != "scripts" or script != source.relative_to(root).as_posix():
        raise ValueError("use scripts/<name>")
    runs = local(root, "bra/runs")
    receipts = []
    for path in sorted(runs.glob("*.json")):
        if path.name == "input_hashes.json":
            continue
        row = json.loads(local(root, "bra/runs/" + path.name).read_text(encoding="utf8"))
        if row["id"] != path.stem:
            raise ValueError("receipt id mismatch")
        if row["script"] == script:
            receipts.append(row)
    result = {"script": script, "issues": [], "action": "hold and inspect logs before any retry",
              "limit": "Local integrity only. Recheck approvals, runtime and upstream dependencies separately."}
    issues = result["issues"]
    if not receipts:
        issues.append("no receipt")
        return result
    if any(not r.get("end_utc") or r.get("status") == "running" for r in receipts):
        issues.append("unfinished run, check active process")
        return result
    def end(row):
        stamp = row["end_utc"]
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?Z", stamp):
            raise ValueError("invalid receipt timestamp")
        return dt.datetime.fromisoformat(stamp[:-1])

    receipts.sort(key=end)
    last = receipts[-1]
    if len(receipts) > 1 and end(receipts[-2]) == end(last):
        issues.append("ambiguous receipt order")
        return result
    result["receipt"] = last["id"]
    if last.get("status") != "success" or last.get("exit_status") != 0:
        issues.append("last run failed or interrupted")
        return result

    def check(name, expected):
        try:
            if not expected or digest(local(root, name)) != expected:
                issues.append(f"hash mismatch or missing hash for {name}")
        except (ValueError, OSError):
            issues.append(f"unavailable or outside project scope: {name}")

    check(script, last["script_sha256"])
    check(last["log"], last.get("log_sha256"))
    required = {*gate.APPROVED_FILES, *gate.QUESTION_APPROVED_FILES, gate.APPROVAL, gate.QUESTION_APPROVAL}
    optional = {gate.CONTRAST_FILE, gate.INSPECTION_FILE, gate.FREEZE_FILE, "bra/unavailable_inputs.json", "bra/split-audit.json"}
    names = required | {name for name in optional if local(root, name).exists()}
    if set(last.get("context_sha256") or {}) != names:
        issues.append("missing or changed run context")
    for name, expected in (last.get("context_sha256") or {}).items():
        check(name, expected)
    intake = local(root, "bra/intake.json")
    if intake.is_file():
        data = json.loads(intake.read_text(encoding="utf8"))
        raw = sorted((f["path"], f["sha256"]) for d in data["datasets"] for f in d.get("raw_files", []))
        if raw != sorted((f["path"], f.get("sha256")) for f in last.get("inputs") or []):
            issues.append("input list differs from intake")
    for group in ("inputs", "outputs"):
        if not last.get(group):
            issues.append("no recorded " + group)
        for item in last.get(group) or []:
            check(item["path"], item.get("sha256"))
            if group == "inputs" and item.get("matches_intake") is not True:
                issues.append("input not matched against intake")
    if not issues:
        result["action"] = "recorded hashes match, continue with native gates"
    return result


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    for cmd in ("plan", "snapshot", "audit"):
        parser = sub.add_parser(cmd)
        parser.add_argument("--root", type=Path, required=True)
        if cmd == "plan":
            for flag in ("rows", "columns", "scratch-bytes"):
                parser.add_argument("--" + flag, type=int, required=True)
            parser.add_argument("--copies", type=int, default=3)
            parser.add_argument("--bytes-per-value", type=int, default=8)
        elif cmd == "audit":
            parser.add_argument("--script", required=True)
        else:
            parser.add_argument("--compare", type=Path)
    args = vars(p.parse_args(argv))
    fn = {"plan": plan, "snapshot": snapshot, "audit": audit}[args.pop("command")]
    try:
        args["root"] = args["root"].resolve(strict=True)
        if not args["root"].is_dir():
            raise ValueError("project directory required")
        result = fn(**args)
    except (OSError, ValueError, KeyError, AttributeError, TypeError, RuntimeError) as exc:
        result = {"issues": [str(exc)], "action": "hold and review"}
    print(json.dumps(result, sort_keys=True))
    return 1 if result["issues"] else 0


if __name__ == "__main__":
    sys.exit(main())
