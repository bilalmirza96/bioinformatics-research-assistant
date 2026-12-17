#!/usr/bin/env python3
"""Check that every BRA commit since the rule started names the agent and model that made it.

Rule (author directive 2026-12-17, CLAUDE.md section 4): each commit message ends with
  Agent: <tool>   e.g. Claude Code, Codex CLI, Gemini (Antigravity), human
  Model: <model>  as the tool reports it; "unrecorded" with a reason only when the host forbids it
  python3 tools/check_agent_trailers.py   # exit 1 if a commit since START lacks either trailer
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

START = "2026-12-17T15:00:00Z"  # commits before this predate the rule
REPO = Path(__file__).resolve().parents[2]


def trailers(text: str) -> dict[str, str]:
    lines = text.rstrip().splitlines()
    block = []
    for line in reversed(lines):
        if not line.strip():
            break
        block.append(line)
    out = {}
    for line in block:
        m = re.match(r"^([A-Za-z-]+):\s*(.*\S)\s*$", line)
        if m:
            out[m.group(1).lower()] = m.group(2)
    return out


def problems(text: str) -> list[str]:
    body = "\n".join(l for l in text.splitlines() if not l.startswith("#"))
    t = trailers(body)
    found = []
    if not t.get("agent"):
        found.append("missing 'Agent:' trailer")
    model = t.get("model", "")
    if not model:
        found.append("missing 'Model:' trailer")
    elif model.lower().startswith("unrecorded") and len(model.split()) < 2:
        found.append("'Model: unrecorded' needs a reason")
    return found


def main() -> int:
    log = subprocess.run(["git", "-C", str(REPO), "log", f"--since={START}", "--format=%h%x00%B%x1e"],
                         capture_output=True, text=True, check=True).stdout
    bad = []
    for entry in filter(str.strip, log.split("\x1e")):
        sha, _, msg = entry.strip().partition("\x00")
        found = problems(msg)
        if found:
            bad.append(f"{sha}: {'; '.join(found)}")
    print("\n".join(bad) if bad else f"agent trailers present on every commit since {START}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
