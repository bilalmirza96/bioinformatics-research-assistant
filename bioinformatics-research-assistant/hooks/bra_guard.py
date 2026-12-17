#!/usr/bin/env python3
"""bra_guard.py - PreToolUse guard for BRA projects. Standard library only; exit 0 allows, exit 2 denies.

  python3 -S bra_guard.py bash    (Bash)
  python3 -S bra_guard.py write   (Write, Edit, MultiEdit, NotebookEdit)

Inside a BRA project (an ancestor of the working directory or of a path in the call holds bra/project.json):

  G1  running a script under scripts/ (python, Rscript, bash, jupyter, papermill, quarto, ...) or a pipeline
      (nextflow, snakemake) is allowed only when `bra_gate.py status` passes: intake, question and design pass
      and the author's approvals of the question and of the design still match their files;
  G2  every scripts/ file the command runs must pass `bra_gate.py lint`;
  G3  bra/approvals/ is written only by `bra_gate.py approve`, and only with a --quote that appears in a message
      the user typed in this session (read from the hook's transcript);
  G4  a file tool may not write into bra/approvals/.

Deliberately not guarded: inline code (python -c, heredocs) and notebooks run interactively. Those are needed
for intake (reading GEO metadata, an h5ad's obs) before a design exists. They cannot produce a registered
result: bra_registry.py and the report gate accept only numbers from lint-clean scripts under scripts/.

Outside BRA projects the guard allows everything. If the guard itself fails inside a project it denies.
Lesson from CRA: its halt guard grew to 3,400 lines chasing every bypass. BRA keeps the guard small and puts
the real backstop at the registry and report, where a number either traces to a linted script or is refused.
"""
from __future__ import annotations

import json
import re
import shlex
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / "tools"
sys.path.insert(0, str(TOOLS))

RUNNERS = {"python", "python3", "rscript", "r", "bash", "sh", "zsh", "jupyter", "papermill", "quarto", "uv",
           "conda", "mamba", "micromamba", "pixi", "ipython", "time", "nohup", "env", "caffeinate", "Rscript"}
PIPELINES = re.compile(r"(^|[\s;&|(])(nextflow|snakemake|nf-core|cromwell|miniwdl)\b")
SCRIPT_EXT = (".py", ".r", ".ipynb", ".sh", ".qmd", ".rmd")


def deny(msg: str) -> int:
    sys.stderr.write("BRA guard: " + msg.strip() + "\n")
    return 2


def payload() -> dict:
    try:
        d = json.loads(sys.stdin.read() or "{}")
        return d if isinstance(d, dict) else {}
    except json.JSONDecodeError:
        return {}


def user_texts(transcript: str) -> list[str]:
    out = []
    try:
        with open(transcript, encoding="utf-8") as f:
            for line in f:
                try:
                    e = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if e.get("type") != "user":
                    continue
                c = (e.get("message") or {}).get("content")
                if isinstance(c, str):
                    out.append(c)
                elif isinstance(c, list):
                    out += [b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text"]
    except OSError:
        return []
    return out


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def bash(p: dict) -> int:
    import bra_gate as G

    ti = p.get("tool_input") or {}
    cmd = str(ti.get("command") or "")
    cwd = Path(p.get("cwd") or ".")
    try:
        toks = shlex.split(cmd, comments=False, posix=True)
    except ValueError:
        toks = cmd.split()
    cands = [cwd] + [Path(t).expanduser() if Path(t).expanduser().is_absolute() else cwd / t
                     for t in toks if "/" in t or t.endswith(SCRIPT_EXT)]
    root = next((r for r in (G.find_root(c) for c in cands if c.exists()) if r), None)
    if root is None:
        return 0

    # G3: approvals
    if "bra/approvals" in cmd or "bra_gate.py approve" in cmd or ("bra_gate" in cmd and " approve" in cmd):
        if not re.search(r"bra_gate\.py\s+approve\b", cmd):
            return deny("bra/approvals/ is written only by `bra_gate.py approve`.")
        if "--quote" not in toks:
            return deny("approve needs --quote with the author's words.")
        quote = toks[toks.index("--quote") + 1] if toks.index("--quote") + 1 < len(toks) else ""
        texts = [norm(t) for t in user_texts(str(p.get("transcript_path") or ""))]
        if not quote or not any(norm(quote) in t for t in texts):
            return deny("the --quote is not in any message the user typed in this session. Only the author "
                        "approves a question or a design: show them the files, ask, and copy their words "
                        "exactly.")
        return 0

    # find scripts/ files the command runs
    scripts_dir = (root / "scripts").resolve()
    runs = []
    low = [t.lower() for t in toks]
    has_runner = any(Path(t).name in RUNNERS or Path(t).name.startswith("python") for t in low) \
        or any(t.startswith("./") for t in toks)
    for t in toks:
        if not t.lower().endswith(SCRIPT_EXT):
            continue
        fp = (Path(t).expanduser() if Path(t).expanduser().is_absolute() else cwd / t).resolve()
        if scripts_dir in fp.parents and fp.is_file():
            runs.append(fp)
    pipeline = bool(PIPELINES.search(cmd))
    if not ((runs and has_runner) or pipeline):
        return 0

    # G1: approved design
    st = G.check_status(root)
    if st.hard:
        return deny("analysis scripts run only after intake, question and design pass and the author approves "
                    "the question and the design.\n  "
                    + "\n  ".join(st.hard) + "\nNext: fix bra/intake.json, bra/question.json and bra/design.json "
                    "(bra_gate.py status), then ask the author to approve.")

    # G2: lint
    design = G.load(root, "bra/design.json")
    bad = []
    for fp in runs:
        bad += G.lint_file(fp, design).hard
    if bad:
        return deny("the script fails the BRA rigor lint:\n  " + "\n  ".join(bad)
                    + "\nFix the script (or add '# bra-lint: allow Sx <reason>' where the rule truly does not apply).")
    return 0


def write(p: dict) -> int:
    import bra_gate as G

    ti = p.get("tool_input") or {}
    fp = ti.get("file_path") or ti.get("notebook_path")
    if not fp:
        return 0
    path = Path(fp).expanduser()
    root = G.find_root(path.parent if path.parent.exists() else Path(p.get("cwd") or "."))
    if root is None:
        return 0
    try:
        rel = path.resolve().relative_to(root)
    except ValueError:
        return 0
    if rel.parts[:2] == ("bra", "approvals"):
        return deny("bra/approvals/ is written only by `bra_gate.py approve` with the author's quoted words.")
    return 0


def project_root(start: Path) -> Path | None:
    """bra_gate.find_root without importing bra_gate: the nearest ancestor holding bra/project.json."""
    try:
        d = start.expanduser().resolve()
    except (OSError, RuntimeError):
        return None
    if d.is_file():
        d = d.parent
    for d in (d, *d.parents):
        if (d / "bra" / "project.json").is_file():
            return d
    return None


def inside_project(p: dict) -> bool:
    ti = p.get("tool_input") or {}
    cwd = Path(p.get("cwd") or ".")
    cands = [cwd]
    fp = ti.get("file_path") or ti.get("notebook_path")
    if fp:
        cands.append(Path(fp))
    for tok in str(ti.get("command") or "").split():
        tok = tok.strip("'\"")
        if "/" in tok:
            path = Path(tok).expanduser()
            cands.append(path if path.is_absolute() else cwd / path)
    return any(project_root(c) for c in cands)


def main() -> int:
    event = sys.argv[1] if len(sys.argv) > 1 else ""
    p = payload()
    try:
        return bash(p) if event == "bash" else write(p) if event == "write" else 0
    except Exception as exc:  # noqa: BLE001 - fail closed inside a project, open elsewhere
        # Decide "inside a project" without bra_gate: if bra_gate itself is broken (a half-merged checkout),
        # importing it here would fail too and lock every tool in every folder (found 2026-12-17).
        if inside_project(p):
            return deny(f"guard error ({type(exc).__name__}: {exc}); denied inside a BRA project. Report this.")
        sys.stderr.write(f"BRA guard warning: {type(exc).__name__}: {exc}\n")
        return 0


if __name__ == "__main__":
    sys.exit(main())
