"""Local independent review ledger. Actor labels are self-declared, not authenticated.
Retain the returned head separately to detect history replacement or truncation.
A signoff covers only the listed files and result lineage. It never grants approval.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

import bra_gate as gate
import bra_registry as registry


def require(ok, message):
    if not ok:
        raise ValueError(message)


def label(s):
    require(isinstance(s, str) and re.fullmatch(r"[a-z0-9][a-z0-9_.-]{0,79}", s.lower(), re.ASCII),
            "use short ASCII identifiers")
    return s.lower()


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, allow_nan=False).encode()).hexdigest()


def local(root, name):
    p = root / name
    require(p.resolve().is_relative_to(root) and p == p.resolve(), f"unsafe path {name}")
    return p


def snapshot(root, files, claims):
    """Always hash bytes, even when size and modification time match a receipt."""
    hashes = {}
    lineage = {}

    def add(name):
        require(not Path(name).is_absolute(), "use project-relative paths")
        path = local(root, name)
        require(path.is_file(), f"missing file {name}")
        if name not in hashes:
            hashes[name] = gate.sha256(path)
        return path

    for name in files:
        add(name)
    if claims:
        results = json.loads(add(gate.REGISTRY).read_text(encoding="utf-8"))["results"]
        runs = local(root, gate.RUNS_DIR)
        for path in runs.glob("*.json"):
            if path.name == "input_hashes.json":
                continue
            row = json.loads(local(root, path).read_text(encoding="utf-8"))
            require(row["id"] == path.stem and row["script"] and row["end_utc"]
                    and row.get("status") != "running", "invalid or incomplete receipt")
        receipts = {}
        for r in gate.load_receipts(root):
            receipts[r["script"]] = r
        for key in claims:
            cur = results[key]["current"]
            require(cur.get("status") != "retired" and cur.get("value") is not None, f"inactive result {key}")
            script = cur["script"]
            require(add(script).is_relative_to(root / "scripts"), "unexpected script path")
            receipt = receipts[script]
            require(receipt["exit_status"] == 0 and receipt["script_sha256"] == hashes[script],
                    f"failed or outdated run for {key}")
            if "context_sha256" in receipt:
                require(receipt["context_sha256"] == registry._context(root), "changed run context")
            if "log_sha256" in receipt:
                add(receipt["log"])
                require(hashes[receipt["log"]] == receipt["log_sha256"], "changed log")
            outputs = {}
            for out in receipt["outputs"]:
                name = out["path"]
                require(add(name).relative_to(root).parts[0] in gate.OUTPUT_DIRS, "unexpected output path")
                require(hashes[name] == out["sha256"], f"changed run output {name}")
                outputs[name] = hashes[name]
            source = cur["source_file"]
            require(source in outputs, f"source not in latest run for {key}")
            lineage[key] = dict(script=script, source=source, receipt=receipt["id"],
                                receipt_digest=digest(receipt))
    return dict(files=hashes, claims=lineage)


def replay(events):
    first = events[0]
    owner, reviewer = label(first["actor"]), label(first["reviewer"])
    require(owner != reviewer, "independent reviewer required")
    require(first["files"] and first["action"] == "open", "open with at least one file")
    current = first["snapshot"]
    head = None
    issues = {}
    discoveries = {}
    signed = False
    for n, event in enumerate(events):
        require(event["previous"] == head and not signed, "broken or closed review history")
        head = digest(event)
        if not n:
            continue
        action = event["action"]
        require(action in ("find", "fix", "verify", "sign"), "unexpected action")
        require(label(event["actor"]) == (owner if action == "fix" else reviewer), "wrong actor")
        require(event["note"].strip(), "explain the action")
        if action == "sign":
            require(all(v == "verified" for v in issues.values()), "unresolved findings")
            signed = True
        else:
            k = label(event["issue"])
            if action == "find":
                require(k not in issues, "duplicate finding")
                issues[k] = "open"
                discoveries[k] = current
            elif action == "fix":
                require(k in issues and issues[k] != "verified", "no pending finding")
                require(event["snapshot"] != discoveries[k], "fix restores original finding")
                if event["snapshot"] != current:
                    # Even unrelated edits invalidate previous verifications.
                    issues = {i: "open" if event["snapshot"] == discoveries[i] else
                              "fixed" if v == "verified" else v for i, v in issues.items()}
                    current = event["snapshot"]
                else:
                    require(issues[k] == "open",
                            "fix needs changed evidence")
                issues[k] = "fixed"
            else:
                require(issues.get(k) == "fixed", "fix before verification")
                issues[k] = "verified"
    return head, current, issues, signed


def run(a):
    root = Path(a.root).resolve(strict=True)
    directory = local(root, f"bra/reviews/{label(a.id)}")
    events = []
    for n, path in enumerate(sorted(directory.glob("*.json"))):
        require(path.name == f"{n:06d}.json", "missing event")
        record = json.loads(local(root, path).read_text(encoding="utf-8"))
        require(record["digest"] == digest(record["event"]), "edited event")
        events.append(record["event"])
    if a.action == "open":
        require(not events and a.file, "need new review and --file")
        event = dict(previous=None, reviewer=label(a.reviewer), files=a.file, claims=a.claim,
                     snapshot=snapshot(root, a.file, a.claim))
    else:
        require(events, "unknown review")
        head, current, issues, signed = replay(events)
        require(a.head == head or (a.action == "status" and not a.head), f"expected --head {head}")
        try:
            now = snapshot(root, events[0]["files"], events[0]["claims"])
        except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
            if not signed or a.action != "status":
                raise
            return dict(state="stale", reason=str(exc), head=head, issues=issues,
                        snapshot=current, events=events)
        if a.action == "status":
            state = "stale" if now != current else ("signed" if signed else "pending")
            return dict(state=state, head=head, issues=issues, snapshot=current, events=events)
        require(now == current or a.action == "fix", "stale artifacts")
        event = dict(previous=head, note=a.note or "", issue=a.issue)
        if a.action == "fix":
            event["snapshot"] = now
    event.update(action=a.action, actor=label(a.actor), utc=dt.datetime.now(dt.timezone.utc).isoformat())
    head, current, issues, signed = replay(events + [event])
    directory.mkdir(parents=True, exist_ok=True)
    # Concurrent writers cannot replace each other's events.
    with tempfile.NamedTemporaryFile(dir=directory, mode="w", encoding="utf-8") as tmp:
        json.dump(dict(event=event, digest=head), tmp)
        tmp.flush()
        os.fsync(tmp.fileno())
        os.link(tmp.name, directory / f"{len(events):06d}.json")
    return dict(head=head, issues=issues, state="signed" if signed else "pending", snapshot=current)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["open", "find", "fix", "verify", "sign", "status"])
    for opt in ("root", "id", "actor", "reviewer", "issue", "note", "head"):
        parser.add_argument("--" + opt, required=opt in ("root", "id"))
    for opt in ("file", "claim"):
        parser.add_argument("--" + opt, action="append", default=[])
    args = parser.parse_args(argv)
    try:
        result = run(args)
    except (ValueError, OSError, KeyError, TypeError, AttributeError, RuntimeError) as exc:
        print(json.dumps(dict(state="blocked", error=str(exc))))
        return 1
    print(json.dumps(result))
    return int(args.action == "status" and result["state"] != "signed")


if __name__ == "__main__":
    raise SystemExit(main())
