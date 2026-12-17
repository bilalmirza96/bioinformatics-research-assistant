"""Inventory catalog DOIs offline or check metadata for changes. Never edit scientific defaults."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import sys

import bra_gate as gate
from bra_methods import read_catalog
from verify_evidence import crossref


def inventory(modules):
    refs = {}
    gaps = []
    for m in modules:
        for kind in ("paper", "benchmark"):
            doi = str((m.get(kind) or {}).get("doi") or "").strip().casefold()
            if not doi:
                gaps.append([m["id"], kind])
            else:
                refs.setdefault(doi, []).append([m["id"], kind])
    return refs, gaps


def scan(refs, lookup, previous=None):
    rows = {}
    for doi, uses in sorted(refs.items()):
        row = rows[doi] = dict(uses=uses)
        if not lookup:
            row["state"] = "not_checked"
            continue
        try:
            record, error = lookup(doi)
            if not record or not record.get("title") or not record.get("type"):
                raise ValueError(error or "incomplete metadata")
            if str(record.get("DOI") or "").casefold() != doi:
                raise ValueError("unconfirmed DOI")
            metadata = {k: record.get(k) for k in ("title", "type", "issued", "container-title",
                         "update-to", "updated-by", "relation", "update-policy", "subtype")}
            signature = hashlib.sha256(json.dumps(metadata, sort_keys=True).encode()).hexdigest()
            old = (previous or {}).get(doi, {}).get("digest")
            state = "baseline" if not old else "unchanged" if old == signature else "changed"
            if old and (previous[doi].get("uses") != uses):
                state = "changed"
            title = record["title"][0]
            notice = r"^\s*(?:publisher |author |editorial )?(?:retract(?:ion|ed)|withdraw(?:al|n)|correction|erratum|corrigendum|expression of concern)\b"
            if (metadata["update-to"] or metadata["updated-by"] or re.search(notice, title, re.I)
                    or re.search(r"retract|withdraw|correct|erratum", str(metadata["relation"]), re.I)):
                state = "inspect_notice"
            row.update(state=state, metadata=metadata, digest=signature)
        except (TypeError, AttributeError, KeyError, OSError, ValueError) as exc:
            row.update(state="unknown", reason=str(exc))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fetch", action="store_true", help="Send catalog DOIs only to Crossref with DataCite fallback")
    ap.add_argument("--previous", type=Path)
    ap.add_argument("--method", action="append", help="Restrict to listed module IDs")
    args = ap.parse_args()
    modules, _ = read_catalog(gate.CATALOG)
    scope = sorted(set(args.method or []))
    if set(scope) - {m["id"] for m in modules}:
        ap.error("unknown method")
    refs, gaps = inventory([m for m in modules if not scope or m["id"] in scope])
    old = {}
    if args.previous:
        doc = json.loads(args.previous.read_text(encoding="utf-8"))
        if not args.fetch or doc.get("scope") != scope or not doc.get("fetch"):
            ap.error("compare fetched snapshots with identical method scope")
        old = doc["records"]
    rows = scan(refs, crossref if args.fetch else None, old)
    removed = sorted(set(old) - set(rows))
    print(json.dumps(dict(scope=scope, fetch=args.fetch, catalog_sha256=gate.sha256(gate.CATALOG),
                          observed_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
                          records=rows, removed=removed, missing_doi=gaps,
                          limit="Metadata triage only. Incomplete notice coverage. Review full texts separately."), indent=2))
    return int(args.fetch and (bool(removed) or any(r["state"] != "unchanged" for r in rows.values())
                              or not rows))


if __name__ == "__main__":
    sys.exit(main())
