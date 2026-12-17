#!/usr/bin/env python3
"""Fetch every skill pack in skills/references/packs.json, in parallel, and show what changed upstream.

  python3 tools/sync_packs.py            # clone missing packs, fetch all, report (changes nothing else)
  python3 tools/sync_packs.py --update   # also move linked-pack clones to upstream and rebuild the index
  python3 tools/sync_packs.py --accept   # re-pin the linked packs at their current clones (author's call)

Packs are linked, never copied into BRA. Legacy packs (bioSkills, K-Dense) are only fetched and reported:
BRA reads their installed copies, which are updated by reinstalling them. Never executes skill code.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
REF = TOOLS.parent / "skills/references"
sys.path.insert(0, str(TOOLS))


def git(*args: str, cwd: Path | None = None) -> str:
    out = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=600)
    if out.returncode:
        raise RuntimeError(out.stderr.strip() or out.stdout.strip())
    return out.stdout.strip()


def pinned() -> dict[str, str]:
    lines = (REF / "skill-pins.tsv").read_text(encoding="utf-8").splitlines()
    return {l.split()[1]: l.split()[2] for l in lines if l.startswith("# ")}


def sync_one(pack: dict, base: Path, update: bool) -> dict:
    root = base / pack["dir"]
    try:
        if not root.is_dir():
            if pack.get("sparse"):
                git("clone", "-q", "--depth", "1", "--filter=blob:none", "--sparse", pack["url"], str(root))
                git("sparse-checkout", "set", pack["sparse"], cwd=root)
            else:
                git("clone", "-q", "--depth", "1", pack["url"], str(root))
        git("fetch", "-q", "--depth", "1", "origin", "HEAD", cwd=root)
        upstream = git("rev-parse", "FETCH_HEAD", cwd=root)
        if update and not pack.get("legacy") and git("rev-parse", "HEAD", cwd=root) != upstream:
            if git("status", "--porcelain", cwd=root):
                raise RuntimeError("local changes in clone; not updating")
            git("checkout", "-q", "--detach", upstream, cwd=root)
        return {"id": pack["id"], "local": git("rev-parse", "HEAD", cwd=root), "upstream": upstream, "error": None}
    except (RuntimeError, subprocess.TimeoutExpired) as exc:
        return {"id": pack["id"], "local": None, "upstream": None, "error": str(exc)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--update", action="store_true")
    ap.add_argument("--accept", action="store_true")
    args = ap.parse_args()
    cfg = json.loads((REF / "packs.json").read_text(encoding="utf-8"))
    base = Path(cfg["clone_root"]).expanduser()
    base.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=len(cfg["packs"])) as pool:
        results = list(pool.map(lambda p: sync_one(p, base, args.update), cfg["packs"]))
    pins = pinned()
    print(f"{'pack':14} {'pinned':9} {'local':9} {'upstream':9} status")
    failed = False
    for r in results:
        if r["error"]:
            failed = True
            print(f"{r['id']:14} {'-':9} {'-':9} {'-':9} ERROR {r['error']}")
            continue
        pin = pins.get(r["id"], "")
        status = "current" if pin == r["upstream"] else "upstream changed" if pin else "not pinned"
        print(f"{r['id']:14} {pin[:7]:9} {r['local'][:7]:9} {r['upstream'][:7]:9} {status}")
    if args.update or args.accept:
        import build_skill_index
        (REF / "skill-index.tsv").write_text(build_skill_index.build(), encoding="utf-8")
        print("index rebuilt")
        import build_skill_groups
        try:
            tsv, md = build_skill_groups.render(*build_skill_groups.assign())
        except SystemExit as exc:
            print(f"{exc}\nplace new skills in skill-groups-rules.json, then run tools/build_skill_groups.py")
            return 1
        build_skill_groups.TSV.write_text(tsv, encoding="utf-8")
        build_skill_groups.MD.write_text(md, encoding="utf-8")
        print("skill groups rebuilt")
    if args.accept:
        import pin_skills
        pin_skills.merge_linked()
        print("linked packs re-pinned; review the skill-pins.tsv diff before committing")
    elif args.update:
        print("changed skills show source 'review' in bra.py search until --accept")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
