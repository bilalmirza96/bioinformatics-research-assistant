#!/usr/bin/env python3
"""verify_evidence.py - set a module's evidence level from Crossref and check its package page.
Standard library only (Python 3.9+). Needs the network; run by hand. NOT part of the offline unit tests.

  python3 verify_evidence.py <module_id> [<module_id> ...]     # named modules
  python3 verify_evidence.py --all                             # every module
  options: --modules <dir>  --dry-run (report, write nothing)  --threads N (capped at 3)

For each module:
  1. paper.doi is resolved on Crossref (https://api.crossref.org/works/<doi>).
       type journal-article  -> evidence_level peer_reviewed
       type posted-content   -> evidence_level preprint
       any other type        -> evidence_level left as it is, and reported
     Empty title, journal and year are filled from the Crossref record.
  2. package.url is fetched; HTTP 200 is recorded, anything else is reported.
  3. evidence_level and verified {by: "verify_evidence.py", date, how} are written back to module.json.

It never invents a DOI. When paper.doi is empty the module is left unchanged and reported. A level of
software_only is a human decision (no paper exists) and is never set or removed here.

At most 3 requests run at once (Crossref throttles); a 429, a 5xx or a network error is retried with backoff.
The User-Agent is generic and carries no personal contact detail.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_catalog as C  # noqa: E402

MAX_THREADS = 3
RETRIES = 4
TIMEOUT = 30
USER_AGENT = "bra-verify-evidence/0.3 (python-urllib)"
CROSSREF = "https://api.crossref.org/works/"
TYPE_TO_LEVEL = {"journal-article": "peer_reviewed", "posted-content": "preprint"}
ME = "verify_evidence.py"


def fetch(url: str, accept: str = "*/*") -> tuple:
    """GET with retry and backoff. Return (status, body bytes); status 0 means no answer after all retries."""
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != 'https' or not parsed.hostname or parsed.username is not None:
        return 0, b""
    status, body = 0, b""
    for attempt in range(RETRIES):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": accept})
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                data = resp.read(4_000_001)
                return (resp.status, data) if len(data) <= 4_000_000 else (0, b"")
        except urllib.error.HTTPError as exc:
            status, body = exc.code, b""
            if exc.code != 429 and exc.code < 500:
                return status, body
            wait = exc.headers.get("Retry-After") if exc.headers else None
            delay = float(wait) if wait and wait.isdigit() else 2.0 * (2 ** attempt)
        except (urllib.error.URLError, TimeoutError, OSError):
            status, delay = 0, 2.0 * (2 ** attempt)
        if attempt < RETRIES - 1:
            time.sleep(min(delay, 60.0))
    return status, body


DATACITE = "https://api.datacite.org/dois/"
DATACITE_TO_TYPE = {"Preprint": "posted-content", "JournalArticle": "journal-article"}


def datacite(doi: str) -> tuple:
    """DataCite fallback (arXiv and Zenodo DOIs are registered there, not on Crossref).
    Return (Crossref-shaped record or None, note)."""
    status, body = fetch(DATACITE + urllib.parse.quote(doi, safe="/"), accept="application/vnd.api+json")
    if status != 200:
        return None, f"DataCite HTTP {status or 'no answer'} for doi:{doi}"
    try:
        attrs = json.loads(body.decode("utf-8"))["data"]["attributes"]
    except (ValueError, KeyError, TypeError):
        return None, f"DataCite answer for doi:{doi} was not readable"
    general = (attrs.get("types") or {}).get("resourceTypeGeneral") or ""
    rec = {"DOI": attrs.get("doi"), "type": DATACITE_TO_TYPE.get(general, "datacite-" + (general or "unknown")),
           "title": [t.get("title", "") for t in attrs.get("titles") or []][:1],
           "container-title": [attrs.get("publisher") or ""],
           "issued": {"date-parts": [[attrs.get("publicationYear")]]},
           "_registry": "DataCite"}
    return rec, ""


def crossref(doi: str) -> tuple:
    """Return (record dict or None, note). Falls back to DataCite when Crossref has no record."""
    status, body = fetch(CROSSREF + urllib.parse.quote(doi, safe="/"), accept="application/json")
    if status == 404:
        rec, note = datacite(doi)
        if rec is not None:
            return rec, ""
        return None, f"Crossref HTTP 404 and {note}"
    if status != 200:
        return None, f"Crossref HTTP {status or 'no answer'} for doi:{doi}"
    try:
        return json.loads(body.decode("utf-8"))["message"], ""
    except (ValueError, KeyError):
        return None, f"Crossref answer for doi:{doi} was not readable"


def verify_one(folder: Path, today: str, dry_run: bool) -> dict:
    """Check one module. Return a report row; write module.json unless dry_run or nothing was resolved."""
    row = {"id": folder.name, "changed": False, "level": None, "notes": []}
    path = folder / "module.json"
    try:
        mod = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        row["notes"].append(f"module.json not readable ({exc})")
        return row
    row["level"] = mod.get("evidence_level")
    doi = ((mod.get("paper") or {}).get("doi") or "").strip()
    url = ((mod.get("package") or {}).get("url") or "").strip()

    how = []
    if url:
        status, _ = fetch(url)
        how.append(f"package.url HTTP {status or 'no answer'}")
        if status != 200:
            row["notes"].append(f"package.url did not return 200 ({status or 'no answer'}): {url}")
    else:
        row["notes"].append("package.url is empty; not checked")

    if not doi:
        row["notes"].append("paper.doi is empty; evidence_level left unchanged (no DOI is ever invented)")
        return row
    rec, note = crossref(doi)
    if rec is None:
        row["notes"].append(note + "; evidence_level left unchanged")
        return row
    ctype = rec.get("type") or "unknown"
    level = TYPE_TO_LEVEL.get(ctype)
    how.insert(0, f"{rec.get('_registry', 'Crossref')} doi:{doi} type {ctype}")
    if level is None:
        row["notes"].append(f"Crossref type '{ctype}' maps to no level; evidence_level left unchanged")
        return row

    paper = mod.setdefault("paper", {})
    title = (rec.get("title") or [""])[0]
    journal = (rec.get("container-title") or [""])[0] or (rec.get("institution") or [{}])[0].get("name", "")
    parts = (rec.get("issued") or {}).get("date-parts") or [[None]]
    year = str(parts[0][0]) if parts[0] and parts[0][0] else ""
    for key, value in (("title", title), ("journal", journal), ("year", year)):
        if value and not paper.get(key):
            paper[key] = " ".join(str(value).split())
    newer = [u.get("DOI") for u in rec.get("updated-by") or [] if u.get("DOI")]
    if newer:
        row["notes"].append(f"Crossref lists a newer version: {', '.join(newer)}")
    mod["evidence_level"] = level
    mod["verified"] = {"by": ME, "date": today, "how": "; ".join(how)}
    row["level"] = level
    text = C.dump_json(mod)
    if text != path.read_text(encoding="utf-8"):
        row["changed"] = True
        if not dry_run:
            path.write_text(text, encoding="utf-8")
    return row


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Set evidence levels from Crossref; check package pages.")
    ap.add_argument("ids", nargs="*", help="module ids")
    ap.add_argument("--all", action="store_true", help="every module")
    ap.add_argument("--modules", type=Path, default=C.MODULES_DIR)
    ap.add_argument("--threads", type=int, default=MAX_THREADS)
    ap.add_argument("--dry-run", action="store_true")
    try:
        args = ap.parse_args(argv)
    except SystemExit:
        return 2
    if bool(args.ids) == bool(args.all):
        print("give module ids or --all (not both)")
        return 2
    if args.all:
        folders = sorted(p for p in args.modules.iterdir() if (p / "module.json").is_file())
    else:
        folders = [args.modules / i for i in args.ids]
        missing = [p.name for p in folders if not (p / "module.json").is_file()]
        if missing:
            print(f"no such module: {', '.join(missing)}")
            return 2
    today = dt.date.today().isoformat()
    threads = max(1, min(MAX_THREADS, args.threads))
    with ThreadPoolExecutor(max_workers=threads) as pool:
        rows = list(pool.map(lambda p: verify_one(p, today, args.dry_run), folders))
    for row in rows:
        mark = "would write" if (row["changed"] and args.dry_run) else ("wrote" if row["changed"] else "no change")
        print(f"{row['id']}: evidence_level {row['level']} ({mark})")
        for note in row["notes"]:
            print(f"  note: {note}")
    resolved = sum(1 for r in rows if r["level"] in TYPE_TO_LEVEL.values())
    print(f"[verify] {len(rows)} module(s) checked, {sum(r['changed'] for r in rows)} changed, "
          f"{resolved} with a level from Crossref; rebuild with tools/build_catalog.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
