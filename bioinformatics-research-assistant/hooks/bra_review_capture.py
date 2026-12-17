#!/usr/bin/env python3
"""SubagentStop hook: save the bra-red-team agent's own JSON, so the session it reviewed cannot drop, soften or
forge findings (pattern from CRA hooks/review_capture.py, which learned it from a forged review on 2026-10-18).

Contract (Claude Code SubagentStop): stdin JSON with agent_type, agent_id, agent_transcript_path,
last_assistant_message, cwd. This hook never blocks: it always exits 0 and reports problems on stderr.

The reviewer ends with one fenced ```json block holding "mode", "packet" (the packet folder it read) and
"findings". The hook writes bra/red-team/<mode>/reviews/<UTC time>.json with the findings, the packet's
evidence hash read from the packet manifest on disk (never from the agent's text), and provenance: agent type
and id, transcript path and SHA-256. One line per save goes to bra/red-team/provenance.log. The guard refuses
file-tool writes under bra/red-team/ (G5), so the producing session cannot write a review with Write or Edit.

SubagentStop can fire before the agent's last message reaches its transcript (CRA L164). When no block is found
yet, a detached copy keeps retrying for 60 seconds.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path

AGENT = re.compile(r"^(?:bioinformatics-research-assistant:)?bra-red-team$")
FENCE = re.compile(r"```(?:json)?\s*\n(.*?)\n```", re.S)
MODES = ("design", "results")
RETRY_SECONDS, RETRY_WAIT = 60, 2.0


def agent_name(payload: dict) -> str:
    for k in ("agent_type", "subagent_type", "agent_name"):
        v = payload.get(k)
        if isinstance(v, str) and v:
            return v
    return ""


def _block_text(b) -> str:
    if not isinstance(b, dict):
        return ""
    if b.get("type") == "text":
        return b.get("text") or ""
    if b.get("type") == "tool_use" and b.get("name") == "SubagentHandback":
        inp = b.get("input")
        return inp.get("message", "") if isinstance(inp, dict) and isinstance(inp.get("message"), str) else ""
    return ""


def transcript_message(tp) -> str:
    last = ""
    try:
        with open(Path(str(tp)).expanduser(), encoding="utf-8", errors="replace") as fh:
            for line in fh:
                try:
                    obj = json.loads(line)
                except ValueError:
                    continue
                m = obj.get("message") if isinstance(obj, dict) else None
                if isinstance(m, dict) and m.get("role") == "assistant":
                    c = m.get("content")
                    text = c if isinstance(c, str) else "".join(_block_text(b) for b in c) if isinstance(c, list) else ""
                    if text.strip():
                        last = text
    except (OSError, TypeError):
        return ""
    return last


def review_block(payload: dict) -> dict | None:
    """The last JSON block with findings, from the payload message first, then the agent's transcript."""
    texts = [payload.get("last_assistant_message"), transcript_message(payload.get("agent_transcript_path"))]
    for text in texts:
        found = None
        for m in FENCE.finditer(text or ""):
            try:
                doc = json.loads(m.group(1))
            except ValueError:
                continue
            if isinstance(doc, dict) and isinstance(doc.get("findings"), list):
                found = doc
        if found is not None:
            return found
    return None


def sha_file(p) -> str | None:
    try:
        return hashlib.sha256(Path(str(p)).expanduser().read_bytes()).hexdigest()
    except (OSError, TypeError):
        return None


def capture(payload: dict) -> Path | None:
    if not AGENT.match(agent_name(payload)):
        return None
    doc = review_block(payload)
    if doc is None:
        return None
    mode = doc.get("mode")
    packet = Path(str(doc.get("packet") or "")).expanduser()
    if mode not in MODES or not (packet / "manifest.json").is_file():
        sys.stderr.write("bra_review_capture: review JSON lacks a valid mode or packet path; nothing saved\n")
        return None
    packet = packet.resolve()
    if packet.parts[-3:] != ("red-team", mode, "packet") or packet.parent.parent.parent.name != "bra":
        sys.stderr.write(f"bra_review_capture: {packet} is not a bra/red-team/{mode}/packet folder\n")
        return None
    root = packet.parents[3]
    manifest = json.loads((packet / "manifest.json").read_text(encoding="utf-8"))
    now = dt.datetime.now(dt.timezone.utc)
    tp = payload.get("agent_transcript_path")
    record = {"mode": mode, "findings": doc["findings"], "summary": doc.get("summary"),
              "evidence_sha256": manifest.get("evidence_sha256"), "packet_created": manifest.get("created"),
              "report": manifest.get("report"), "saved_utc": now.isoformat(timespec="seconds"),
              "provenance": {"via": "SubagentStop", "agent_type": agent_name(payload),
                             "agent_id": payload.get("agent_id"), "session_id": payload.get("session_id"),
                             "transcript_path": tp, "transcript_sha256": sha_file(tp)}}
    out = root / "bra/red-team" / mode / "reviews" / (now.strftime("%Y%m%dT%H%M%SZ") + ".json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    with open(root / "bra/red-team/provenance.log", "a", encoding="utf-8") as log:
        log.write(json.dumps({"file": out.relative_to(root).as_posix(), "sha256": sha_file(out),
                              **record["provenance"], "time": record["saved_utc"]}) + "\n")
    return out


def capture_with_retry(payload: dict, tries: int, wait: float, sleep=None) -> Path | None:
    import time
    sleep = sleep or time.sleep
    for i in range(tries):
        out = capture(payload)
        if out is not None:
            return out
        if i < tries - 1:
            sleep(wait)
    return None


def spawn_deferred(payload: dict) -> bool:
    import subprocess
    try:
        p = subprocess.Popen([sys.executable, str(Path(__file__).resolve())], stdin=subprocess.PIPE,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        p.stdin.write(json.dumps(dict(payload, _deferred=True)).encode("utf-8"))
        p.stdin.close()
        return True
    except Exception:  # noqa: BLE001
        return False


def main() -> int:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
        if not isinstance(payload, dict):
            return 0
        if payload.pop("_deferred", False):
            capture_with_retry(payload, int(RETRY_SECONDS / RETRY_WAIT), RETRY_WAIT)
            return 0
        out = capture(payload)
        if out is not None:
            sys.stderr.write(f"bra_review_capture: saved {out}\n")
        elif AGENT.match(agent_name(payload)) and payload.get("agent_transcript_path") and spawn_deferred(payload):
            sys.stderr.write("bra_review_capture: review not in the transcript yet; retrying in the background\n")
    except Exception as exc:  # noqa: BLE001 - never break the session
        sys.stderr.write(f"bra_review_capture: internal error: {type(exc).__name__}: {exc}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
