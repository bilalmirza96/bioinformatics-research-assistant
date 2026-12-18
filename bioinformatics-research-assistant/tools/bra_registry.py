#!/usr/bin/env python3
"""bra_registry.py - write BRA results into Reports/OMICS_RESULTS_REGISTRY.json through CRA's registry tool.

BRA does not keep its own registry code. It forwards to CRA's analysis_registry.py, so a BRA registry has the
CRA schema (results[key].current + history[]) and CRA's claim_audit.py, registry_lint.py and write-* skills read
it with --registry Reports/OMICS_RESULTS_REGISTRY.json. The file name differs from MASTER_ANALYSIS_REGISTRY on
purpose: that name marks a CRA clinical project, whose HALT guards would then govern omics scripts.

  python3 bra_registry.py --root <project> init
  python3 bra_registry.py --root <project> upsert --id DE.cd8.log2fc --label "..." --value 1.2 --ci 0.4,2.0 \
      --p 0.003 --n "6 patients" --analysis-id A03 --script scripts/03_de.py --source-file Reports/de.json \
      --source-key cd8 --date 2026-11-28 --reason "first run"
  python3 bra_registry.py --root <project> upsert-batch --from Reports/results_A03.json
  python3 bra_registry.py --root <project> render
  python3 bra_registry.py --root <project> run scripts/03_de.py [-- <script arguments>]
  python3 bra_registry.py run scripts/03_de.py          (the project is found from the script or the directory)

Before writing, every result's --script must exist under scripts/ and pass `bra_gate.py lint`, and the question
and design must be approved: a number from an unlinted or unapproved run never enters the registry. When the
design tests at patient level (test_level pseudobulk, mixed_model or patient), bra/contrast.json must exist and
hold no hard finding (`bra_gate.py contrast`, run after QC): a contrast that did not survive QC yields no result.

`run` executes one script under scripts/ (.py with ~/.venvs/data/bin/python when it exists, else this Python;
.R with Rscript; BRA_PYTHON and BRA_RSCRIPT override) from the project folder, after the same approval and lint
checks. It shows the script's output and keeps it in bra/runs/<id>.log, and writes the receipt
bra/runs/<script-stem>-<UTC time>.json: command, argv, cwd, start and end (UTC), wall seconds, exit status,
interpreter path and version, versions of the packages the script imports, SHA-256 of the input files named in
bra/intake.json (reused from bra/runs/input_hashes.json while size and mtime are unchanged), and SHA-256 of every
file the run created or changed under results/ or Reports/. The file list reflects directory
changes, not proven authorship. Use an isolated project directory. Runs go in parallel (lead author, 2026-12-17: "it should be an
orchestra master running multiple jobs at a time"). Each receipt names the runs whose time overlapped
it (concurrent_runs); its output list may then hold files that those runs wrote. Registry calls take a
local advisory lock and wait for each other (BRA_LOCK_WAIT seconds, default 600). Context hashes bind new writes to approvals and project records. Historical
receipts remain readable but require review and a fresh run before new registration. `run` exits with the script's exit status.

Planned methods (design.methods) are checked against the input inspection before a run and before a write:
both refuse when bra/inspection.json is missing, or when a planned module's input contract needs a fact the
inspection lacks (`bra_gate.py inspect`, finding M1). Replace the method in the design or settle the fact.
A project whose design lists no methods is not checked.

Outcome questions (outcome_association, response_prediction, signature_validation): a script that names an
outcome column runs only after the feature is frozen (bra/feature_freeze.json, `bra_gate.py freeze`), and its
results are registered only when its last run started after the freeze.

A write (upsert, upsert-batch) then needs that receipt (Astra D7): the last run of the script succeeded, the script
is unchanged since, and the files the run wrote exist and are unchanged. A result's source file under results/ or
Reports/ must be one of them. A lint-clean script that never ran yields no result.
"""
from __future__ import annotations

from contextlib import contextmanager
import datetime as dt
import tempfile
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bra_gate as G
import bra_claims  # noqa: E402

REL = "Reports/OMICS_RESULTS_REGISTRY.json"
WRITE_CMDS = {"upsert", "upsert-batch"}
DATA_PY = Path.home() / ".venvs/data/bin/python"
HASH_CACHE = G.RUNS_DIR + "/input_hashes.json"
PY_IMPORT = re.compile(r"^\s*(?:import|from)\s+([A-Za-z_]\w*)", re.M)
R_IMPORT = re.compile(r"\b(?:library|require|requireNamespace|loadNamespace)\s*\(\s*[\"']?([A-Za-z][\w.]*)|\b([A-Za-z][\w.]*)::")
# run inside the script's own interpreter: its version, and the installed version of each imported package
PY_PROBE = """import json, sys
import importlib.metadata as md
try:
    dists = md.packages_distributions()
except Exception:
    dists = {}
out = {}
for name in sys.argv[1:]:
    for dist in dists.get(name, [name]):
        try:
            out[dist] = md.version(dist)
        except Exception:
            pass
print(json.dumps({"version": sys.version.split()[0], "packages": out}))
"""
R_PROBE = ("a <- commandArgs(TRUE); cat(R.version.string, '\\n'); for (p in a) { v <- tryCatch(as.character("
           "utils::packageVersion(p)), error = function(e) NA); if (!is.na(v)) cat(p, v, '\\n') }")


def cra_registry_tool() -> Path:
    cands = []
    if os.environ.get("CRA_PLUGIN_ROOT"):
        cands.append(Path(os.environ["CRA_PLUGIN_ROOT"]))
    cands.append(Path.home() / "Claude/dev/clinical-research-assistant/clinical-research-assistant")
    cache = Path.home() / ".claude/plugins/cache/cra-marketplace/clinical-research-assistant"
    if cache.is_dir():
        cands += sorted((p for p in cache.iterdir() if p.is_dir()), reverse=True)
    for c in cands:
        t = c / "skills/internal/analyze/scripts/analysis_registry.py"
        if t.is_file():
            return t
    sys.exit("bra_registry: CRA's analysis_registry.py was not found; install the clinical-research-assistant "
             "plugin or set CRA_PLUGIN_ROOT")


def _arg(args: list[str], flag: str) -> str:
    if sum(a == flag or a.startswith(flag + "=") for a in args) > 1:
        sys.exit(f"bra_registry: refused, duplicate {flag}")
    if any(a.startswith(flag + "=") for a in args):
        return next(a.split("=", 1)[1] for a in args if a.startswith(flag + "="))
    return args[args.index(flag) + 1] if flag in args and args.index(flag) + 1 < len(args) else ""


def _results_in(cmd: str, args: list[str], root: Path) -> list[tuple]:
    """(script, source file, key, value) of every result the command would write."""
    if cmd == "upsert":
        return [(_arg(args, "--script"), _arg(args, "--source-file"), _arg(args, "--source-key"), _arg(args, "--value"))]
    src = _arg(args, "--from")
    p = Path(src) if Path(src).is_absolute() else root / src
    try:
        payloads = json.loads(p.read_text(encoding="utf-8"), object_pairs_hook=bra_claims.unique_object,
                              parse_constant=bra_claims.reject_constant)
        if isinstance(payloads, dict) and set(payloads) == {"entries"}:
            payloads = payloads["entries"]
    except (OSError, ValueError) as exc:
        sys.exit(f"bra_registry: cannot read {src}: {exc}")
    if not isinstance(payloads, list) or not payloads or not all(isinstance(x, dict) for x in payloads):
        sys.exit("bra_registry: refused, expected a nonempty JSON list of result records")
    return [(str(x.get("script") or ""), str(x.get("source_file") or ""), x.get("source_key"), x.get("value")) for x in payloads
            if (x.get("op") or "upsert") == "upsert"]


def check_planned_methods(root: Path, design: dict | None) -> None:
    """Refuse when design.methods is set and the inspection is missing, or a planned module's input check is a
    hard finding (M1). Unknown IDs are allowed at planning time but cannot pass execution."""
    methods = [m for m in (design or {}).get("methods") or [] if isinstance(m, str) and m.strip()]
    if not methods:
        return
    if G.load(root, G.INSPECTION_FILE) is None:
        sys.exit(f"bra_registry: refused, design.methods lists {len(methods)} planned method(s) but "
                 f"{G.INSPECTION_FILE} is missing:\n  run bra_inspect.py <data path> --root {root} on each input, "
                 f"then bra_gate.py inspect --root {root}")
    MF, _ = G.check_methods(root, methods)
    for warning in MF.warn:
        print("bra_registry: " + warning, file=sys.stderr)
    inspection = G.check_inspection(root)
    blocked = MF.hard + inspection.hard + [w for w in inspection.warn if w.startswith("N2")]
    if any(not i.get("files_read") for i in G.load(root, G.INSPECTION_FILE).get("inputs", []) if isinstance(i, dict)):
        blocked.append("Missing source stamps. Refresh the inspection before execution.")
    catalog = G.load_catalog()
    for mid in methods:
        if catalog.get(mid, {}).get("evidence_level") == "unverified":
            blocked.append(f"{mid}: unverified module")
    if blocked:
        sys.exit("bra_registry: refused, a planned method (design.methods) fails its input check:\n  "
                 + "\n  ".join(blocked) + "\n  Settle the fact and inspect again, or replace the method in "
                 "bra/design.json (the author approves the change)")


def check_freeze(root: Path, scripts: list[str], strict: bool) -> None:
    """Outcome questions: a script that names an outcome column needs a frozen feature. A run needs the freeze
    to exist; a registry write also needs the script's last run to be newer than the freeze (F4)."""
    if not G.needs_survival(root):
        return
    cols = G.outcome_columns(root)
    reading = [s for s in scripts if s and G.reads_outcomes(root / s, cols)]
    if not reading:
        return
    hard = [x for x in G.check_feature_freeze(root, reading).hard if strict or not x.startswith("F4")]
    if hard:
        sys.exit(f"bra_registry: refused, {', '.join(reading)} reads outcome column(s) and the feature freeze "
                 "is not in order:\n  " + "\n  ".join(hard))


def check_scripts(root: Path, scripts: list[str], what: str, strict_freeze: bool = True) -> dict | None:
    """Approval, planned-method input checks, lint and the feature freeze: the checks shared by a registry write
    and a run. Returns the design."""
    st = G.check_status(root)
    if st.hard:
        sys.exit("bra_registry: refused, the project is not approved:\n  " + "\n  ".join(st.hard))
    design = G.load(root, "bra/design.json")
    check_planned_methods(root, design)
    bad = []
    for s in scripts:
        sp = (root / s).resolve()
        if not s or not sp.is_file() or (root / "scripts").resolve() not in sp.parents:
            bad.append(f"script '{s}' must be a file under scripts/")
            continue
        bad += G.lint_file(sp, design).hard
    if bad:
        sys.exit(f"bra_registry: refused, {what} lint-clean scripts under scripts/:\n  " + "\n  ".join(bad))
    check_freeze(root, scripts, strict_freeze)
    return design


def _context(root: Path) -> dict:
    files = (*G.APPROVED_FILES, *G.QUESTION_APPROVED_FILES, G.APPROVAL, G.QUESTION_APPROVAL,
             G.CONTRAST_FILE, G.INSPECTION_FILE, G.FREEZE_FILE, "bra/unavailable_inputs.json", "bra/split-audit.json")
    return {name: G.sha256(root / name) for name in files if (root / name).is_file()}


def _atomic_json(path: Path, data: dict) -> None:
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode="w", encoding="utf8") as f:
        tmp = Path(f.name)
        try:
            json.dump(data, f, indent=1)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
            f.close()
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)


@contextmanager
def _project_lock(root: Path, name: str = "bra/.registry.lock", wait: float | None = None):
    # Keep the inode stable across cooperating writers and release on process exit.
    # Registry calls wait for the lock (BRA_LOCK_WAIT seconds); runs never take it.
    wait = float(os.environ.get("BRA_LOCK_WAIT", "600")) if wait is None else wait
    deadline = time.time() + wait
    with (root / name).open("a+b") as lock:
        while True:
            try:
                if os.name == "nt":
                    import msvcrt
                    lock.seek(0)
                    msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError as exc:
                if time.time() >= deadline:
                    sys.exit(f"bra_registry: cannot lock project for exclusive access ({exc}). Check active jobs.")
                time.sleep(0.2)
        yield


def _alive(rec: dict) -> bool:
    """A receipt still marked running counts only while its process lives on this host."""
    here = os.uname().nodename if hasattr(os, "uname") else ""
    if rec.get("host") != here:            # another machine: assume it still runs
        return True
    try:
        os.kill(int(rec["pid"]), 0)
    except (KeyError, TypeError, ValueError, ProcessLookupError):
        return False
    except PermissionError:
        return True
    return True


def _concurrent_runs(root: Path, rid: str, start: float, end: float) -> list[str]:
    """Ids of other runs whose time window overlapped [start, end]."""
    out = []
    for r in G.load_receipts(root):
        if r.get("id") == rid:
            continue
        try:
            s = dt.datetime.strptime(str(r["start_utc"]), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc).timestamp()
            e = end if r.get("status") == "running" else \
                dt.datetime.strptime(str(r["end_utc"]), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc).timestamp()
        except (KeyError, ValueError):
            continue
        if r.get("status") == "running" and not _alive(r):
            continue
        if s <= end + 1 and e >= start - 1:
            out.append(str(r["id"]))
    return sorted(out)


def preflight(cmd: str, args: list[str], root: Path) -> None:
    results = _results_in(cmd, args, root)
    design = check_scripts(root, list(dict.fromkeys(item[0] for item in results)), "results must come from")
    if G.needs_contrast(design):
        ct = G.check_contrast(root)
        if ct.hard:
            sys.exit("bra_registry: refused, the post-QC contrast check has not passed "
                     f"(test_level {design.get('test_level')}):\n  " + "\n  ".join(ct.hard))
    bad = []
    context = _context(root)
    # check_scripts already recomputes hashes of existing intake files. Also check missing
    # files (intake ordinarily warns), receipt coverage and the archived execution log.
    expected = {rf["path"]: rf["sha256"] for d in G.load(root, "bra/intake.json")["datasets"]
                for rf in d.get("raw_files") or []}
    if any(not (root / p).is_file() for p in expected):
        bad.append("missing raw input. Reconnect storage and verify the intake before registration.")
    found = {}
    for s, source, key, value in results:
        if (s, source) not in found:
            # any clean run of the current script that wrote this file, unchanged since (BRA-L006)
            found[(s, source)] = G.receipt_for_output(root, s, source)
        receipt, problem = found[(s, source)]
        if receipt is None:
            bad.append(problem)
            continue
        if receipt.get("context_sha256") != context:
            bad.append(f"{s}: missing or changed run context. Review approvals and rerun before registration.")
        logged = {item.get("path"): item.get("sha256") for item in receipt.get("inputs") or []}
        if logged != expected:
            bad.append(f"{s}: receipt does not match intake files")
        log = root / str(receipt.get("log") or "")
        if not log.is_file() or G.sha256(log) != receipt.get("log_sha256"):
            bad.append(f"{s}: run log missing or changed")
        src = G.script_rel(root, source) if source else ""
        if src and src.split("/")[0] not in G.OUTPUT_DIRS:
            bad.append(f"{src} was not written by a successful run of {s}: a result's source file must be a run "
                       f"output under {' or '.join(d + '/' for d in G.OUTPUT_DIRS)}")
        elif src:
            state = bra_claims.match(root / src, key, value)
            if state == "manual":
                print(f"bra_registry: {src} requires manual value verification", file=sys.stderr)
            elif state != "matched":
                bad.append(f"{src} key {key}: source value {state}")
    if bad:
        sys.exit("bra_registry: refused, a result needs a successful run receipt:\n  " + "\n  ".join(dict.fromkeys(bad)))


# ----------------------------------------------------------------------------------------------- run
def _utc(t: float) -> str:
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _interpreter(script: Path) -> tuple[str, str]:
    ext = script.suffix.lower()
    if ext == ".py":
        exe = os.environ.get("BRA_PYTHON") or (str(DATA_PY) if DATA_PY.is_file() else sys.executable)
        return exe, "python"
    if ext == ".r":
        exe = os.environ.get("BRA_RSCRIPT") or shutil.which("Rscript")
        if not exe:
            sys.exit("bra_registry: Rscript was not found on PATH (set BRA_RSCRIPT)")
        return exe, "R"
    sys.exit(f"bra_registry: run takes a .py or .R script; {script.name} is neither. Receipts cover scripts only")


def _versions(exe: str, lang: str, script: Path) -> tuple[str, dict]:
    """Interpreter version and the versions of the packages the script imports (a plain scan of its text)."""
    text = script.read_text(encoding="utf-8", errors="replace")
    try:
        if lang == "python":
            names = sorted(set(PY_IMPORT.findall(text)))
            r = subprocess.run([exe, "-c", PY_PROBE, *names], capture_output=True, text=True, timeout=60)
            doc = json.loads(r.stdout)
            return doc["version"], dict(sorted(doc["packages"].items()))
        names = sorted({a or b for a, b in R_IMPORT.findall(text)} - {"", "base", "utils", "stats", "methods"})
        r = subprocess.run([exe, "-e", R_PROBE, *names], capture_output=True, text=True, timeout=60)
        lines = [ln.split() for ln in r.stdout.splitlines() if ln.strip()]
        return " ".join(lines[0]) if lines else "unknown", {ln[0]: ln[1] for ln in lines[1:] if len(ln) == 2}
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        return "unknown", {}


def _snapshot(root: Path) -> dict:
    snap = {}
    for d in G.OUTPUT_DIRS:
        for p in (root / d).rglob("*") if (root / d).is_dir() else []:
            if p.is_file() and p.relative_to(root).as_posix() != REL:
                st = p.stat()
                snap[p.relative_to(root).as_posix()] = (st.st_size, st.st_mtime_ns)
    return snap


def _input_hashes(root: Path) -> list[dict]:
    """SHA-256 of the raw files named in the intake; a stored hash is reused while size and mtime are unchanged."""
    cache = G.load(root, HASH_CACHE) or {}
    out = []
    for d in (G.load(root, "bra/intake.json") or {}).get("datasets") or []:
        for rf in d.get("raw_files") or []:
            rel = str(rf.get("path") or "")
            p = Path(rel) if Path(rel).is_absolute() else root / rel
            if not rel or not p.is_file():
                out.append({"path": rel, "missing": True})
                continue
            st = p.stat()
            c = cache.get(rel) or {}
            # The live file was checked against intake in check_scripts. Never trust a
            # cached value that disagrees with the approved digest or file identity.
            identity = {"size": st.st_size, "mtime_ns": st.st_mtime_ns, "ctime_ns": st.st_ctime_ns,
                        "device": st.st_dev, "inode": st.st_ino}
            reused = c == {"sha256": rf.get("sha256"), **identity}
            digest = c["sha256"] if reused else G.sha256(p)
            cache[rel] = {"sha256": digest, **identity}
            out.append({"path": rel, "sha256": digest, "size": st.st_size, "hash_reused": reused,
                        "matches_intake": digest == rf.get("sha256")})
    with _project_lock(root, "bra/.hash-cache.lock"):
        merged = G.load(root, HASH_CACHE) or {}
        merged.update(cache)
        _atomic_json(root / HASH_CACHE, merged)
    return out


def _pump(src, dst, log, lock) -> None:
    for chunk in iter(lambda: src.readline(), b""):
        dst.write(chunk)
        dst.flush()
        with lock:
            log.write(chunk)


def cmd_run(root: Path, rest: list[str]) -> int:
    if not rest or rest[0].startswith("-"):
        sys.exit("bra_registry: usage: bra_registry.py --root <project> run scripts/<script> [-- <arguments>]")
    script, extra = rest[0], rest[1:]
    extra = extra[1:] if extra[:1] == ["--"] else extra
    rel = G.script_rel(root, script)
    context = _context(root)
    check_scripts(root, [rel], "a run takes only", strict_freeze=False)
    sp = root / rel
    exe, lang = _interpreter(sp)
    (root / G.RUNS_DIR).mkdir(parents=True, exist_ok=True)
    version, packages = _versions(exe, lang, sp)
    inputs = _input_hashes(root)
    if any(not item.get("matches_intake") for item in inputs):
        sys.exit("bra_registry: refused, missing or changed raw input. Check mounted files and intake hashes.")
    script_hash = G.sha256(sp)
    before = _snapshot(root)
    start = time.time()
    rid = f"{sp.stem}-{dt.datetime.fromtimestamp(start, dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
    base, n = rid, 1
    while True:                                                    # two runs of one script in the same second
        try:
            # Reserve the id outside the receipt glob, so a reader never sees an empty receipt.
            (root / G.RUNS_DIR / ".ids").mkdir(exist_ok=True)
            os.close(os.open(root / G.RUNS_DIR / ".ids" / rid, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            if (root / G.RUNS_DIR / f"{rid}.json").exists():
                raise FileExistsError(rid)
            break
        except FileExistsError:
            n += 1
            rid = f"{base}-{n}"
    argv = [exe, str(sp), *extra]
    log_rel = f"{G.RUNS_DIR}/{rid}.log"
    if _context(root) != context:
        sys.exit("bra_registry: refused, project records changed during preflight")
    target = root / G.RUNS_DIR / f"{rid}.json"
    _atomic_json(target, {"id": rid, "script": rel, "script_sha256": script_hash,
                          "start_utc": _utc(start), "end_utc": _utc(start), "status": "running",
                          "exit_status": None, "context_sha256": context, "log": log_rel,
                          "pid": os.getpid(), "host": os.uname().nodename if hasattr(os, "uname") else ""})
    status: int | None = None
    try:
        with open(root / log_rel, "wb") as log:
            proc = subprocess.Popen(argv, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            lock = threading.Lock()
            pumps = [threading.Thread(target=_pump, args=(proc.stdout, sys.stdout.buffer, log, lock)),
                     threading.Thread(target=_pump, args=(proc.stderr, sys.stderr.buffer, log, lock))]
            for t in pumps:
                t.start()
            try:
                status = proc.wait()
            except KeyboardInterrupt:
                proc.kill()
                proc.wait()
                status = 130
            for t in pumps:
                t.join()
    except OSError as exc:
        print(f"bra_registry: could not launch or record script: {exc}", file=sys.stderr)
        status = 126
    finally:
        if status == 0 and (_context(root) != context or not sp.is_file() or G.sha256(sp) != script_hash):
            print("bra_registry: script or project records changed during execution", file=sys.stderr)
            status = 125
        end = time.time()
        after = _snapshot(root)
        outputs = [{"path": p, "sha256": G.sha256(root / p), "size": sz, "mtime_ns": mt}
                   for p, (sz, mt) in sorted(after.items()) if before.get(p) != (sz, mt)]
        receipt = {"id": rid, "script": rel, "script_sha256": script_hash, "command": shlex.join(argv), "argv": argv,
                   "cwd": str(root), "start_utc": _utc(start), "end_utc": _utc(end),
                   "wall_seconds": round(end - start, 3), "exit_status": status,
                   "status": "success" if status == 0 else "failed",
                   "interpreter": {"path": exe, "version": version}, "packages": packages,
                   "context_sha256": context,
                   "log_sha256": G.sha256(root / log_rel) if (root / log_rel).is_file() else None,
                   "inputs": inputs, "outputs": outputs, "log": log_rel,
                   "concurrent_runs": _concurrent_runs(root, rid, start, end)}
        if receipt["concurrent_runs"]:
            receipt["outputs_note"] = ("Other runs overlapped this run. The output list shows directory changes and "
                                       "may hold files those runs wrote.")
        _atomic_json(target, receipt)
    print(f"bra_registry: run {'succeeded' if status == 0 else f'FAILED (exit {status})'}; receipt "
          f"{G.RUNS_DIR}/{rid}.json; {len(outputs)} output file(s) under {' or '.join(G.OUTPUT_DIRS)}", file=sys.stderr)
    return status if status is not None else 1


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[0] == "run":               # no --root: find the project from the script or here
        found = G.find_root(Path(argv[1]).expanduser().resolve().parent) or G.find_root(Path.cwd())
        if found is None:
            sys.exit(f"bra_registry: no BRA project found from {argv[1]}; pass --root <project>")
        argv = ["--root", str(found), *argv]
    if len(argv) < 3 or argv[0] != "--root":
        print(__doc__)
        return 2
    root = Path(argv[1]).expanduser().resolve()
    if not (root / "bra" / "project.json").is_file():
        sys.exit(f"bra_registry: {root} is not a BRA project (no bra/project.json)")
    cmd, rest = argv[2], argv[3:]
    if cmd == "run":                                      # runs go in parallel; registry calls wait in turn
        return _dispatch(root, cmd, rest)
    with _project_lock(root):
        return _dispatch(root, cmd, rest)


def _dispatch(root: Path, cmd: str, rest: list[str]) -> int:
    if cmd == "run":
        return cmd_run(root, rest)
    options = ("--registry", "--script", "--value", "--source-file", "--source-key", "--from")
    for arg in rest:
        name = arg.split("=", 1)[0]
        if name.startswith("--") and "--registry".startswith(name):
            sys.exit("bra_registry: do not pass --registry; BRA always writes " + REL)
        if name.startswith("--") and name not in options and any(opt.startswith(name) for opt in options):
            sys.exit("bra_registry: spell out option " + name)
    if cmd == "upsert-batch":
        src = _arg(rest, "--from")
        if not src or not (root / src).is_file():
            sys.exit("bra_registry: --from needs a batch file")
        with tempfile.TemporaryDirectory(dir=root / "bra") as temp:
            batch = Path(temp) / "entries.json"
            shutil.copyfile(root / src, batch)
            args = list(rest)
            if "--from" in args:
                args[args.index("--from") + 1] = str(batch)
            else:
                args[args.index("--from=" + src)] = "--from=" + str(batch)
            if "--atomic" not in args:
                args.append("--atomic")
            return _forward(root, cmd, args)
    return _forward(root, cmd, rest)


def _forward(root: Path, cmd: str, rest: list[str]) -> int:
    if cmd in WRITE_CMDS:
        preflight(cmd, rest, root)
    if cmd == "init":
        rest = rest + ["--project", json.loads((root / "bra/project.json").read_text())["name"]] \
            if "--project" not in rest else rest
    (root / "Reports").mkdir(exist_ok=True)
    full = [sys.executable, str(cra_registry_tool()), cmd, "--registry", str(root / REL), *rest]
    return subprocess.call(full, cwd=root)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
