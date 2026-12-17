#!/usr/bin/env python3
"""build_catalog.py - validate BRA modules and build the methods catalog. Standard library only (Python 3.9+).

A BRA module is a folder modules/<id>/ holding module.json and MODULE.md (plus example.R or example.py for a
full module). The schema and its rules are in modules/SCHEMA.md; this file is the checker.

  python3 build_catalog.py            # validate every module, then write the two files below
  python3 build_catalog.py --check    # validate only; exit 1 if the written files would change
  options: --modules <dir>  --index <skill-index.tsv>  --out-dir <dir>   (defaults: this plugin)

Writes (sorted, no timestamps, so two runs give the same bytes):
  skills/references/methods-catalog.json   machine-readable, read by the router and bra_suggest.py
  skills/references/methods-landscape.md   the human page

Exit codes: 0 pass, 1 schema errors or (--check) drift, 2 usage or file error.

Status of a module (derived, never stored in module.json):
  pointer  kind = pointer; the code lives in a pack skill named in skills/references/skill-index.tsv
  full     kind = full; published code recorded (code_source.url + licence + an example file)
  stub     kind = full, evidence_level = unverified and code_source empty: seeded from the registry, awaiting
           published code. Allowed so the catalog can be built batch by batch; never suggested.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1]
MODULES_DIR = PLUGIN / "modules"
SKILL_INDEX = PLUGIN / "skills" / "references" / "skill-index.tsv"
OUT_DIR = PLUGIN / "skills" / "references"
CATALOG_NAME = "methods-catalog.json"
LANDSCAPE_NAME = "methods-landscape.md"
CATALOG_VERSION = 1

KINDS = ("full", "pointer")
EVIDENCE_LEVELS = ("peer_reviewed", "preprint", "software_only", "unverified")
QUESTION_TYPES = (  # docs/plans/2026-12-02-expert-upgrade.md section 2
    "cell_state_discovery", "composition_change", "differential_expression", "pathway_program",
    "trajectory_fate", "cell_communication", "spatial_niche", "clonal_cnv", "perturbation_response",
    "multiomic_regulation", "outcome_association", "response_prediction", "signature_validation",
    "atlas_mapping")

# field -> type, in the order module.json is written
FIELDS = (
    ("id", str), ("name", str), ("kind", str), ("stage_id", str), ("stage_name", str),
    ("question_types", list), ("answers", str), ("extends", list), ("input_contract", list),
    ("output_contract", list), ("contraindications", list), ("ecosystem", str), ("package", dict),
    ("paper", dict), ("evidence_level", str), ("benchmark", dict), ("pack_skill", (str, type(None))),
    ("code_source", dict), ("author_decisions", list), ("verified", dict))
OPTIONAL_FIELDS = (("reference_only", bool), ("notes", str), ("registry", dict), ("experimental", bool), ("comparison", dict))
SUBFIELDS = {
    "package": ("name", "url", "install", "version_tested"),
    "paper": ("doi", "pmid", "title", "journal", "year"),
    "benchmark": ("doi", "finding"),
    "code_source": ("url", "licence", "retrieved"),
    "verified": ("by", "date", "how"),
}
OPTIONAL_SUBFIELDS = {"benchmark": ("citation",)}
STRING_LISTS = ("question_types", "extends", "input_contract", "output_contract", "contraindications",
                "author_decisions")

ID_RE = re.compile(r"^[a-z0-9][a-z0-9_]*$")
STAGE_RE = re.compile(r"^S\d{2}$")
DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
EXAMPLES = ("example.R", "example.py")
STUB_SOURCE = "not yet recorded"

AUTHOR_NOTE = (
    "Author decisions win over any module, pack skill or registry text. Example: doublet detection runs before "
    "SoupX or DecontX (author decision 2026-11-29, BRA lint S16); CellBender may still run first on the raw "
    "droplet matrix. A module lists the decisions that bind it in `author_decisions`.")


# ----------------------------------------------------------------------------------------------- helpers
def dump_json(obj) -> str:
    """The one way module.json and the catalog are written (stable bytes)."""
    return json.dumps(obj, indent=1, ensure_ascii=False) + "\n"


def load_skill_names(index: Path) -> set:
    """Skill names from skill-index.tsv: the column headed 'name' (third column today)."""
    with index.open(newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh, delimiter="\t", quoting=csv.QUOTE_NONE)
        header = next(reader)
        if "name" not in header:
            raise ValueError(f"{index}: no 'name' column in header {header}")
        col = header.index("name")
        return {row[col].strip() for row in reader if len(row) > col and row[col].strip()}


def status_of(mod: dict) -> str:
    if mod.get("kind") == "pointer":
        return "pointer"
    src = mod.get("code_source") if isinstance(mod.get("code_source"), dict) else {}
    if mod.get("evidence_level") == "unverified" and not src.get("url") and not src.get("licence"):
        return "stub"
    return "reference" if mod.get("reference_only") else "full"


def label_line(mod: dict) -> str:
    """The line MODULE.md (and a full module's example file) must carry."""
    if mod.get("kind") == "pointer":
        return f"BRA pointer module (code in pack skill {mod.get('pack_skill')})"
    src = mod.get("code_source") if isinstance(mod.get("code_source"), dict) else {}
    return f"BRA module (own; code from {src.get('url') or STUB_SOURCE})"


# ----------------------------------------------------------------------------------------------- validation
def validate_module(folder: Path, skill_names: set) -> tuple:
    """Return (module dict or None, list of error strings). Collects every error; never stops at the first."""
    errs: list = []
    name = folder.name

    def e(msg: str) -> None:
        errs.append(f"{name}: {msg}")

    path = folder / "module.json"
    if not path.is_file():
        e("module.json is missing")
        return None, errs
    try:
        mod = json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, OSError) as exc:
        e(f"module.json is not readable JSON ({exc})")
        return None, errs
    if not isinstance(mod, dict):
        e("module.json must hold one object")
        return None, errs

    known = {k for k, _ in FIELDS} | {k for k, _ in OPTIONAL_FIELDS}
    for key, typ in FIELDS:
        if key not in mod:
            e(f"field '{key}' is missing")
        elif not isinstance(mod[key], typ):
            e(f"field '{key}' has the wrong type ({type(mod[key]).__name__})")
    for key, typ in OPTIONAL_FIELDS:
        if key in mod and not isinstance(mod[key], typ):
            e(f"field '{key}' has the wrong type ({type(mod[key]).__name__})")
    for key in sorted(set(mod) - known):
        e(f"unknown field '{key}'")
    for key, subs in SUBFIELDS.items():
        block = mod.get(key)
        if not isinstance(block, dict):
            continue
        allowed = set(subs) | set(OPTIONAL_SUBFIELDS.get(key, ()))
        for sub in subs:
            if sub not in block:
                e(f"{key}.{sub} is missing")
            elif not isinstance(block[sub], str):
                e(f"{key}.{sub} must be a string (use \"\" when empty)")
        for sub in sorted(set(block) - allowed):
            e(f"unknown field {key}.{sub}")
    for key in STRING_LISTS:
        val = mod.get(key)
        if isinstance(val, list) and any(not isinstance(x, str) or not x.strip() for x in val):
            e(f"'{key}' must be a list of non-empty strings")

    def s(key: str, sub: str = "") -> str:
        val = mod.get(key)
        if sub:
            val = val.get(sub) if isinstance(val, dict) else None
        return val.strip() if isinstance(val, str) else ""

    if mod.get("id") != name:
        e(f"id '{mod.get('id')}' does not match the folder name")
    if not ID_RE.match(name):
        e("id must be lower case letters, digits and underscores")
    for key in ("name", "stage_name", "answers", "ecosystem"):
        if isinstance(mod.get(key), str) and not s(key):
            e(f"field '{key}' is empty")
    if "\n" in s("answers"):
        e("'answers' must be one line")
    if s("stage_id") and not STAGE_RE.match(s("stage_id")):
        e(f"stage_id '{s('stage_id')}' is not of the form S00")
    kind = mod.get("kind")
    if isinstance(kind, str) and kind not in KINDS:
        e(f"unknown kind '{kind}' (allowed: {', '.join(KINDS)})")
    level = mod.get("evidence_level")
    if isinstance(level, str) and level not in EVIDENCE_LEVELS:
        e(f"unknown evidence_level '{level}' (allowed: {', '.join(EVIDENCE_LEVELS)})")
    if isinstance(mod.get("question_types"), list):
        for q in mod["question_types"]:
            if isinstance(q, str) and q not in QUESTION_TYPES:
                e(f"unknown question_type '{q}'")
        if len(set(map(str, mod["question_types"]))) != len(mod["question_types"]):
            e("question_types has a repeated entry")
    for key, sub in (("paper", "doi"), ("benchmark", "doi")):
        if s(key, sub) and not DOI_RE.match(s(key, sub)):
            e(f"{key}.doi '{s(key, sub)}' is not a bare DOI (10.xxxx/...)")
    for key, sub in (("code_source", "retrieved"), ("verified", "date")):
        if s(key, sub) and not DATE_RE.match(s(key, sub)):
            e(f"{key}.{sub} '{s(key, sub)}' is not a YYYY-MM-DD date")
    if level in ("peer_reviewed", "preprint", "software_only") and not (s("verified", "by") and s("verified", "date")):
        e(f"evidence_level '{level}' needs verified.by and verified.date (a level comes from a lookup, never memory)")
    if level in ("peer_reviewed", "preprint") and not s("paper", "doi"):
        e(f"evidence_level '{level}' needs paper.doi")

    if mod.get("experimental") or "comparison" in mod:
        comp = mod.get("comparison")
        if not isinstance(comp, dict) or set(comp) != {"baseline", "measure"} or not all(
                isinstance(v, str) and v.strip() for v in comp.values()):
            e("comparison requires a baseline and measure")
        if mod.get("experimental") is not True:
            e("remove the experimental comparison plan only after promotion review")
    examples = [x for x in EXAMPLES if (folder / x).is_file()]
    status = status_of(mod)
    if mod.get("reference_only") and (status != "reference" or examples):
        e("reference_only requires a sourced module without bundled examples")
    if kind == "pointer":
        skill = mod.get("pack_skill")
        if not isinstance(skill, str) or not skill.strip():
            e("a pointer module needs pack_skill")
        elif skill not in skill_names:
            e(f"pack_skill '{skill}' is not in skill-index.tsv")
        if s("code_source", "url") or s("code_source", "licence"):
            e("a pointer module keeps code_source empty (the pack skill owns the code)")
        if examples:
            e(f"a pointer module has no example file (found {', '.join(examples)})")
    elif kind == "full":
        if mod.get("pack_skill") is not None:
            e("a full module has pack_skill null (use kind 'pointer' when a pack skill owns the code)")
        if status == "stub":
            if examples:
                e("a stub has an example file but no code_source; record code_source.url and licence")
        else:
            if not s("code_source", "url"):
                e("a full module needs code_source.url")
            if not s("code_source", "licence"):
                e("a full module needs code_source.licence")
            if not s("code_source", "retrieved"):
                e("a full module needs code_source.retrieved")
            if not s("paper", "doi") and level != "software_only":
                e("a full module needs paper.doi unless evidence_level is software_only")
            if not examples and status != "reference":
                e("a full module needs example.R or example.py")

    label = label_line(mod)
    page = folder / "MODULE.md"
    if not page.is_file():
        e("MODULE.md is missing")
    elif label not in page.read_text(encoding="utf-8"):
        e(f"MODULE.md lacks the label line '{label}'")
    if kind == "full" and status == "full":
        for x in examples:
            if label not in (folder / x).read_text(encoding="utf-8"):
                e(f"{x} lacks the label line '{label}'")
    return mod, errs


def load_modules(modules_dir: Path, skill_names: set) -> tuple:
    """Validate every module folder. Return (modules sorted by stage then id, errors)."""
    mods, errs = [], []
    if not modules_dir.is_dir():
        return mods, [f"{modules_dir}: modules folder not found"]
    for folder in sorted(p for p in modules_dir.iterdir() if p.is_dir() and not p.name.startswith((".", "_"))):
        mod, found = validate_module(folder, skill_names)
        errs.extend(found)
        if mod is not None:
            mods.append(mod)
    ids = {m.get("id") for m in mods}
    for m in mods:
        for ref in m.get("extends") if isinstance(m.get("extends"), list) else []:
            if ref == m.get("id"):
                errs.append(f"{m.get('id')}: extends itself")
            elif ref not in ids:
                errs.append(f"{m.get('id')}: extends unknown module '{ref}'")
    stage_names: dict = {}
    for m in mods:
        if isinstance(m.get("stage_id"), str) and isinstance(m.get("stage_name"), str):
            first = stage_names.setdefault(m["stage_id"], m["stage_name"])
            if first != m["stage_name"]:
                errs.append(f"{m.get('id')}: stage_name differs from other {m['stage_id']} modules ('{first}')")
    mods.sort(key=lambda m: (str(m.get("stage_id")), str(m.get("id"))))
    return mods, errs


# ----------------------------------------------------------------------------------------------- outputs
def catalog_text(mods: list) -> str:
    rows = []
    for m in mods:
        row = {k: m[k] for k, _ in FIELDS if k in m}
        for k, _ in OPTIONAL_FIELDS:
            if k in m:
                row[k] = m[k]
        row["status"] = status_of(m)
        rows.append(row)
    counts = {k: sum(1 for r in rows if r["status"] == k) for k in ("full", "pointer", "stub")}
    if any(r["status"] == "reference" for r in rows):
        counts["reference"] = sum(r["status"] == "reference" for r in rows)
    counts["total"] = len(rows)
    return dump_json({"catalog_version": CATALOG_VERSION, "built_by": "tools/build_catalog.py",
                      "author_note": AUTHOR_NOTE, "counts": counts, "modules": rows})


def _cell(text) -> str:
    return " ".join(str(text).split()).replace("|", "\\|") or "-"


def _table(mods: list) -> list:
    out = ["| id | name | kind | evidence level | question types | answers | pack skill or code source |",
           "|---|---|---|---|---|---|---|"]
    for m in mods:
        where = (f"pack skill `{m['pack_skill']}`" if m["kind"] == "pointer"
                 else (m["code_source"].get("url") or STUB_SOURCE))
        out.append("| " + " | ".join([
            f"`{m['id']}`", _cell(m["name"]) + (" (experimental)" if m.get("experimental") else ""), status_of(m), m["evidence_level"],
            _cell(", ".join(m["question_types"]) or "any (supporting step)"), _cell(m["answers"]), _cell(where)]) + " |")
    return out


def landscape_text(mods: list) -> str:
    ready = [m for m in mods if status_of(m) != "stub"]
    stubs = [m for m in mods if status_of(m) == "stub"]
    n = {k: sum(1 for m in mods if status_of(m) == k) for k in ("full", "pointer", "stub")}
    references = sum(status_of(m) == "reference" for m in mods)
    L = ["# Methods landscape (BRA modules)", "",
         "Generated by `tools/build_catalog.py` from `modules/*/module.json`. Do not edit by hand; edit the module "
         "and rebuild. Machine-readable copy: `skills/references/methods-catalog.json`.", "",
         f"> **Author decisions win.** {AUTHOR_NOTE}", "",
         f"Modules: {len(mods)} ({n['pointer']} pointer, {n['full']} full, {n['stub']} stub).", "",
         "## How to use this file", "",
         "- Find the stage of the step, then read the table. `pointer` rows name the pack skill that owns the code: "
         "invoke that skill. `full` rows are BRA modules: read `modules/<id>/MODULE.md` and its example file.",
         "- A row answers the question types listed for it. \"any (supporting step)\" means the step serves every "
         "question (storage, alignment, QC, normalization).",
         "- Experimental modules appear in a separate benchmark list. They cannot be first choices.",
         "- A method with evidence level `unverified` is never a first choice. A stub is never suggested at all.",
         "- Design still records each tool's own documentation, benchmarks and a reason for every setting (D9).", "",
         "## Evidence levels", "",
         "| level | meaning |", "|---|---|",
         "| `peer_reviewed` | the method paper resolves on Crossref as a journal article |",
         "| `preprint` | the method paper resolves on Crossref as posted content; allowed and labelled |",
         "| `software_only` | released software with no paper; the code source and licence are recorded |",
         "| `unverified` | not yet checked by `tools/verify_evidence.py`; cannot be suggested as a first choice |", "",
         "The level comes from a lookup (`verified` names who, when and how), never from memory.", ""]
    stages: dict = {}
    for m in mods:
        stages.setdefault(m["stage_id"], m["stage_name"])
    for sid in sorted(stages):
        rows = [m for m in ready if m["stage_id"] == sid]
        waiting = sum(1 for m in stubs if m["stage_id"] == sid)
        L += [f"## {sid} {stages[sid]}", ""]
        L += _table(rows) if rows else ["No ready module in this stage yet."]
        if waiting:
            L += ["", f"{waiting} stub(s) of this stage are listed under \"Stubs awaiting published code\"."]
        L.append("")
    L += ["## Stubs awaiting published code", ""]
    if references:
        L.insert(6, f"{references} reference entries link upstream. No example is bundled for these methods.")
    if stubs:
        L += ["Seeded from the registry; no code source, licence or paper recorded yet. Not for use.", "",
              "| id | name | stage | question types | answers | notes |", "|---|---|---|---|---|---|"]
        for m in stubs:
            L.append("| " + " | ".join([f"`{m['id']}`", _cell(m["name"]), m["stage_id"],
                                        _cell(", ".join(m["question_types"]) or "any (supporting step)"),
                                        _cell(m["answers"]), _cell(m.get("notes", ""))]) + " |")
    else:
        L.append("None.")
    L += ["", "## Sources", "",
          "- Module files: `modules/<id>/module.json` (schema: `modules/SCHEMA.md`). Each names its paper DOI, "
          "package URL, code source and licence.",
          "- Seed list: Gemini's single-cell methods registry (`templates/scseq-methods-system/"
          "scseq_methods_registry.json`, 2026-11-28), loaded by `tools/seed_modules.py`. Registry text is a starting "
          "point, not evidence.",
          "- Pack skills: `skills/references/skill-index.tsv` (all packs in `packs.json`).",
          "- Evidence checks: Crossref and package pages, through `tools/verify_evidence.py`.", ""]
    return "\n".join(L)


def build(modules_dir: Path, index: Path) -> tuple:
    """Return (catalog text, landscape text, errors). Texts are empty when there are errors."""
    try:
        names = load_skill_names(index)
    except (OSError, ValueError, StopIteration) as exc:
        return "", "", [f"skill index not readable: {exc}"]
    mods, errs = load_modules(modules_dir, names)
    if errs:
        return "", "", errs
    return catalog_text(mods), landscape_text(mods), []


# ----------------------------------------------------------------------------------------------- cli
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Validate BRA modules and build the methods catalog.")
    ap.add_argument("--modules", type=Path, default=MODULES_DIR)
    ap.add_argument("--index", type=Path, default=SKILL_INDEX)
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR)
    ap.add_argument("--check", action="store_true", help="validate only; exit 1 if the written files would change")
    try:
        args = ap.parse_args(argv)
    except SystemExit:
        return 2
    catalog, landscape, errs = build(args.modules, args.index)
    if errs:
        print(f"[catalog] FAIL ({len(errs)} errors)")
        for line in errs:
            print(f"  ERROR {line}")
        return 1
    targets = ((args.out_dir / CATALOG_NAME, catalog), (args.out_dir / LANDSCAPE_NAME, landscape))
    counts = json.loads(catalog)["counts"]
    summary = (f"{counts['total']} modules: {counts['pointer']} pointer, {counts['full']} full, "
               f"{counts['stub']} stub")
    if "reference" in counts:
        summary += f", {counts['reference']} reference only"
    if args.check:
        drift = [p for p, text in targets if not p.is_file() or p.read_text(encoding="utf-8") != text]
        if drift:
            print(f"[catalog] DRIFT ({summary})")
            for p in drift:
                print(f"  out of date: {p}")
            print("  run: python3 tools/build_catalog.py")
            return 1
        print(f"[catalog] PASS, files up to date ({summary})")
        return 0
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for p, text in targets:
        p.write_text(text, encoding="utf-8")
    print(f"[catalog] PASS ({summary})")
    for p, _ in targets:
        print(f"  wrote {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
