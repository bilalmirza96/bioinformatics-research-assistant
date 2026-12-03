#!/usr/bin/env python3
"""seed_modules.py - create one BRA module folder per method of the single-cell methods registry.
Standard library only (Python 3.9+). Run once; kept in the repo as the record of how the modules began.

  python3 -I seed_modules.py [--registry <scseq_methods_registry.json>] [--modules <dir>] [--index <tsv>]
                             [--dry-run]

For each entry of the registry's `methods` list and its `tools_and_metrics` list it writes
modules/<id>/module.json and a MODULE.md stub. An existing module folder is never overwritten: it is skipped
and reported, so hand-finished modules are safe.

What is filled, and from where (registry text is a starting point, not evidence):
  kind            pointer when the registry names a pack_skill that exists in skill-index.tsv, else full.
                  A registry pack_skill that is NOT in the index makes a full module (a stub) and the bad
                  name is recorded in `notes`.
  evidence_level  always "unverified"; tools/verify_evidence.py sets it later from Crossref.
  question_types  from the stage, by STAGE_QUESTION_TYPES below.
  answers         the registry's when_to_use, on one line.
  package.url     the registry's package_url (may be empty); package.name is the registry name.
  paper, code_source, verified, benchmark.doi/finding   empty. No DOI is ever written from memory.
  benchmark.citation and the `registry` block   the registry's own words, kept as unverified provenance.
  author_decisions   AUTHOR_DECISIONS below (author decisions win over registry text).

Stage -> question types. The controlled list is in build_catalog.QUESTION_TYPES (plan section 2). Stages that
serve every question (storage, alignment, QC, normalization, agents) get an empty list, shown in the landscape
page as "any (supporting step)". Outcome, response and signature questions belong to the survival batch, which
is not in this registry.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_catalog as C  # noqa: E402

REGISTRY = (Path.home() / "Library/Mobile Documents/com~apple~CloudDocs/Claude/Claude_Research/templates/"
            "scseq-methods-system/scseq_methods_registry.json")

STAGE_QUESTION_TYPES = {
    "S00": [],                                                 # data infrastructure and storage
    "S01": [],                                                 # alignment, quantification, demultiplexing
    "S02": [],                                                 # QC, ambient RNA, doublets
    "S03": [],                                                 # normalization and feature selection
    "S04": ["cell_state_discovery"],                           # dimension reduction and clustering
    "S05": ["atlas_mapping"],                                  # batch correction, integration, query mapping
    "S06": ["cell_state_discovery", "atlas_mapping"],          # annotation and foundation-model embeddings
    "S07": ["differential_expression", "composition_change"],  # DE and differential abundance
    "S08": ["pathway_program"],                                # gene programs, pathway activity, GRNs
    "S09": ["trajectory_fate"],                                # trajectory, velocity, fate mapping
    "S10": ["cell_communication"],                             # cell-cell and metabolite communication
    "S11": ["clonal_cnv"],                                     # CNV, somatic mutations, clonal lineage
    "S12": ["perturbation_response"],                          # perturbation modelling
    "S13": ["multiomic_regulation"],                           # multi-omics (ATAC, CITE-seq, TCR/BCR, long read)
    "S14": ["spatial_niche"],                                  # spatial transcriptomics
    "S15": [],                                                 # agents and workflow orchestration
}

DOUBLETS_FIRST = ("Author decision 2026-11-29 (restated 2026-12-02, A2): doublet detection runs before SoupX or "
                  "DecontX; CellBender may run first on the raw droplet matrix. Enforced by BRA lint S16. This "
                  "overrides the pack order and any registry text that calls the order an open conflict.")
AUTHOR_DECISIONS = {mid: [DOUBLETS_FIRST] for mid in
                    ("soupx", "decontx", "cellbender", "scdblfinder", "scrublet", "doubletfinder", "solo_scvi")}


def one_line(text) -> str:
    return " ".join(str(text or "").split())


def str_list(value) -> list:
    return [one_line(x) for x in (value or []) if one_line(x)]


def module_from_registry(entry: dict, skill_names: set) -> dict:
    skill = entry.get("pack_skill") or None
    notes = ""
    if skill and skill not in skill_names:
        notes = (f"Registry pack_skill '{skill}' is not in skill-index.tsv; seeded as a full module (stub) "
                 "until published code is recorded.")
        skill = None
    stage = entry["stage_id"]
    if stage not in STAGE_QUESTION_TYPES:
        raise KeyError(f"{entry['id']}: stage {stage} has no row in STAGE_QUESTION_TYPES")
    mod = {
        "id": entry["id"],
        "name": one_line(entry["name"]),
        "kind": "pointer" if skill else "full",
        "stage_id": stage,
        "stage_name": one_line(entry["stage_name"]),
        "question_types": list(STAGE_QUESTION_TYPES[stage]),
        "answers": one_line(entry.get("when_to_use")),
        "extends": [],
        "input_contract": str_list(entry.get("input_contract")),
        "output_contract": str_list(entry.get("output_contract")),
        "contraindications": str_list(entry.get("contraindications")),
        "ecosystem": one_line(entry.get("ecosystem")),
        "package": {"name": one_line(entry["name"]), "url": one_line(entry.get("package_url")), "install": "",
                    "version_tested": ""},
        "paper": {"doi": "", "pmid": "", "title": "", "journal": "", "year": ""},
        "evidence_level": "unverified",
        "benchmark": {"doi": "", "finding": "", "citation": one_line(entry.get("benchmark_citation"))},
        "pack_skill": skill,
        "code_source": {"url": "", "licence": "", "retrieved": ""},
        "author_decisions": list(AUTHOR_DECISIONS.get(entry["id"], [])),
        "verified": {"by": "", "date": "", "how": ""},
    }
    if notes:
        mod["notes"] = notes
    mod["registry"] = {"sub_role": one_line(entry.get("sub_role")),
                       "evidence_tier": one_line(entry.get("evidence_tier")),
                       "evidence_status": one_line(entry.get("evidence_status")),
                       "source_url": one_line(entry.get("source_url"))}
    return mod


def module_md(mod: dict) -> str:
    def bullets(items: list) -> str:
        return "\n".join(f"- {x}" for x in items) if items else "- (none recorded)"

    if mod["kind"] == "pointer":
        how = (f"The code lives in the pack skill `{mod['pack_skill']}`. Invoke that skill; this page adds only "
               "the metadata BRA needs to suggest the method.")
    else:
        how = ("Stub. No code source, licence or paper is recorded yet, so BRA does not suggest or run this "
               "module. To finish it: record `code_source` (official vignette, tutorial or README), the "
               "licence and `paper.doi` in `module.json`, add `example.R` or `example.py`, then run "
               "`tools/verify_evidence.py` and `tools/build_catalog.py`.")
    parts = [
        f"# {mod['name']}", "", C.label_line(mod), "",
        f"Stage: {mod['stage_id']} {mod['stage_name']}. Ecosystem: {mod['ecosystem'] or 'not recorded'}. "
        f"Evidence level: {mod['evidence_level']}.", "",
        "## What it answers", "", mod["answers"] or "(not recorded)", "",
        "Question types: " + (", ".join(mod["question_types"]) or "any (supporting step)") + ".", "",
        "## Input contract", "", bullets(mod["input_contract"]), "",
        "## Output contract", "", bullets(mod["output_contract"]), "",
        "## When not to use", "", bullets(mod["contraindications"]), "",
    ]
    if mod["author_decisions"]:
        parts += ["## Author decisions (these win)", "", bullets(mod["author_decisions"]), ""]
    parts += [
        "## Evidence", "",
        "Not yet verified. The registry's own citation, kept as a lead only: "
        + (mod["benchmark"].get("citation") or "(none)") + ".", "",
        "## How to run", "", how, "",
        "## How to cite", "", "Not recorded until `paper.doi` is verified on Crossref.", "",
    ]
    if mod.get("notes"):
        parts += ["## Notes", "", mod["notes"], ""]
    return "\n".join(parts)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Seed BRA module folders from the single-cell methods registry.")
    ap.add_argument("--registry", type=Path, default=REGISTRY)
    ap.add_argument("--modules", type=Path, default=C.MODULES_DIR)
    ap.add_argument("--index", type=Path, default=C.SKILL_INDEX)
    ap.add_argument("--dry-run", action="store_true", help="report what would be written; write nothing")
    try:
        args = ap.parse_args(argv)
    except SystemExit:
        return 2
    try:
        reg = json.loads(args.registry.read_text(encoding="utf-8"))
        skill_names = C.load_skill_names(args.index)
    except (OSError, ValueError) as exc:
        print(f"[seed] cannot read inputs: {exc}")
        return 2
    entries = list(reg.get("methods", [])) + list(reg.get("tools_and_metrics", []))
    ids = [x["id"] for x in entries]
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    if dupes:
        print(f"[seed] duplicate ids in the registry: {', '.join(dupes)}")
        return 1
    created, skipped, unresolved = [], [], []
    for entry in entries:
        mod = module_from_registry(entry, skill_names)
        if mod.get("notes"):
            unresolved.append((mod["id"], entry.get("pack_skill")))
        folder = args.modules / mod["id"]
        if folder.exists():
            skipped.append(mod["id"])
            continue
        created.append(mod)
        if not args.dry_run:
            folder.mkdir(parents=True)
            (folder / "module.json").write_text(C.dump_json(mod), encoding="utf-8")
            (folder / "MODULE.md").write_text(module_md(mod), encoding="utf-8")
    n_ptr = sum(1 for m in created if m["kind"] == "pointer")
    verb = "would create" if args.dry_run else "created"
    print(f"[seed] registry entries: {len(entries)} ({len(reg.get('methods', []))} methods + "
          f"{len(reg.get('tools_and_metrics', []))} tools_and_metrics)")
    print(f"[seed] {verb} {len(created)} modules: {n_ptr} pointer, {len(created) - n_ptr} full (stub)")
    print(f"[seed] skipped {len(skipped)} existing folder(s)" + (": " + ", ".join(skipped) if skipped else ""))
    if unresolved:
        print(f"[seed] {len(unresolved)} registry pack_skill name(s) not in skill-index.tsv:")
        for mid, skill in unresolved:
            print(f"  {mid}: {skill}")
    else:
        print("[seed] every registry pack_skill name is in skill-index.tsv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
