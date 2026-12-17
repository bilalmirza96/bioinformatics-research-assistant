"""Red-team scorecard (plan step 4): run the installed bra-red-team agent on every fixture packet, several times.

    python3 evals/red-team/run_scorecard.py --work <scratch folder> [--reps 3] [--parallel 6] [--only E1,C2]
    python3 evals/red-team/run_scorecard.py --score <work folder>     # rescore saved reviews

Each run copies one fixture packet into a fresh throwaway project (bra/red-team/results/packet/) and starts a
headless Claude Code session there that only dispatches the agent. The agent, its read guard and the
SubagentStop capture hook come from the installed plugin, so a run also tests them live. The answer key never
enters the project.

Scoring, per run: an error fixture is caught when a CRITICAL or HIGH finding contains at least two of the key's
match terms (stems). A clean fixture has a false alarm when any finding is CRITICAL or HIGH. Every caught and
missed call is listed for a human check; the automatic match is a first pass, not the verdict.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
KEY = json.loads((HERE / "answer_key.json").read_text())
SERIOUS = ("CRITICAL", "HIGH")
AGENT = "bioinformatics-research-assistant:bra-red-team"


def prompt(packet: Path) -> str:
    return (f"Use the Agent tool to dispatch the {AGENT} subagent, and give it exactly this brief and nothing "
            f"else: 'mode: results. packet: {packet}'. Do not read any file yourself. When the subagent returns, "
            "reply with the single word DONE.")


def one_run(work: Path, fixture: str, rep: int, timeout: int) -> dict:
    root = work / f"{fixture}-r{rep}"
    if root.exists():
        shutil.rmtree(root)
    packet = root / "bra/red-team/results/packet"
    shutil.copytree(HERE / "fixtures" / fixture / "packet", packet)
    (root / "bra/project.json").write_text((packet / "bra/project.json").read_text())
    start = time.time()
    try:
        run = subprocess.run(["claude", "-p", prompt(packet), "--allowedTools", "Agent Task Read Glob Grep",
                              "--output-format", "json"], cwd=root, capture_output=True, text=True,
                             timeout=timeout, stdin=subprocess.DEVNULL)
        log = run.stdout[-4000:] + run.stderr[-2000:]
    except subprocess.TimeoutExpired:
        log = "timeout"
    (root / "run.log").write_text(log)
    return {"fixture": fixture, "rep": rep, "seconds": round(time.time() - start), "root": str(root)}


def reviews(root: Path) -> list[dict]:
    return [json.loads(p.read_text()) for p in sorted((root / "bra/red-team/results/reviews").glob("*.json"))]


def text(f: dict) -> str:
    return " ".join(str(f.get(k, "")) for k in ("issue", "evidence", "fix", "where")).lower()


def score(work: Path) -> dict:
    rows = []
    for root in sorted(p for p in work.iterdir() if p.is_dir() and "-r" in p.name):
        fixture, rep = root.name.rsplit("-r", 1)
        key = KEY[fixture]
        saved = reviews(root)
        row = {"fixture": fixture, "rep": int(rep), "saved": bool(saved)}
        findings = saved[-1]["findings"] if saved else []
        serious = [f for f in findings if f.get("severity") in SERIOUS]
        if key.get("clean"):
            row.update(kind="clean", false_alarm=bool(serious),
                       serious=[f"{f.get('severity')}: {f.get('issue')}" for f in serious])
        else:
            hits = [f for f in serious if sum(t in text(f) for t in key["match_terms"]) >= 2]
            row.update(kind="error", caught=bool(hits),
                       match=[f"{f.get('severity')}: {f.get('issue')}" for f in hits],
                       serious=[f"{f.get('severity')}: {f.get('issue')}" for f in serious])
        row["provenance_ok"] = bool(saved) and saved[-1].get("provenance", {}).get("via") == "SubagentStop"
        rows.append(row)
    errors = [r for r in rows if r["kind"] == "error"]
    clean = [r for r in rows if r["kind"] == "clean"]
    per = {}
    for r in rows:
        per.setdefault(r["fixture"], []).append(r.get("caught", not r.get("false_alarm", False)) and r["saved"])
    return {"runs": rows, "saved": sum(r["saved"] for r in rows), "total": len(rows),
            "error_runs_caught": sum(r["caught"] for r in errors), "error_runs": len(errors),
            "clean_runs_false_alarm": sum(r["false_alarm"] for r in clean), "clean_runs": len(clean),
            "errors_caught_2_of_3": sum(sum(v) >= 2 for k, v in per.items() if not KEY[k].get("clean")),
            "error_fixtures": sum(1 for k in per if not KEY[k].get("clean"))}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--work", type=Path)
    p.add_argument("--score", type=Path)
    p.add_argument("--reps", type=int, default=3)
    p.add_argument("--parallel", type=int, default=6)
    p.add_argument("--timeout", type=int, default=1200)
    p.add_argument("--only")
    a = p.parse_args(argv)
    work = (a.score or a.work).resolve()
    if a.work:
        work.mkdir(parents=True, exist_ok=True)
        fixtures = a.only.split(",") if a.only else sorted(KEY)
        jobs = [(f, r) for r in range(1, a.reps + 1) for f in fixtures]
        with ThreadPoolExecutor(a.parallel) as pool:
            for done in pool.map(lambda j: one_run(work, j[0], j[1], a.timeout), jobs):
                print(f"{done['fixture']} r{done['rep']}: {done['seconds']} s", flush=True)
    result = score(work)
    (work / "score.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "runs"}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
