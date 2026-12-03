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

Before writing, every result's --script must exist under scripts/ and pass `bra_gate.py lint`, and the question
and design must be approved: a number from an unlinted or unapproved run never enters the registry. When the
design tests at patient level (test_level pseudobulk, mixed_model or patient), bra/contrast.json must exist and
hold no hard finding (`bra_gate.py contrast`, run after QC): a contrast that did not survive QC yields no result.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bra_gate as G  # noqa: E402

REL = "Reports/OMICS_RESULTS_REGISTRY.json"
WRITE_CMDS = {"upsert", "upsert-batch"}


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


def _scripts_in(cmd: str, args: list[str], root: Path) -> list[str]:
    if cmd == "upsert":
        return [args[args.index("--script") + 1]] if "--script" in args else [""]
    src = args[args.index("--from") + 1] if "--from" in args else ""
    p = Path(src) if Path(src).is_absolute() else root / src
    try:
        payloads = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        sys.exit(f"bra_registry: cannot read {src}: {exc}")
    return [str(x.get("script") or "") for x in payloads if (x.get("op") or "upsert") == "upsert"]


def preflight(cmd: str, args: list[str], root: Path) -> None:
    st = G.check_status(root)
    if st.hard:
        sys.exit("bra_registry: refused, the project is not approved:\n  " + "\n  ".join(st.hard))
    design = G.load(root, "bra/design.json")
    bad = []
    for s in _scripts_in(cmd, args, root):
        sp = (root / s).resolve()
        if not s or not sp.is_file() or (root / "scripts").resolve() not in sp.parents:
            bad.append(f"script '{s}' must be a file under scripts/")
            continue
        bad += G.lint_file(sp, design).hard
    if bad:
        sys.exit("bra_registry: refused, results must come from lint-clean scripts under scripts/:\n  "
                 + "\n  ".join(bad))
    if G.needs_contrast(design):
        ct = G.check_contrast(root)
        if ct.hard:
            sys.exit("bra_registry: refused, the post-QC contrast check has not passed "
                     f"(test_level {design.get('test_level')}):\n  " + "\n  ".join(ct.hard))


def main(argv: list[str]) -> int:
    if len(argv) < 3 or argv[0] != "--root":
        print(__doc__)
        return 2
    root = Path(argv[1]).expanduser().resolve()
    if not (root / "bra" / "project.json").is_file():
        sys.exit(f"bra_registry: {root} is not a BRA project (no bra/project.json)")
    cmd, rest = argv[2], argv[3:]
    if "--registry" in rest:
        sys.exit("bra_registry: do not pass --registry; BRA always writes " + REL)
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
