#!/usr/bin/env python3
"""bra_suggest.py - suggest methods for the project's question. Standard library only.

Reads bra/question.json, bra/intake.json (data type, if present) and skills/references/methods-catalog.json.
Prints three lists and writes them to bra/suggestions.json:

  answers           modules whose question_types include the question's type
  extensions        modules that extend the work: ids from the answering modules' `extends`, plus modules of
                    neighbouring question types (table NEIGHBOURS below)
  narrowed_question the narrower question the data can answer, when an answerability rule (Q2, Q3, Q5) fires

  python3 bra_suggest.py --root <project> [--catalog <methods-catalog.json>] [--top 8] [--json]

Ranking of answers (author directive A3, plan section 2):
  1. evidence level: peer_reviewed, preprint, software_only, unverified
  2. pointer modules (a pack skill owns the code) before BRA's own full modules
  3. a recorded benchmark finding before an identifier alone, then entries without a DOI
  4. stubs last, marked "no published code yet"
An unverified module or a stub is never a first choice (modules/SCHEMA.md): it is listed with
first_choice false so the author sees it exists. Supporting steps (question_types []: storage, alignment, QC,
normalization) serve every question and are never suggested as answers.

The suggester proposes; it does not choose. Design step 2 still reads each tool's docs, paper and benchmarks,
and the author selects the tool.

Exit codes: 0 written, 1 the question has no valid question_type, 2 usage or file error.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bra_methods as M
import bra_gate as G  # noqa: E402

CATALOG = HERE.parent / "skills" / "references" / "methods-catalog.json"
OUT = "bra/suggestions.json"
EVIDENCE_RANK = {"peer_reviewed": 0, "preprint": 1, "software_only": 2, "unverified": 3}

# Neighbouring question types: what a project that answered the key usually asks next. Kept small on purpose;
# each row is the natural follow-up, not everything that could be done. Used only for `extensions`.
NEIGHBOURS = {
    "cell_state_discovery": ["composition_change", "differential_expression", "trajectory_fate"],
    "composition_change": ["differential_expression", "cell_state_discovery", "outcome_association"],
    "differential_expression": ["pathway_program", "composition_change"],
    "pathway_program": ["differential_expression", "cell_communication", "multiomic_regulation"],
    "trajectory_fate": ["cell_state_discovery", "multiomic_regulation", "clonal_cnv"],
    "cell_communication": ["spatial_niche", "pathway_program"],
    "spatial_niche": ["cell_communication", "composition_change"],
    "clonal_cnv": ["trajectory_fate", "differential_expression"],
    "perturbation_response": ["differential_expression", "pathway_program", "multiomic_regulation"],
    "multiomic_regulation": ["pathway_program", "trajectory_fate"],
    "outcome_association": ["composition_change", "differential_expression", "signature_validation"],
    "response_prediction": ["outcome_association", "signature_validation", "composition_change"],
    "signature_validation": ["outcome_association", "pathway_program"],
    "atlas_mapping": ["cell_state_discovery", "composition_change"],
}
# Question types whose methods need a data type the project may not have. Matched as substrings of the
# project's data type (intake data_type, dataset assays, project modality), lower case.
NEEDS_DATA = {
    "spatial_niche": ("spatial", ("spatial", "visium", "xenium", "cosmx", "merfish", "slide-seq", "stereo", "codex", "imc")),
    "multiomic_regulation": ("chromatin or multi-omic", ("atac", "multiome", "multi-omics", "multiomic", "cite",
                                                         "chip", "methyl")),
}


def data_type(root: Path, intake_only=False) -> str:
    """The project's data type: intake data_type, else the datasets' assays, else the project modality."""
    intake = G.load(root, "bra/intake.json") or {}
    project = G.load(root, "bra/project.json") or {}
    parts = [str(intake.get("data_type") or "")]
    parts += [str(d.get("assay") or "") for d in intake.get("datasets") or [] if isinstance(d, dict)]
    # A project goal cannot supply an assay absent from the actual intake.
    if not intake_only or not any(p.strip() for p in parts):
        parts.append(str(project.get("modality") or ""))
    seen = []
    for p in parts:
        p = p.strip()
        if p and p not in seen:
            seen.append(p)
    return "; ".join(seen)


def status_of(m: dict) -> str:
    """Catalog status, or the same rule as build_catalog when a catalog row carries none."""
    if m.get("status"):
        return m["status"]
    if m.get("kind") == "pointer":
        return "pointer"
    cs = m.get("code_source") or {}
    if m.get("evidence_level") == "unverified" and not cs.get("url") and not cs.get("licence"):
        return "stub"
    return "reference" if m.get("reference_only") else "full"


def has_assay(dtype, terms):
    # A negated assay is not evidence. Split independent assay declarations.
    for label in re.split(r"[;,]", dtype.lower().replace("_", " ")):
        if re.search(r"\b(?:absent|unavailable|negative|missing|not available|not measured)\b", label):
            continue
        label = re.split(r"\b(?:no|not|without|lacks?|non)\b", label)[0]
        if any(re.search(r"\b(?:sc|sn)?" + re.escape(t) + r"(?:seq|omics|ome|omic|[- ]?seq|x)?\b", label)
               for t in terms):
            return True
    return False


def entry(m: dict, role: str, why: str, dtype: str, ctx=None) -> dict:
    st = status_of(m)
    if st == "pointer":
        source = f"pack skill {m.get('pack_skill')}"
    elif st == "stub":
        source = "BRA module (no published code yet)"
    else:
        source = "BRA module"
    level = m.get("evidence_level") or "unverified"
    e = {"id": m.get("id"), "name": m.get("name"), "evidence_level": level, "source": source,
         "pack_skill": m.get("pack_skill"), "status": st, "answers": m.get("answers") or "",
         "role": role, "why": why, "first_choice": role == "answer" and st != "stub" and level in EVIDENCE_RANK and level != "unverified"}
    e["confidence"] = "unknown"
    e["reason"] = "Candidate only. Check the data, version, benchmark and controls before selecting."
    if m.get("experimental"):
        e.update(experimental=True, first_choice=False, comparison=m["comparison"],
                 reason="Experimental method. Benchmark separately and preserve reference outputs.")
    if st == "reference":
        e.update(first_choice=False, source="Upstream only " + m["code_source"]["url"],
                 reason="Example omitted from preview. Review upstream terms and implementation.")
    e["benchmark"] = m.get("benchmark") or {}
    need = sorted({NEEDS_DATA[q][0] for q in m.get("question_types") or [] if q in NEEDS_DATA
                   and not has_assay(dtype, NEEDS_DATA[q][1])})
    audit = M.assess(m, ctx or {})
    e["audit"] = audit
    e["selection_authorized"] = False
    if audit["blocks"] and ctx is not None:
        e["first_choice"] = False
        e["reason"] = ". ".join(audit["blocks"])
    if need:
        e["first_choice"] = False
        e["needs"] = f"{' and '.join(need)} data; the project has {dtype or 'no recorded modality'}"
        e["reason"] = e["needs"]
    return e


def rank_key(m: dict) -> tuple:
    st = status_of(m)
    return (st == "stub", EVIDENCE_RANK.get(m.get("evidence_level"), 3), 0 if st == "pointer" else 1,
            0 if M.benchmark_status(m) == "recorded_independence_unchecked" else
            1 if M.benchmark_status(m) == "incomplete" else 2, str(m.get("id")))


def suggest(question: dict, modules: list[dict], dtype: str = "", project_question: str = "", ctx=None) -> dict:
    qt = question.get("question_type")
    experimental = [entry(m, "benchmark", "experimental comparison", dtype)
                    for m in modules if m.get("experimental") and qt in (m.get("question_types") or [])]
    modules = [m for m in modules if not m.get("experimental")]
    by_id = {m.get("id"): m for m in modules}
    answering = sorted((m for m in modules if qt in (m.get("question_types") or [])), key=rank_key)
    answers = [entry(m, "answer", f"answers {qt}", dtype, ctx) for m in answering]
    answers.sort(key=lambda a: not a["first_choice"])
    taken = {m.get("id") for m in answering}
    extensions = []
    for m in answering:                                     # 1. what the answering modules name as extensions
        for xid in m.get("extends") or []:
            x = by_id.get(xid)
            if x is not None and xid not in taken:
                taken.add(xid)
                extensions.append(entry(x, "extension", f"extends {m.get('id')}", dtype, ctx))
    for nb in NEIGHBOURS.get(qt, []):                       # 2. neighbouring question types, in table order
        for m in sorted((m for m in modules if nb in (m.get("question_types") or [])), key=rank_key):
            if m.get("id") not in taken:
                taken.add(m.get("id"))
                extensions.append(entry(m, "extension", f"neighbouring question: {nb}", dtype, ctx))
    fired = G.question_narrowing(question, project_question)
    out = {"question_type": qt, "data_type": dtype, "answers": answers, "extensions": extensions, "experimental": experimental,
           "narrowed_question": None}
    if fired:
        out["narrowed_question"] = {"rules": sorted(fired), "why": [f"{k}: {v}" for k, v in sorted(fired.items())],
                                    "written": str(question.get("narrowed_claim") or "").strip()}
    if not answers:
        out["note"] = (f"no module in the catalog answers {qt} yet; search skills/references/skill-index.tsv and "
                       "report a pack gap if nothing fits")
    elif all(a.get("needs") for a in answers):
        out["note"] = "No answer fits the recorded modality. Check the required inputs before selection."
    elif not any(a["first_choice"] for a in answers) and any(a["audit"]["blocks"] for a in answers):
        out["note"] = "No eligible answer. Review input gaps, assay requirements and evidence."
    elif any(a["status"] == "reference" for a in answers) and not any(a["first_choice"] for a in answers):
        out["note"] = "No first choice. Some examples are upstream only. Review source and terms."
    elif not any(a["first_choice"] for a in answers):
        out["note"] = ("no answering module has verified evidence yet; run tools/verify_evidence.py and check the "
                       "source before any of these is chosen")
    return out


def _line(e: dict) -> str:
    flags = ["confidence unknown until data and benchmark review"]
    if e["status"] == "stub":
        flags.append("no published code yet")
    elif e["evidence_level"] == "unverified":
        flags.append("evidence not verified")
    if e.get("needs"):
        flags.append("needs " + e["needs"])
    audit = e["audit"]
    flags.extend(audit["blocks"])
    if audit["unchecked"]:
        flags.append("manual input checks: " + ", ".join(audit["unchecked"]))
    flags.append("benchmark " + audit["benchmark_status"])
    tail = f" [{'; '.join(flags)}]" if flags else ""
    return f"  {e['id']} | {e['name']} | {e['evidence_level']} | {e['source']} | {e['answers']} ({e['why']}){tail}"


def render(s: dict, top: int) -> str:
    out = [f"Question type: {s['question_type']}" + (f"   Data: {s['data_type']}" if s["data_type"] else "")]
    nq = s.get("narrowed_question")
    if nq:
        out.append("Narrower question (the data cannot answer the question as asked):")
        out += ["  " + w for w in nq["why"]]
        out.append("  Written narrowed claim: " + (nq["written"] or "none yet"))
    for title, key in (("Methods that answer the question", "answers"), ("Methods that extend the work", "extensions")):
        rows = s[key]
        out.append(f"{title} ({len(rows)}; id | name | evidence | source | what it answers):")
        out += [_line(e) for e in rows[:top]] or ["  none"]
        if len(rows) > top:
            out.append(f"  ... {len(rows) - top} more in {OUT}")
    if s.get("experimental"):
        out.append("Experimental comparisons only")
        out.extend(_line(e) for e in s["experimental"])
    if s.get("note"):
        out.append("Note: " + s["note"])
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="BRA method suggester")
    ap.add_argument("--root", required=True)
    ap.add_argument("--catalog", default=str(CATALOG))
    ap.add_argument("--top", type=int, default=8, help="rows printed per list; the file holds them all")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    root = Path(a.root).expanduser().resolve()
    question = G.load(root, G.QUESTION_FILE)
    if question is None:
        print(f"bra_suggest: {G.QUESTION_FILE} is missing; run the question stage first", file=sys.stderr)
        return 2
    if question.get("question_type") not in G.QUESTION_TYPES:
        print(f"bra_suggest: question_type must be one of {list(G.QUESTION_TYPES)}", file=sys.stderr)
        return 1
    try:
        path = Path(a.catalog).expanduser()
        modules, version = M.read_catalog(path)
        ctx = M.context(root, modules)
        project = G.load(root, "bra/project.json") or {}
        s = suggest(question, modules, data_type(root, intake_only=True), str(project.get("question") or ""), ctx)
        s.update(data_type=data_type(root), assay_used=s["data_type"], date=G.today(), catalog_version=version, catalog_sha256=G.sha256(path),
                 inspection_issues=ctx["issues"], first_choice_scope="review_only")
    except (OSError, ValueError, AttributeError, TypeError, KeyError) as exc:
        print(f"bra_suggest: cannot evaluate inputs or catalog: {exc}", file=sys.stderr)
        return 2
    (root / OUT).write_text(json.dumps(s, indent=1) + "\n")
    print(json.dumps(s, indent=1) if a.json else render(s, max(a.top, 1)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
