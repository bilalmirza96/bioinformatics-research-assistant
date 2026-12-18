#!/usr/bin/env python3
"""bra_gate.py - the gates of the Bioinformatics Research Assistant (BRA). Standard library only.

A BRA project is a folder holding bra/project.json. Its state lives in bra/ (never specs/ or plans/, which
would make the CRA hooks treat it as a clinical project) and its results in Reports/OMICS_RESULTS_REGISTRY.json.

  python3 bra_gate.py init     --root <dir> --name <name> --question "<question>" --modality scrna|bulk-rna|...
  python3 bra_gate.py intake   --root <dir>          # check bra/intake.json (metadata read from source first)
  python3 bra_gate.py question --root <dir>          # check bra/question.json: can the data answer it (Q1-Q5)
  python3 bra_gate.py design   --root <dir>          # check bra/design.json against the intake and the question
  python3 bra_gate.py approve  --root <dir> [--stage question|design] --by "<name>" --quote "<the author's words>"
  python3 bra_gate.py status   --root <dir>          # exit 0 only when intake, question and design pass and
                                                     # the author approved the question and the design
  python3 bra_gate.py contrast --root <dir> <table.csv>   # post-QC contrast check; writes bra/contrast.json
  python3 bra_gate.py inspect  --root <dir> [--method <module id> ...]   # check bra/inspection.json (written
                                                     # by bra_inspect.py); with methods (or design.methods), block
                                                     # each method whose input contract needs a missing fact
  python3 bra_gate.py freeze   --root <dir> [--table <feature table>]   # survival stage: stamp the hash and
                                                     # time of the frozen feature in bra/feature_freeze.json
  python3 bra_gate.py survival --root <dir>          # check the frozen feature (F1-F6); read-only
  python3 bra_gate.py lint     --root <dir> <script> [<script> ...]   # analysis-script rigor checks
  python3 bra_gate.py report   --root <dir> <report.md>               # report and registry checks
  add --json to any check for machine output

Exit codes: 0 pass, 1 hard findings, 2 usage or file error. Warnings never fail a gate; they are printed and
must be answered in the report.

Why each check exists (lessons ported from CRA, ids kept):
  I2/I3  GSE195832: _1/_2 suffixes were read as tumor/normal; they are pre/post (rules/clinical-data.md)
  D3     L029 pseudoreplication: cells or timepoints counted as independent patients
  D7     L030 one patient dominating a cell pool in small cohorts
  S1     L033 random_state=42 on every stochastic call
  S2     research-protocol.md: QC filtering before normalization
  S3     L032 BH-FDR on every batch of p-values
  S4     L031 bootstrap CI on every AUROC
  S5     L029 / rules/clinical-data.md: paired designs need paired tests
  S6     L059 / L107 independent discovery first, taxonomy for reference scoring, never single genes or M1/M2
  S7     L061 GENIE: an off-panel gene is not-tested, not wild-type
  S8-S11 external review 2026-11-29 (Gemini audit kit), kept where the packs agree: S8 scVI-family models need
         raw counts (scvi-tools skill); S9 cell-level DE on the design comparison when the design says pseudobulk
         (L029); S10 tumour integration without a malignant split (warning); S11 cell-type proportions tested
         without a compositional method (warning; bio-single-cell-differential-abundance)
  S12-S15 scseq-methods-system review 2026-11-29, warnings: S12 no inference on UMAP/t-SNE coordinates;
         S13 foundation models need a simple baseline; S14 perturbation predictors need a linear baseline;
         S15 no deconvolution on raw 2 um spatial bins
  S16    author decision 2026-11-29: doublet detection before SoupX/DecontX (Meier et al., bioRxiv 2026,
         doi:10.64898/2026.10.13.758369); CellBender may run first. Overrides the bioSkills order.
  S17-S18 author directive A1 of 2026-12-02 (survival in BRA; Astra review C): S17 a cutoff searched against
         the outcome (surv_cutpoint, maxstat, cutp) is exploratory and must say so; S18 a Cox model needs a
         proportional-hazards check (warning)
  F1-F6  author directive A1; Astra review C ("make the handoff a scientific contract"): an omics feature is
         frozen in bra/feature_freeze.json (definition, units, denominator, aggregation, QC exclusions,
         discovery status, table hash) before any script reads an outcome column. A feature tuned with the
         outcome in view is not a prespecified feature
  R7     author directive 2026-11-28: every step the packs do not cover is reported as a pack gap
  D9     BRA-L002: read each tool's own docs and paper, show the benchmarks, and give a reason for every
         setting before the tool is used (doublet tools ran at defaults on author-filtered data, although
         the scDblFinder vignette advises dbr.sd = 1 for that case)
  D10    BRA-L002: every decision is logged for an independent reviewer
  Q1-Q5  expert upgrade 2026-12-02 (author directive A6; Astra review C, D2): the question is recorded and
         checked against the data before design. Q2 post-treatment specimens cannot predict; Q3 treated-only
         data cannot show differential benefit; Q4 a confirmatory aim needs an independent cohort; Q5 an
         outcome needs a time origin at or after specimen collection, or a landmark
  D11-D13 the design needs an approved question, carries the estimand (moved here from the report template)
         and sets the minimum patients per group for the contrast check
  C1-C5  Astra review D3: after QC the contrast is checked again on a patient-level table. Thousands of cells
         from one patient per arm do not rescue inference; a lost pair or site = group stops the analysis
  N0-N4  Astra review D6: what each input file is (counts or not, donor key, spatial bin size) is read from the
         file by bra_inspect.py and recorded as observed, declared or unknown, not assumed
  M0-M2  Astra review D6: a method is blocked only when its own input contract needs a fact the inspection
         lacks; the rest of the project goes on, and a descriptive alternative is named
  R8-R9  Astra review D7: a draft script is not a completed analysis. Every registry key needs a successful run
         receipt (bra/runs/, written by `bra_registry.py run`) for the script as it is now, and the report says
         for each result whether it was planned, ran and was verified
  R10-R11 Astra review C, D4 ("cap the claim and specify a falsifier"): each headline finding gets one table with
         its effect and CI, denominator, strongest alternative explanation, positive and negative control, claim
         ceiling (one of CLAIM_CEILINGS), the evidence level of each method, and the next decision. R11 warns on
         wording above the ceiling
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path

SEED = 42
UNITS = {"patient", "sample", "cell", "organism", "well"}
TEST_LEVELS = {"pseudobulk", "sample", "cell", "mixed_model", "none"}
MULTIPLICITY = {"BH", "BY", "holm", "bonferroni", "storey_q", "none_single_test"}
PAIRING = {"none", "paired", "longitudinal"}
REGISTRY = "Reports/OMICS_RESULTS_REGISTRY.json"
# Controlled list shared with modules/SCHEMA.md (module.json question_types) and tools/bra_suggest.py.
QUESTION_TYPES = ("cell_state_discovery", "composition_change", "differential_expression", "pathway_program",
                  "trajectory_fate", "cell_communication", "spatial_niche", "clonal_cnv", "perturbation_response",
                  "multiomic_regulation", "outcome_association", "response_prediction", "signature_validation",
                  "atlas_mapping")
AIMS = {"exploratory", "confirmatory"}
# "longitudinal": the same patients sampled at more than one of these timepoints (intake pairing)
TIMEPOINTS = {"pre-treatment", "on-treatment", "post-treatment", "longitudinal", "unknown"}
TREATMENT_ARMS = {"treated_only", "controlled", "not_applicable"}
ESTIMAND_KEYS = ("comparison", "unit", "population", "endpoint")
MIN_PATIENTS = 3                                             # default of design.min_patients_per_group
CONTRAST_LEVELS = {"pseudobulk", "mixed_model", "patient"}   # test levels whose results need a passing contrast
MAX_DEPTH = 8


# ----------------------------------------------------------------------------------------------- helpers
class Findings:
    def __init__(self) -> None:
        self.hard: list[str] = []
        self.warn: list[str] = []

    def h(self, code: str, msg: str) -> None:
        self.hard.append(f"{code}: {msg}")

    def w(self, code: str, msg: str) -> None:
        self.warn.append(f"{code}: {msg}")

    def emit(self, title: str, as_json: bool) -> int:
        if as_json:
            print(json.dumps({"gate": title, "hard": self.hard, "warn": self.warn}, indent=1))
        else:
            print(f"[{title}] {'PASS' if not self.hard else 'FAIL'} ({len(self.hard)} hard, {len(self.warn)} warn)")
            for x in self.hard:
                print("  HARD " + x)
            for x in self.warn:
                print("  warn " + x)
        return 1 if self.hard else 0


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def find_root(start: str | Path) -> Path | None:
    d = Path(start).expanduser().resolve()
    if d.is_file():
        d = d.parent
    for _ in range(MAX_DEPTH):
        if (d / "bra" / "project.json").is_file():
            return d
        if d.parent == d:
            return None
        d = d.parent
    return None


def load(root: Path, rel: str) -> dict | None:
    p = root / rel
    if not p.is_file():
        return None
    try:
        doc = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"bra_gate: {rel} is not valid JSON: {exc}") from exc
    return doc if isinstance(doc, dict) else None


def today() -> str:
    return dt.date.today().isoformat()


# ----------------------------------------------------------------------------------------------- init
def cmd_init(a) -> int:
    root = Path(a.root).expanduser().resolve()
    for sub in ("bra/approvals", "data/raw", "data/processed", "scripts", "Reports", "figures"):
        (root / sub).mkdir(parents=True, exist_ok=True)
    pj = root / "bra" / "project.json"
    if pj.exists():
        print(f"bra_gate: {pj} already exists; left unchanged")
        return 0
    pj.write_text(json.dumps({"name": a.name, "question": a.question, "modality": a.modality,
                              "created": today(), "bra_version": "0.4.0"}, indent=1) + "\n")
    for rel, doc in (("bra/intake.json", INTAKE_TEMPLATE), ("bra/question.json", QUESTION_TEMPLATE),
                     ("bra/design.json", DESIGN_TEMPLATE)):
        if not (root / rel).exists():
            (root / rel).write_text(json.dumps(doc, indent=1) + "\n")
    if not (root / "bra/decisions.md").exists():
        (root / "bra/decisions.md").write_text(DECISIONS_TEMPLATE)
    print(f"initialised BRA project at {root}")
    return 0


INTAKE_TEMPLATE = {
    "datasets": [{"id": "D1", "accession": "", "metadata_source": "", "organism": "", "assay": "",
                  "raw_files": [{"path": "data/raw/...", "sha256": "", "copied_from": ""}]}],
    "samples": [{"sample_id": "", "dataset": "D1", "patient_id": "", "condition": "", "timepoint": "",
                 "tissue": "", "batch": "", "label_source": ""}],
    "pairing": "none",
    "metadata_verified": False,
    # I7: a placeholder value ("not stated", "unknown") needs an entry here, with the source that was searched
    "label_exceptions": [],   # [{"sample_id": "", "field": "", "source": "", "reason": ""}]
}
QUESTION_TEMPLATE = {
    "decision": "",            # what the author would do differently if the answer is yes
    "aim": "",                 # exploratory | confirmatory
    "question_type": "",       # one of QUESTION_TYPES
    "population": "", "specimen": "",
    "timepoint": "",           # pre-treatment | on-treatment | post-treatment | longitudinal | unknown
    "comparison": "", "endpoint": "",
    "time_origin": "",         # outcome endpoints only: diagnosis, treatment start, surgery, specimen collection
    "unit_of_inference": "",   # one of UNITS
    "smallest_effect": "",
    "treatment_arms": "",      # treated_only | controlled | not_applicable
    # written only when a rule asks for them
    "narrowed_claim": "",      # Q2, Q3, Q5: the narrower claim the data can support
    "validation_cohort": "", "no_validation_reason": "",   # Q4
    "landmark": "",            # Q5
    # outcome questions only: names of the clinical columns that hold time, event or response. The feature
    # freeze (F1-F6) uses them to tell which scripts read outcomes. Names only; read no values yet
    "outcome_columns": [],
}
DESIGN_TEMPLATE = {
    "question": "", "exploratory": False,
    # D12: the estimand, copied from the approved bra/question.json; the report reuses it
    "estimand": {"comparison": "", "unit": "", "population": "", "endpoint": ""},
    "min_patients_per_group": MIN_PATIENTS,   # D13; read by the post-QC contrast check
    "unit_of_analysis": "patient", "test_level": "pseudobulk",
    "comparison": {"variable": "condition", "groups": ["", ""]},
    "paired": False, "multiple_testing": "BH", "seed": SEED,
    "small_cohort_sensitivity": {"leave_one_patient_out": False, "dominance_check": True},
    "validation": {"type": "none", "datasets": [], "reason": ""},
    "justification": "",
    # D9 (BRA-L002): one entry per tool, filled from its authors' docs and paper and from the benchmarks
    "tools": [{"name": "", "version": "", "task": "", "author_docs": [""], "paper": "",
               "benchmarks": [{"source": "", "independent": True, "finding": ""}],
               "settings": {"<parameter>": {"value": "", "reason": ""}}}],
    "decision_log": "bra/decisions.md",   # D10 (BRA-L002)
    # optional (D14): module ids from skills/references/methods-catalog.json that the analysis plans to run;
    # `bra_gate.py inspect` checks each one's input contract against bra/inspection.json
    "methods": [],
    # D15 (warning only): for each headline result, a crosscheck pair from skills/references/crosscheck-pairs.json,
    # or the reason none exists. Plan 2026-12-17 step 6; a reason is allowed, silence is not.
    "second_implementation": [{"result": "", "pair": "", "none_reason": ""}],
}
DECISIONS_TEMPLATE = """# Decision log

One entry per decision about a tool, a setting, a threshold or a label (BRA D10).
An independent bioinformatician fills the reviewer fields before submission.

## D-YYYY-MM-DD-01: <title>

| Field | Content |
|---|---|
| Question | |
| Options | |
| Evidence | Author docs, paper, benchmarks, files |
| Decision | |
| Author's words | The exact quote |
| Tool and settings | Versions; each setting with its reason |
| Code | Repo, path, commit |
| Outputs | |
| Status | proposed, approved, applied, or stopped |
| Reviewer | |
| Reviewer verdict | |
"""


# ----------------------------------------------------------------------------------------------- intake
FILENAME_ONLY = re.compile(r"^[\w.\-]+$")
# I7 (BRA-L003, 2026-12-02): a placeholder word is a missing value, not a label. In the metastatic atlas, 18
# libraries reached a finished QC with cancer of origin "not stated", because every check only tested presence.
# Whole-value match, case-insensitive. "unknown primary" and "none" (e.g. no treatment) are real values and pass.
PLACEHOLDER = re.compile(r"^(nan|na|n/a|null|not stated|not reported|unknown|unclear|missing|tbd|\?|-|"
                         r"not labell?ed.*|other distant site|organ other)$", re.I)


def is_placeholder(v) -> bool:
    return v is not None and bool(PLACEHOLDER.match(str(v).strip()))


def check_intake(root: Path) -> Findings:
    F = Findings()
    doc = load(root, "bra/intake.json")
    if doc is None:
        F.h("I0", "bra/intake.json is missing")
        return F
    datasets = doc.get("datasets") or []
    samples = doc.get("samples") or []
    if not datasets:
        F.h("I0", "no datasets listed")
    ids = set()
    for d in datasets:
        did = d.get("id") or "?"
        ids.add(did)
        src = str(d.get("metadata_source") or "").strip()
        if not src:
            F.h("I1", f"dataset {did}: metadata_source is empty (name the GEO series matrix, deposit file or URL read)")
        elif FILENAME_ONLY.match(src) and not (root / src).exists() and not src.upper().startswith(("GSE", "GSM", "E-", "PRJ")):
            F.h("I1", f"dataset {did}: metadata_source '{src}' is neither a URL, an accession nor a file in the project")
        for rf in d.get("raw_files") or []:
            p = str(rf.get("path") or "")
            if not p or p.endswith("..."):
                F.h("I4", f"dataset {did}: a raw_files entry has no path")
                continue
            if "/Datasets/" in p or p.startswith("Datasets/"):
                F.h("I4", f"dataset {did}: {p} points into Datasets/; copy it into data/raw/ first (L143)")
            fp = (root / p) if not Path(p).is_absolute() else Path(p)
            want = str(rf.get("sha256") or "")
            if not want:
                F.h("I4", f"dataset {did}: {p} has no sha256")
            elif fp.is_file() and sha256(fp) != want:
                F.h("I4", f"dataset {did}: {p} sha256 differs from the intake record (file changed since intake)")
            elif not fp.exists():
                F.w("I4", f"dataset {did}: {p} not found on disk (external drive unplugged?)")
    if not samples:
        F.h("I0", "no samples listed")
    excused = {(str(e.get("sample_id")), str(e.get("field"))) for e in doc.get("label_exceptions") or []
               if str(e.get("source") or "").strip()}
    for s in samples:
        sid = s.get("sample_id") or "?"
        for k, v in s.items():
            if k != "label_source" and is_placeholder(v) and (str(sid), k) not in excused:
                F.h("I7", f"sample {sid}: {k} = '{v}' is a placeholder, not a label. Read the value from the paper or "
                          f"deposit, or add a label_exceptions entry with its source (BRA-L003)")
        if not s.get("patient_id"):
            F.h("I2", f"sample {sid}: patient_id is empty (the unit of independence must be known)")
        if not str(s.get("label_source") or "").strip():
            F.h("I3", f"sample {sid}: label_source is empty (which metadata field or file says what this sample is)")
        elif re.search(r"\b(file ?name|suffix|_1|_2|naming convention)\b", str(s.get("label_source")), re.I):
            F.h("I3", f"sample {sid}: label taken from a filename convention; read it from the deposited metadata (GSE195832)")
        if s.get("dataset") and s.get("dataset") not in ids:
            F.h("I0", f"sample {sid}: dataset '{s.get('dataset')}' is not in datasets")
    pairing = doc.get("pairing")
    if pairing not in PAIRING:
        F.h("I5", f"pairing must be one of {sorted(PAIRING)}")
    elif pairing != "none":
        per = {}
        for s in samples:
            per.setdefault(s.get("patient_id"), []).append(s)
        singles = [p for p, v in per.items() if len(v) < 2]
        if singles:
            F.w("I5", f"pairing is '{pairing}' but {len(singles)} patient(s) have one sample: {singles[:5]}")
    if doc.get("metadata_verified") is not True:
        F.h("I6", "metadata_verified is not true: read the GEO/deposit metadata and confirm sample identity before any code")
    return F


# ----------------------------------------------------------------------------------------------- question
QUESTION_FILE = "bra/question.json"
PREDICTION_TYPES = {"response_prediction", "outcome_association"}
OUTCOME_TYPES = {"response_prediction", "outcome_association", "signature_validation"}
BENEFIT_WORDS = re.compile(r"\b(predict\w*|benefit\w*|efficacy)\b", re.I)
OUTCOME_WORDS = re.compile(r"\b(surviv\w*|OS|PFS|DFS|RFS|EFS|recurren\w*|relapse\w*|death|mortality|progression|"
                           r"time[- ]to[- ]\w+)\b", re.I)
ASSOCIATION = re.compile(r"\bassociat", re.I)
# Q5: a time origin that lies before treatment ends. A specimen taken on or after treatment is then collected
# after the clock starts, so its feature was not known at the origin (immortal-time error).
EARLY_ORIGIN = re.compile(r"diagnos|baseline|enrol|randomi[sz]|treatment[ _]start|start of|initiat|first dose|"
                          r"pre[- ]?treatment|before treatment", re.I)


def _txt(doc: dict, key: str) -> str:
    return str(doc.get(key) or "").strip()


def norm_text(s) -> str:
    return re.sub(r"\s+", " ", str(s or "")).strip().lower()


def question_narrowing(q: dict, project_question: str = "") -> dict:
    """Which answerability rules fire for this question, each with the narrower question the data can answer.
    A rule fires on the facts of the question, whether or not narrowed_claim is already written; check_question
    turns a fired rule into a hard finding only while the narrowed claim (or landmark) is missing."""
    out = {}
    qt, tp, arms = q.get("question_type"), q.get("timepoint"), q.get("treatment_arms")
    claim_text = " ".join([_txt(q, "decision"), _txt(q, "comparison"), _txt(q, "endpoint"), project_question])
    if qt in PREDICTION_TYPES and (tp == "post-treatment" or (tp == "unknown" and qt == "response_prediction")):
        out["Q2"] = ("the specimens are " + ("post-treatment" if tp == "post-treatment" else "of unknown timing")
                     + ", so a feature measured in them was not known before treatment and cannot predict its "
                     "result. Complete responders leave no tumour to sample and patients who never reached "
                     "resection are absent. Narrower question: is the feature associated with the endpoint among "
                     "the sampled post-treatment specimens? Or look for public pre-treatment biopsies with "
                     "response follow-up")
    if arms == "treated_only" and (qt == "response_prediction" or BENEFIT_WORDS.search(claim_text)):
        out["Q3"] = ("every patient was treated, so the data cannot show differential benefit against another "
                     "treatment or none. Narrower question: is the feature associated with the endpoint among "
                     "treated patients (association only)?")
    if _is_outcome(q) and tp in ("on-treatment", "post-treatment") and EARLY_ORIGIN.search(_txt(q, "time_origin")):
        out["Q5"] = (f"the specimen is {tp} but time starts at '{_txt(q, 'time_origin')}', before the feature "
                     "existed. Narrower question: start the clock at specimen collection (a landmark analysis) "
                     "among patients alive and sampled then")
    return out


def _is_outcome(q: dict) -> bool:
    return q.get("question_type") in OUTCOME_TYPES or bool(OUTCOME_WORDS.search(_txt(q, "endpoint")))


def check_question(root: Path) -> Findings:
    F = Findings()
    q = load(root, QUESTION_FILE)
    if q is None:
        F.h("Q1", f"{QUESTION_FILE} is missing (question stage: skills/internal/question/SKILL.md)")
        return F
    # Q1 required fields and controlled lists
    for key in ("decision", "population", "specimen", "comparison", "endpoint"):
        if not _txt(q, key):
            F.h("Q1", f"{key} is empty")
        elif is_placeholder(q.get(key)):
            F.h("Q1", f"{key} = '{q.get(key)}' is a placeholder, not an answer")
    for key, allowed in (("aim", AIMS), ("question_type", set(QUESTION_TYPES)), ("timepoint", TIMEPOINTS),
                         ("unit_of_inference", UNITS), ("treatment_arms", TREATMENT_ARMS)):
        if q.get(key) not in allowed:
            F.h("Q1", f"{key} must be one of {sorted(allowed)}")
    if not _txt(q, "smallest_effect"):
        if q.get("aim") == "confirmatory":
            F.h("Q1", "smallest_effect is empty: a confirmatory aim names the smallest effect worth following")
        else:
            F.w("Q1", "smallest_effect is empty; say what size of effect would be worth following up")
    if q.get("timepoint") == "unknown":
        F.w("Q1", "timepoint is unknown: no claim about prediction or change over treatment can be made")
    # Q2, Q3, Q5: the data cannot answer the question as asked; a written narrower claim is required
    project = load(root, "bra/project.json") or {}
    fired = question_narrowing(q, _txt(project, "question"))
    narrowed = _txt(q, "narrowed_claim")
    if "Q2" in fired and not narrowed:
        F.h("Q2", fired["Q2"] + ". Write the claim the author accepts in narrowed_claim")
    if "Q3" in fired:
        if not narrowed:
            F.h("Q3", fired["Q3"] + " Write it in narrowed_claim")
        elif not ASSOCIATION.search(narrowed):
            F.h("Q3", "treated-only data: narrowed_claim must say the result is an association only")
    # Q4 confirmatory needs an independent cohort or a reason
    if q.get("aim") == "confirmatory" and not _txt(q, "validation_cohort") and not _txt(q, "no_validation_reason"):
        F.h("Q4", "a confirmatory aim needs validation_cohort (an independent cohort) or no_validation_reason")
    # Q5 outcome endpoints need a time origin at or after specimen collection
    if _is_outcome(q):
        if not _txt(q, "time_origin") or is_placeholder(q.get("time_origin")):
            F.h("Q5", "an outcome endpoint needs time_origin (diagnosis, treatment start, surgery or specimen "
                      "collection)")
        elif "Q5" in fired and not _txt(q, "landmark") and not narrowed:
            F.h("Q5", fired["Q5"] + ". Write landmark or narrowed_claim")
        elif q.get("timepoint") == "unknown":
            F.w("Q5", "timepoint is unknown, so the specimen cannot be placed before or after the time origin")
    return F


# ----------------------------------------------------------------------------------------------- design
def crosscheck_pairs() -> set:
    try:
        return set(json.loads((CATALOG.parent / "crosscheck-pairs.json").read_text(encoding="utf-8"))["pairs"])
    except (OSError, ValueError, KeyError):
        return set()


def check_second_implementation(F: Findings, doc: dict) -> None:
    """D15 (warnings): each planned headline result names a crosscheck pair or the reason none exists."""
    entries = [e for e in doc.get("second_implementation") or [] if isinstance(e, dict)
               and any(str(v).strip() for v in e.values())]
    if not entries:
        F.w("D15", "second_implementation is empty: for each headline result name a crosscheck pair "
                   "(skills/references/crosscheck-pairs.json) or the reason none exists")
        return
    pairs = crosscheck_pairs()
    for e in entries:
        name = str(e.get("result") or "").strip() or "an entry"
        pair, reason = str(e.get("pair") or "").strip(), str(e.get("none_reason") or "").strip()
        if not str(e.get("result") or "").strip():
            F.w("D15", "second_implementation: every entry names the result it covers")
        if pair and pairs and pair not in pairs:
            F.w("D15", f"second_implementation for {name}: '{pair}' is not a pair in crosscheck-pairs.json")
        elif not pair and len(reason) < 8:
            F.w("D15", f"second_implementation for {name}: give a pair or a reason none exists")


def check_design(root: Path) -> Findings:
    F = Findings()
    doc = load(root, "bra/design.json")
    intake = load(root, "bra/intake.json") or {}
    if doc is None:
        F.h("D0", "bra/design.json is missing")
        return F
    if not str(doc.get("question") or "").strip():
        F.h("D0", "question is empty")
    if doc.get("seed") != SEED:
        F.h("D1", f"seed must be {SEED} (L033)")
    mt = doc.get("multiple_testing")
    if mt not in MULTIPLICITY:
        F.h("D2", f"multiple_testing must be one of {sorted(MULTIPLICITY)} (L032)")
    unit, level = doc.get("unit_of_analysis"), doc.get("test_level")
    if unit not in UNITS:
        F.h("D3", f"unit_of_analysis must be one of {sorted(UNITS)}")
    if level not in TEST_LEVELS:
        F.h("D3", f"test_level must be one of {sorted(TEST_LEVELS)}")
    if unit in {"patient", "sample", "organism"} and level == "cell" and not str(doc.get("justification") or "").strip():
        F.h("D3", f"unit is '{unit}' but tests are at cell level: pseudoreplication (L029). Use pseudobulk or a "
                  "mixed model, or write a justification")
    comp = doc.get("comparison") or {}
    var, groups = comp.get("variable"), [g for g in comp.get("groups") or [] if g != ""]
    samples = intake.get("samples") or []
    if level != "none":
        if not var or len(groups) < 2:
            F.h("D4", "comparison needs a variable and at least two groups (or test_level 'none' for descriptive work)")
        else:
            present = {str(s.get(var)) for s in samples}
            missing = [g for g in groups if str(g) not in present]
            if missing:
                F.h("D4", f"groups {missing} do not appear in intake samples[].{var}")
            pat_by_group = {g: {s.get("patient_id") for s in samples if str(s.get(var)) == str(g)} for g in groups}
            for g, pats in pat_by_group.items():
                n = len(pats - {None, ""})
                if n < 2:
                    F.h("D5", f"group '{g}' has {n} independent {unit or 'unit'}(s); no inference is possible")
                elif n < 3:
                    F.w("D5", f"group '{g}' has only {n} independent units; report as exploratory")
    pairing = intake.get("pairing", "none")
    if bool(doc.get("paired")) != (pairing != "none"):
        F.h("D6", f"design.paired={doc.get('paired')} but intake pairing is '{pairing}'")
    n_pat = len({s.get("patient_id") for s in samples} - {None, ""})
    sc = doc.get("small_cohort_sensitivity") or {}
    if 0 < n_pat <= 6 and not sc.get("leave_one_patient_out"):
        F.h("D7", f"{n_pat} patients: set small_cohort_sensitivity.leave_one_patient_out true (L030)")
    val = doc.get("validation") or {}
    if val.get("type") in (None, "", "none") and not doc.get("exploratory") and not str(val.get("reason") or "").strip():
        F.w("D8", "no validation dataset and not marked exploratory; say why in validation.reason")
    check_tools(doc, F)
    check_estimand(root, doc, F)
    mp = doc.get("min_patients_per_group", MIN_PATIENTS)
    if not isinstance(mp, int) or isinstance(mp, bool) or mp < 2:
        F.h("D13", f"min_patients_per_group must be a whole number of at least 2 (default {MIN_PATIENTS})")
    methods = doc.get("methods", [])
    if not isinstance(methods, list) or any(not isinstance(m, str) or not m.strip() for m in methods):
        F.h("D14", "methods must be a list of module ids from skills/references/methods-catalog.json (or [])")
    elif methods:
        known = load_catalog()
        for m in methods:
            if known and m not in known:
                F.w("D14", f"methods: '{m}' is not a module id in the methods catalog")
    check_second_implementation(F, doc)
    log = str(doc.get("decision_log") or "").strip()
    if not log or not (root / log).is_file():
        F.h("D10", "decision_log must name an existing file (bra/decisions.md): log every decision for an "
                   "independent reviewer (BRA-L002)")
    return F


def check_estimand(root: Path, doc: dict, F: Findings) -> None:
    """D11: design starts from an approved question. D12: the design carries the estimand (comparison, unit,
    population, endpoint), copied from bra/question.json; the report reuses it instead of asking again."""
    if check_question(root).hard or check_question_approval(root).hard:
        F.h("D11", "design needs an approved question: run `bra_gate.py question`, then record the author's "
                   "words with `bra_gate.py approve --stage question`")
    q = load(root, QUESTION_FILE) or {}
    est = doc.get("estimand") if isinstance(doc.get("estimand"), dict) else {}
    for key in ESTIMAND_KEYS:
        if not _txt(est, key):
            F.h("D12", f"estimand.{key} is empty; copy it from {QUESTION_FILE}")
    if not q:
        return
    for key, qkey in (("comparison", "comparison"), ("population", "population"), ("endpoint", "endpoint"),
                      ("unit", "unit_of_inference")):
        if _txt(est, key) and _txt(q, qkey) and norm_text(est.get(key)) != norm_text(q.get(qkey)):
            F.h("D12", f"estimand.{key} = '{est.get(key)}' differs from question {qkey} = '{q.get(qkey)}'; "
                       "change the question (and ask the author again) or copy it")
    if _txt(est, "unit") and doc.get("unit_of_analysis") in UNITS and est.get("unit") != doc.get("unit_of_analysis"):
        F.h("D12", f"estimand.unit = '{est.get('unit')}' but unit_of_analysis = '{doc.get('unit_of_analysis')}'")
    if q.get("aim") in AIMS and bool(doc.get("exploratory")) != (q.get("aim") == "exploratory"):
        F.h("D12", f"design.exploratory = {bool(doc.get('exploratory'))} but the question's aim is '{q.get('aim')}'")


def check_tools(doc: dict, F: Findings) -> None:
    """D9 (BRA-L002): each tool is chosen from its authors' docs, its paper and the benchmarks, and every
    setting has a reason for these data. A default is a setting too: write its value and why it fits."""
    tools = [t for t in doc.get("tools") or [] if isinstance(t, dict) and str(t.get("name") or "").strip()]
    if not tools:
        F.h("D9", "tools is empty: list every tool with its docs, paper, benchmarks and settings (BRA-L002)")
        return
    for t in tools:
        name = t["name"]
        for key in ("version", "task", "paper"):
            if not str(t.get(key) or "").strip():
                F.h("D9", f"tool '{name}': {key} is empty")
        if not [d for d in t.get("author_docs") or [] if str(d).strip()]:
            F.h("D9", f"tool '{name}': author_docs is empty; read the authors' docs or vignette first")
        bench = [b for b in t.get("benchmarks") or [] if isinstance(b, dict) and str(b.get("source") or "").strip()]
        if not bench:
            F.h("D9", f"tool '{name}': no benchmark; find one and show it to the author before selection")
        elif any(b.get("independent") is True and
                 (len(str(b["source"]).strip()) < 4 or not isinstance(b.get("finding"), str)
                  or not b["finding"].strip()) for b in bench):
            F.h("D9", f"tool '{name}': give an identifiable independent benchmark source and finding")
        elif not any(b.get("independent") is True for b in bench):
            F.w("D9", f"tool '{name}': only the authors' own benchmark; tell the author")
        settings = t.get("settings") or {}
        if not settings:
            F.h("D9", f"tool '{name}': settings is empty; give each setting, defaults included, with a reason")
        for k, v in settings.items():
            reason = v.get("reason") if isinstance(v, dict) else None
            if str(k).startswith("<") or not str(reason or "").strip():
                F.h("D9", f"tool '{name}': setting '{k}' has no reason for these data")


# ----------------------------------------------------------------------------------------------- approval
APPROVAL = "bra/approvals/design.json"
APPROVED_FILES = ("bra/intake.json", "bra/design.json")
QUESTION_APPROVAL = "bra/approvals/question.json"
QUESTION_APPROVED_FILES = (QUESTION_FILE,)


def cmd_approve(a) -> int:
    root = Path(a.root).expanduser().resolve()
    stage = getattr(a, "stage", "design") or "design"
    checks = (check_intake(root), check_question(root)) if stage == "question" else \
        (check_intake(root), check_design(root))
    for chk in checks:
        if chk.hard:
            print("bra_gate: cannot record approval; fix the hard findings first:")
            for x in chk.hard:
                print("  " + x)
            return 1
    if len(a.quote.strip()) < 3:
        print("bra_gate: --quote must hold the author's approving words, copied exactly")
        return 2
    files, dest = (QUESTION_APPROVED_FILES, QUESTION_APPROVAL) if stage == "question" else (APPROVED_FILES, APPROVAL)
    rec = {"stage": stage, "by": a.by, "quote": a.quote, "date": today(),
           "files": {rel: sha256(root / rel) for rel in files}}
    (root / "bra" / "approvals").mkdir(parents=True, exist_ok=True)
    (root / dest).write_text(json.dumps(rec, indent=1) + "\n")
    what = "the question" if stage == "question" else "intake or design"
    print(f"approval recorded in {dest}; any later edit to {what} reopens it")
    return 0


def check_question_approval(root: Path) -> Findings:
    F = Findings()
    rec = load(root, QUESTION_APPROVAL)
    if rec is None:
        F.h("QA1", "the question is not approved by the author (bra_gate.py approve --stage question --quote ...)")
        return F
    for rel in QUESTION_APPROVED_FILES:
        p = root / rel
        if not p.is_file() or (rec.get("files") or {}).get(rel) != sha256(p):
            F.h("QA2", f"{rel} changed after approval on {rec.get('date')}; ask the author to approve again")
    return F


def check_approval(root: Path) -> Findings:
    F = Findings()
    rec = load(root, APPROVAL)
    if rec is None:
        F.h("A1", "design is not approved by the author (bra_gate.py approve --quote ...)")
        return F
    for rel, want in (rec.get("files") or {}).items():
        p = root / rel
        if not p.is_file() or sha256(p) != want:
            F.h("A2", f"{rel} changed after approval on {rec.get('date')}; ask the author to approve again")
    if set(rec.get("files") or {}) != set(APPROVED_FILES):
        F.h("A2", "approval record does not cover intake and design")
    return F


def check_status(root: Path) -> Findings:
    """Every gate that must pass before analysis scripts run, in stage order: intake, question (and the
    author's approval of it), design (and the author's approval of it). For an outcome question
    (outcome_association, response_prediction, signature_validation) the frozen feature is checked too."""
    F = Findings()
    for chk in (check_intake(root), check_question(root), check_question_approval(root), check_design(root),
                check_approval(root), freeze_for_status(root)):
        F.hard += chk.hard
        F.warn += chk.warn
    return F


def cmd_status(a) -> int:
    return check_status(Path(a.root).expanduser().resolve()).emit("status", a.json)


# ----------------------------------------------------------------------------------------------- contrast
CONTRAST_FILE = "bra/contrast.json"
CONTRAST_FIXED = ("sample", "patient", "group", "pair_id", "site", "batch", "regimen", "study")
CONTRAST_FACTORS = ("site", "batch", "regimen", "study")


def _contrast_rows(table: Path, F: Findings) -> tuple[list[dict], list[str]]:
    """Rows of the patient-level table and its target cell-type columns (every column that is not fixed)."""
    try:
        with open(table, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            cols = [c.strip() for c in (reader.fieldnames or [])]
            if len(set(cols)) != len(cols) or not all(cols):
                F.h("C0", "empty or duplicate column name in the contrast table")
                return [], []
            rows = []
            for r in reader:
                if None in r or None in r.values():
                    F.h("C0", f"line {reader.line_num}: row width differs from header")
                    return [], []
                rows.append({k.strip(): v.strip() for k, v in r.items()})
    except (OSError, csv.Error, UnicodeDecodeError) as exc:
        F.h("C0", f"cannot read {table.name}: {exc}")
        return [], []
    for need in ("sample", "patient", "group"):
        if need not in cols:
            F.h("C0", f"column '{need}' is missing (columns: sample, patient, group, pair_id, site, batch, regimen, "
                      "then one column of cells after QC per target cell type)")
    targets = [c for c in cols if c and c not in CONTRAST_FIXED]
    if not targets:
        F.h("C0", "no target cell-type column: add one column of cells after QC per target cell type")
    if not rows:
        F.h("C0", "the table has no rows")
    for i, r in enumerate(rows, 2):
        for t in targets:
            try:
                if not re.fullmatch(r"[0-9]+(?:[.]0+)?", r[t]):
                    raise ValueError
                count = int(r[t].split(".")[0])
                if count > 2**63 - 1:
                    raise ValueError
                r[t] = count
            except ValueError:
                F.h("C0", f"line {i}: {t} = '{r.get(t)}' must be a nonnegative whole cell count within signed 64-bit range")
                r[t] = 0
        for need in ("sample", "patient", "group"):
            if need in cols and not r.get(need):
                F.h("C0", f"line {i}: {need} is empty")
    return rows, targets


def _study_support(rows, target, groups, eligible_pairs, minimum, F):
    """Screen connectivity for group + study after target filtering, not arbitrary model rank."""
    counts = {}
    for row in rows:
        if not row.get(target) or (eligible_pairs is not None and row.get("pair_id") not in eligible_pairs):
            continue
        counts.setdefault(row["study"], {}).setdefault(row["group"], set()).add(row["patient"])
    patients = {s: {g: len(arms.get(g, ())) for g in groups} for s, arms in sorted(counts.items())}
    # Groups observed in the same study are connected. A path permits indirect comparison
    # under an additive study model. No path means at least one group contrast is aliased.
    components = [{g} for g in groups]
    supported = {g: 0 for g in groups}
    mixed = []
    for study, arms in counts.items():
        if len(arms) < 2:
            continue
        mixed.append(study)
        for group, ids in arms.items():
            supported[group] += len(ids)
        overlap = [c for c in components if not c.isdisjoint(arms)]
        components = [c for c in components if c.isdisjoint(arms)] + [set().union(*overlap)]
    if len(components) > 1:
        F.h("C3", f"{target}: disconnected groups after filtering. Study-adjusted comparison "
            "across components is not estimable. Restrict the contrast to supported groups.")
    elif len(groups) > 1:
        if len(mixed) == 1:
            F.w("C3", f"{target}: only one study supports within-study comparisons. "
                "Do not claim independent replication.")
        if len(mixed) < len(counts) or any(len(arms) < len(groups) for arms in counts.values()):
            F.w("C3", f"{target}: partial study overlap. Check direct support for each comparison "
                "and sensitivity to removing each study.")
        if min(supported.values()) < minimum:
            F.w("C3", f"{target}: fewer than {minimum} patients in at least one arm in studies "
                "with within-study comparisons. Review the effective sample size.")
    return {"patients": patients, "components": sorted(sorted(c) for c in components),
            "mixed_studies": sorted(mixed), "patients_in_mixed_studies": supported}


def contrast_findings(rows: list[dict], targets: list[str], design: dict) -> tuple[Findings, dict]:
    """C1-C5 on the post-QC patient-level table. Returns the findings and a per-target summary."""
    F = Findings()
    mp = design.get("min_patients_per_group", MIN_PATIENTS)
    mp = mp if isinstance(mp, int) and not isinstance(mp, bool) and mp >= 2 else MIN_PATIENTS
    comp = design.get("comparison") or {}
    declared = [str(g) for g in comp.get("groups") or [] if g != ""]
    in_table = sorted({r["group"] for r in rows if r.get("group")})
    groups = declared or in_table
    if len(set(groups)) != len(groups) or len(groups) < 2:
        F.h("C0", "contrast requires at least two distinct groups without duplicate labels")
        return F, {}
    if "complete_pairs" in groups:
        F.h("C0", "group label 'complete_pairs' is reserved for the paired summary")
        return F, {}
    if any("study" in r for r in rows) and not all(r.get("study") for r in rows):
        F.h("C0", "study must be present on every row when supplied")
        return F, {}
    seen_samples = set()
    for row in rows:
        sample = row.get("sample")
        if not sample:  # _contrast_rows reports missing IDs
            continue
        key = (row.get("study") or "", sample)
        if key in seen_samples:
            F.h("C0", f"duplicate sample '{sample}' in study '{key[0] or 'unspecified'}'. "
                      "Use one row per sample and distinct IDs for distinct captures.")
            return F, {}
        seen_samples.add(key)
    if declared and set(in_table) - set(declared):
        F.w("C0", f"excluding undeclared groups: {sorted(set(in_table) - set(declared))}")
    rows = [r for r in rows if r.get("group") in groups]
    unit = design.get("unit_of_analysis") or "patient"

    studies = {r.get("study") for r in rows if r.get("study")}
    if studies:
        if len(studies) > 1:
            local_ids = {}
            for r in rows:
                local_ids.setdefault(r["patient"], set()).add(r["study"])
            reused = sum(len(ids) > 1 for ids in local_ids.values())
            F.w("C2", f"{reused} patient IDs recur across studies. Verify cohort independence "
                "against a source crosswalk even if no IDs match.")
        rows = [dict(r, patient=json.dumps([r.get("study"), r["patient"]]),
                     pair_id=json.dumps([r.get("study"), r["pair_id"]]) if r.get("pair_id") else "")
                for r in rows]
    # C5 patients per arm, whatever the cell type
    for g in groups:
        n = len({r["patient"] for r in rows if r["group"] == g and r.get("patient")})
        if n == 0:
            F.h("C1", f"group '{g}' has no sample left after QC")
        elif n < 3:
            F.w("C5", f"group '{g}' has {n} patient(s) after QC; fewer than 3 per arm, report as exploratory")

    # C2 a declared pair lost one member (the sample itself is gone)
    paired = bool(design.get("paired"))
    if not paired:
        patient_arms = {}
        for row in rows:
            patient_arms.setdefault(row["patient"], set()).add(row["group"])
        shared = sum(len(arms) > 1 for arms in patient_arms.values())
        if shared:
            F.h("C2", f"{shared} patients contribute to multiple arms (more than one independent arm). "
                "Reconcile IDs and model repeated observations with an approved paired or repeated-measures design.")
    pairs: dict[str, list[dict]] = {}
    for r in rows:
        if r.get("pair_id"):
            pairs.setdefault(r["pair_id"], []).append(r)
    if paired and not pairs:
        F.h("C2", "the design is paired but the table has no pair_id; give each pair one id on both members")
    if paired and pairs and any(not r.get("pair_id") for r in rows):
        F.h("C2", "paired contrast contains rows without a pair_id")
    broken = set()
    owners = {}
    for pid, members in sorted(pairs.items()):
        if paired:
            patients = {r["patient"] for r in members}
            if len(patients) != 1:
                broken.add(pid)
                F.h("C2", f"pair '{pid}' spans multiple patients")
            else:
                owner = next(iter(patients))
                if owners.setdefault(owner, pid) != pid:
                    broken.add(pid)
                    F.h("C2", f"patient '{owner}' contributes multiple pair IDs to a paired contrast")
        have = {m["group"] for m in members}
        lost = [g for g in groups if g not in have]
        if lost or len(members) < 2:
            broken.add(pid)
            F.h("C2", f"pair '{pid}' lost its {', '.join(lost) or 'second'} member after QC; drop the whole pair "
                      "from the paired contrast and say so, or the test is no longer paired")

    # C3 site, batch or regimen perfectly separates the groups
    excused = {str(e.get("factor")): str(e.get("reason") or "").strip()
               for e in design.get("contrast_exceptions") or [] if isinstance(e, dict)}

    def separation(subset, target="", previous=None):
        issues = {}
        patients = {r["patient"] for r in subset}
        if len(groups) < 2 or set(groups) != {r["group"] for r in subset}:
            return issues
        for fac in CONTRAST_FACTORS:
            # comparing studies is confounded by study itself, so study is still checked
            if fac != "study" and fac == comp.get("variable"):
                continue
            levels = {}
            for row in subset:
                if row.get(fac):
                    arms = levels.setdefault(row[fac], {})
                    arms.setdefault(row["group"], set()).add(row["patient"])
            if len(levels) < 2 or (fac != "study" and len(levels) >= len(patients)):
                continue
            shared = [arms for arms in levels.values() if len(arms) > 1]
            if not shared:
                issues[fac] = "separated"
                if previous and previous.get(fac) == "separated":
                    continue
                msg = (f"{target}{fac} perfectly separates the groups among recorded values. "
                       f"The group effect cannot be told apart from {fac} on those observations.")
                if fac != "study" and len(excused.get(fac, "")) >= 8:
                    F.w("C3", msg + f" [design.contrast_exceptions: {excused[fac]}]")
                else:
                    F.h("C3", msg)
            elif (len(groups) == 2 and len(shared) == 1
                  and min(map(len, shared[0].values())) == 1):
                issues[fac] = "thin"
                if not previous or fac not in previous:
                    F.w("C3", f"{target}Overlap in {fac} depends on one patient. Review the contrast's support.")
        return issues

    overall = separation(rows)

    # C1, C4 per target cell type
    summary: dict[str, dict] = {}
    support = {}
    for t in targets:
        summary[t] = {}
        contributing = [r for r in rows if int(r.get(t) or 0) > 0]
        if len(contributing) != len(rows):
            separation(contributing, f"{t}: ", overall)
        for g in groups:
            cells: dict[str, int] = {}
            for r in rows:
                if r["group"] == g and r.get("patient"):
                    cells[r["patient"]] = cells.get(r["patient"], 0) + int(r.get(t) or 0)
            with_cells = {p: n for p, n in cells.items() if n > 0}
            total = sum(with_cells.values())
            top = max(with_cells.items(), key=lambda kv: (kv[1], kv[0])) if with_cells else ("", 0)
            share = round(top[1] / total, 3) if total else 0.0
            summary[t][g] = {"patients": len(with_cells), "cells": total, "top_patient": top[0],
                             "top_patient_share": share}
            if len(with_cells) < mp:
                F.h("C1", f"{t}: group '{g}' has {len(with_cells)} {unit}(s) with cells after QC, fewer than the "
                          f"design's minimum of {mp} ({total} cells do not replace missing {unit}s)")
            elif len(with_cells) < 3:
                F.w("C5", f"{t}: group '{g}' has {len(with_cells)} patients with cells; fewer than 3 per arm")
            if len(with_cells) >= 2 and share > 0.5:
                F.w("C4", f"{t}: patient {top[0]} gives {top[1]} of {total} cells ({share:.0%}) in group '{g}'; "
                          "show the result without this patient (L030)")
        complete_ids = set()
        if pairs:
            complete = 0
            for pid, members in sorted(pairs.items()):
                if pid in broken:
                    continue
                empty = sorted({m["group"] for m in members
                                if sum(int(x.get(t) or 0) for x in members if x["group"] == m["group"]) == 0})
                if empty:
                    F.w("C2", f"{t}: pair '{pid}' has no cells in {', '.join(empty)}; it cannot enter the paired "
                              "test for this cell type")
                else:
                    complete += 1
                    complete_ids.add(pid)
            summary[t]["complete_pairs"] = complete
            if paired and complete < mp:
                F.h("C2", f"{t}: {complete} complete pair(s) after QC, fewer than the design's minimum of {mp}")
        if len(studies) > 1:
            support[t] = _study_support(rows, t, groups, complete_ids if paired else None, mp, F)
    return F, {"groups": groups, "min_patients_per_group": mp, "targets": summary,
               "study_support": support}


def cmd_contrast(a) -> int:
    root = Path(a.root).expanduser().resolve()
    table = Path(a.table).expanduser()
    table = table if table.is_absolute() else root / table
    design = load(root, "bra/design.json")
    F = Findings()
    if design is None:
        F.h("C0", "bra/design.json is missing; the contrast check reads the comparison and the minimum from it")
        return F.emit("contrast", a.json)
    if not table.is_file():
        F.h("C0", f"{a.table} not found")
        return F.emit("contrast", a.json)
    rows, targets = _contrast_rows(table, F)
    summary: dict = {}
    if not F.hard:
        F, summary = contrast_findings(rows, targets, design)
    try:
        rel = str(table.resolve().relative_to(root))
    except ValueError:
        rel = str(table.resolve())
    rec = {"contrast_schema": 4, "table": rel, "table_sha256": sha256(table), "design_sha256": sha256(root / "bra/design.json"),
           "date": today(), **summary, "hard": F.hard, "warn": F.warn}
    (root / CONTRAST_FILE).write_text(json.dumps(rec, indent=1) + "\n")
    return F.emit("contrast", a.json)


def check_contrast(root: Path) -> Findings:
    """The stored result of the last `contrast` run. Stale when the table or the design changed since."""
    F = Findings()
    rec = load(root, CONTRAST_FILE)
    if rec is None:
        F.h("C0", f"{CONTRAST_FILE} is missing: after QC run `bra_gate.py contrast --root <project> <table.csv>` "
                  "before any inferential script")
        return F
    if rec.get("contrast_schema") != 4:
        F.h("C0", "recheck the contrast with study, patient and sample identity checks")
    F.hard += [str(x) for x in rec.get("hard") or []]
    F.warn += [str(x) for x in rec.get("warn") or []]
    dp = root / "bra/design.json"
    if not dp.is_file() or sha256(dp) != rec.get("design_sha256"):
        F.h("C0", "bra/design.json changed after the contrast check; run `bra_gate.py contrast` again")
    tp = Path(str(rec.get("table") or ""))
    tp = tp if tp.is_absolute() else root / tp
    if not rec.get("table") or not tp.is_file():
        F.h("C0", f"the contrast table {rec.get('table')} is gone; run `bra_gate.py contrast` again")
    elif sha256(tp) != rec.get("table_sha256"):
        F.h("C0", f"{rec.get('table')} changed after the contrast check; run `bra_gate.py contrast` again")
    return F


def needs_contrast(design: dict | None) -> bool:
    return bool(design) and design.get("test_level") in CONTRAST_LEVELS


# ----------------------------------------------------------------------------------------------- inspection
# What tools/bra_inspect.py wrote about each input file. The inspector reads the data; the gate holds only the
# contract (Astra D6): every fact is {"value", "status", "how"} with status observed, declared or unknown.
# An unknown fact is allowed. It stops only the methods whose input contract needs it (check_methods), never
# the project.
INSPECTION_FILE = "bra/inspection.json"
FACT_STATUS = ("observed", "declared", "unknown")
INSPECTION_FACTS = ("layers", "count_provenance", "n_cells", "n_genes", "donor_key", "cells_per_donor",
                    "mito_prefix", "spatial_platform", "spatial_bin_size_um", "spatial_coordinates")
CATALOG = Path(__file__).resolve().parent.parent / "skills" / "references" / "methods-catalog.json"
# formats that hold no cell metadata: the donor comes from the intake (samples[].patient_id), not the file
PER_LIBRARY_FORMATS = {"10x_mtx", "10x_h5", "spaceranger", "xenium", "table"}


def check_inspection(root: Path) -> Findings:
    F = Findings()
    doc = load(root, INSPECTION_FILE)
    if doc is None:
        F.h("N0", f"{INSPECTION_FILE} is missing: run `bra_inspect.py <data path> --root <project>` on each input")
        return F
    inputs = doc.get("inputs")
    if not isinstance(inputs, list) or not inputs:
        F.h("N0", f"{INSPECTION_FILE} lists no inputs")
        return F
    for e in inputs:
        if not isinstance(e, dict) or not str(e.get("path") or "").strip() or not isinstance(e.get("facts"), dict):
            F.h("N1", "an input entry needs path and facts (written by bra_inspect.py, not by hand)")
            continue
        path, facts = e["path"], e["facts"]
        for k in INSPECTION_FACTS:
            if k not in facts:
                F.h("N1", f"{path}: fact '{k}' is missing")
        unknown = []
        for k, f in facts.items():
            if not isinstance(f, dict) or set(f) != {"value", "status", "how"}:
                F.h("N1", f"{path}: fact '{k}' must be {{value, status, how}}")
                continue
            if f["status"] not in FACT_STATUS:
                F.h("N1", f"{path}: fact '{k}' status must be one of {list(FACT_STATUS)}")
            elif not str(f["how"] or "").strip():
                F.h("N1", f"{path}: fact '{k}' does not say how it was established")
            elif (f["status"] == "unknown") != (f["value"] is None):
                F.h("N1", f"{path}: fact '{k}' is '{f['status']}' with value {json.dumps(f['value'])}; an unknown "
                          "fact holds null and a known fact holds a value")
            elif f["status"] == "unknown" and k in INSPECTION_FACTS:
                unknown.append(k)
        for fr in e.get("files_read") or []:
            fp = Path(str(fr.get("path") or ""))
            fp = fp if fp.is_absolute() else root / fp
            if not fp.exists():
                F.w("N2", f"{path}: {fr.get('path')} not found on disk (external drive unplugged?)")
            elif fp.stat().st_size != fr.get("size") or fp.stat().st_mtime_ns != fr.get("mtime_ns"):
                F.h("N2", f"{path}: {fr.get('path')} changed after the inspection; run bra_inspect.py again")
        if unknown:
            F.w("N3", f"{path}: unknown: {', '.join(unknown)}. Methods that need these facts are blocked; others run")
    seen = [str(e.get("path")) for e in inputs if isinstance(e, dict)]
    for d in (load(root, "bra/intake.json") or {}).get("datasets") or []:
        for rf in d.get("raw_files") or []:
            p = str(rf.get("path") or "")
            if p and not p.endswith("...") and not any(p == s or p.startswith(s + "/") or s.startswith(p + "/") for s in seen):
                F.w("N4", f"raw file {p} has no inspection")
    return F


# Contract name (module.json `input_contract`) -> inspection fact. A name that matches no row is something an
# input file cannot show (a reference, an index, an upstream result, an "x_or_y" choice) and is not checked.
#
#   contract name                                         fact checked            passes when
#   raw_counts, count_matrix, filtered_counts,            count_provenance        "integer" (evidence of raw
#     unfiltered_droplets, spatial_spot_counts                                    counts, not proof)
#   donor_metadata, donor_id, donor_key,                  donor_key and           a donor key is known; with >=N,
#     hierarchical_donor_design, donor_id_replicates>=N   cells_per_donor         at least N donors. A 10x folder or
#                                                                                 table has no cell metadata: its
#                                                                                 donors are the intake patient_ids
#   spatial_coordinates, spatial_coords                   spatial_coordinates     true
#   <N>um_bins (2um_bins, 8um_bins, 16um_bins)            spatial_bin_size_um     N is among the bin sizes
#
# The third column of each row below is the descriptive alternative offered when the method is blocked.
CONTRACT_FACTS = (
    (re.compile(r"^(raw_counts|count_matrix|filtered_counts|unfiltered_droplets|spatial_spot_counts)$"), "counts",
     "describe the data on the values present (marker plots, cluster composition, scores on the normalized "
     "matrix); no count model"),
    (re.compile(r"^(donor_metadata|donor_id|donor_key|hierarchical_donor_design|donor_id_replicates(>=(?P<n>\d+))?)$"),
     "donors", "describe cell states and their proportions per sample without a group test"),
    (re.compile(r"^(spatial_coordinates|spatial_coords)$"), "coordinates",
     "analyse the same counts without space (clustering, annotation, composition)"),
    (re.compile(r"^(?P<n>\d+)um_bins$"), "bins",
     "work at a bin size the data holds, or describe expression per bin without this method"),
)


def _contract_state(kind: str, arg: int | None, inp: dict, intake: dict) -> tuple[str, str]:
    """ok | declared | unknown | absent, and the reason, for one contract row against one inspected input."""
    facts = inp.get("facts") or {}

    def f(k: str) -> dict:
        v = facts.get(k)
        return v if isinstance(v, dict) and "status" in v else {"value": None, "status": "unknown", "how": "not recorded"}

    if kind == "counts":
        c = f("count_provenance")
        if c["status"] == "unknown":
            return "unknown", f"count_provenance is unknown ({c['how']})"
        if c["value"] == "integer":
            return ("ok" if c["status"] == "observed" else "declared"), str(c["how"])
        return "absent", f"the inspection found no matrix of whole numbers ({c['how']})"
    if kind == "donors":
        d = f("donor_key")
        n = None
        if d["status"] != "unknown":
            cpd = f("cells_per_donor")["value"]
            n = cpd.get("n_donors") if isinstance(cpd, dict) else None
            src = f"donor key '{d['value']}': {d['how']}"
        elif inp.get("format") in PER_LIBRARY_FORMATS:
            pats = {s.get("patient_id") for s in intake.get("samples") or []} - {None, ""}
            if not pats:
                return "unknown", "the file holds no donor key and bra/intake.json lists no patient_id"
            n, src = len(pats), "bra/intake.json samples[].patient_id (the matrix itself holds no cell metadata)"
        else:
            return "unknown", f"donor_key is unknown ({d['how']})"
        if arg and n is None:
            return "unknown", f"the number of donors is unknown ({src})"
        if arg and n < arg:
            return "absent", f"{n} donor(s) found and {arg} needed ({src})"
        return "declared", src
    if kind == "coordinates":
        c = f("spatial_coordinates")
        if c["status"] == "unknown":
            return "unknown", f"spatial_coordinates is unknown ({c['how']})"
        return ("ok" if c["status"] == "observed" else "declared", str(c["how"])) if c["value"] is True \
            else ("absent", f"the input holds no spatial coordinates ({c['how']})")
    b = f("spatial_bin_size_um")
    if b["status"] == "unknown":
        return "unknown", f"spatial_bin_size_um is unknown ({b['how']})"
    sizes = b["value"] if isinstance(b["value"], list) else [b["value"]]
    if any(isinstance(x, (int, float)) and float(x) == float(arg or 0) for x in sizes):
        return ("ok" if b["status"] == "observed" else "declared"), str(b["how"])
    return "absent", f"the bin sizes present are {sizes} um ({b['how']})"


def method_input_check(module: dict, inputs: list[dict], intake: dict) -> dict:
    """One method against every inspected input; the result for the input that satisfies most of the contract."""
    contract = [str(c) for c in module.get("input_contract") or []]
    rows = []
    for name in contract:
        hit = next(((kind, m, alt) for pat, kind, alt in CONTRACT_FACTS for m in [pat.match(name)] if m), None)
        if hit:
            n = hit[1].groupdict().get("n")
            rows.append((name, hit[0], int(n) if n else None, hit[2]))
    res = {"id": module.get("id"), "name": module.get("name"), "status": "pass", "input": None,
           "checked": [r[0] for r in rows], "not_checked": [c for c in contract if c not in {r[0] for r in rows}],
           "missing": [], "declared": []}
    if not rows:
        return res
    if not inputs:
        res.update(status="blocked", missing=[{"contract": r[0], "state": "unknown", "alternative": r[3],
                                               "reason": f"there is no {INSPECTION_FILE}; run bra_inspect.py on the input"}
                                              for r in rows])
        return res
    best = None
    for inp in inputs:
        missing, declared = [], []
        for name, kind, arg, alt in rows:
            state, why = _contract_state(kind, arg, inp, intake)
            if state in ("unknown", "absent"):
                missing.append({"contract": name, "state": state, "reason": why, "alternative": alt})
            elif state == "declared":
                declared.append({"contract": name, "reason": why})
        rank = (len(missing), sum(x["state"] == "unknown" for x in missing))   # fewest gaps, then fewest unknowns
        if best is None or rank < best[3]:
            best = (inp.get("path"), missing, declared, rank)
    res.update(input=best[0], missing=best[1], declared=best[2], status="blocked" if best[1] else "pass")
    return res


def load_catalog(catalog: Path | None = None) -> dict:
    p = Path(catalog) if catalog else CATALOG
    try:
        doc = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return {str(m.get("id")): m for m in doc.get("modules") or [] if isinstance(m, dict)}


def unavailable_inputs(root: Path, modules: list[dict]) -> list[str]:
    """An absent file provides no negative evidence. A broken declaration is an error."""
    path = root / "bra/unavailable_inputs.json"
    try:
        path.lstat()
    except FileNotFoundError:
        return []
    if not path.is_file():
        raise ValueError(f"{path} must be a readable file")
    unavailable = json.loads(path.read_text(encoding="utf-8"))
    tokens = {t for m in modules for t in m.get("input_contract") or []}
    if not isinstance(unavailable, list) or any(not isinstance(t, str) or t not in tokens for t in unavailable):
        raise ValueError(f"{path} must list exact input contract names from this catalog")
    return unavailable


def check_methods(root: Path, ids: list[str], catalog: Path | None = None) -> tuple[Findings, list[dict]]:
    """M1: a method whose input contract needs a fact the inspection lacks is blocked. Only that method: each id
    gets its own verdict, and a method that needs nothing the inspection covers passes."""
    F = Findings()
    mods = load_catalog(catalog)
    if not mods:
        F.h("M0", f"the methods catalog could not be read ({catalog or CATALOG})")
        return F, []
    try:
        unavailable = set(unavailable_inputs(root, list(mods.values())))
    except (ValueError, OSError) as exc:
        F.h("M1", f"cannot validate bra/unavailable_inputs.json: {exc}")
        return F, []
    doc = load(root, INSPECTION_FILE) or {}
    inputs = [e for e in doc.get("inputs") or [] if isinstance(e, dict)]
    intake = load(root, "bra/intake.json") or {}
    out = []
    for mid in ids:
        if mid not in mods:
            F.h("M0", f"method '{mid}' is not a module id in the methods catalog")
            out.append({"id": mid, "status": "unknown_method"})
            continue
        r = method_input_check(mods[mid], inputs, intake)
        denied = unavailable.intersection(mods[mid].get("input_contract") or [])
        if denied:
            r["status"] = "blocked"
            r["missing"] = [x for x in r["missing"] if x["contract"] not in denied]
            for name in sorted(denied):
                r["missing"].append({"contract": name, "state": "absent",
                                     "reason": "listed in bra/unavailable_inputs.json",
                                     "alternative": "choose a method supported by available inputs"})
        out.append(r)
        if r["not_checked"]:
            F.w("M2", f"method '{mid}': verify unchecked inputs before selection: {', '.join(r['not_checked'])}")
        where = f" on {r['input']}" if r["input"] else ""
        for x in r["missing"]:
            verb = "could not be established" if x["state"] == "unknown" else "is not met"
            F.h("M1", f"method '{mid}' is blocked{where}: it needs {x['contract']}, which {verb}: {x['reason']}. "
                      f"Only this method is blocked. Descriptive alternative: {x['alternative']}")
        if r["status"] == "pass":
            for x in r["declared"]:
                F.w("M2", f"method '{mid}'{where}: {x['contract']} rests on a declared fact, not an observed one: "
                          f"{x['reason']}")
    return F, out


def cmd_inspect(a) -> int:
    root = Path(a.root).expanduser().resolve()
    F = check_inspection(root)
    ids = list(a.method or []) or [str(m) for m in (load(root, "bra/design.json") or {}).get("methods") or []]
    results: list[dict] = []
    if ids:
        MF, results = check_methods(root, ids, Path(a.catalog) if a.catalog else None)
        if not any(r.get("checked") for r in results):   # no named method reads the inspection: its own
            F.warn = F.hard + F.warn                      # faults do not block them
            F.hard = []
        F.hard += MF.hard
        F.warn += MF.warn
    if a.json:
        print(json.dumps({"gate": "inspect", "hard": F.hard, "warn": F.warn, "methods": results}, indent=1))
        return 1 if F.hard else 0
    rc = F.emit("inspect", False)
    for r in results:
        if r["status"] == "pass":
            note = f"checked {', '.join(r['checked'])}" if r["checked"] else "its contract needs no inspected fact"
            print(f"  ok   method '{r['id']}': {note}"
                  + (f"; not checked: {', '.join(r['not_checked'])}" if r.get("not_checked") else ""))
    return rc


# ----------------------------------------------------------------------------------------------- run receipts
# Astra D7: a result is planned (in the design), ran (a receipt in bra/runs/, written by `bra_registry.py run`)
# and verified (a registry entry). The registry and the report accept a number only from a script whose last run
# succeeded, on the script as it is now, with the files that run wrote still unchanged.
RUNS_DIR = "bra/runs"
OUTPUT_DIRS = ("results", "Reports")
RECEIPT_ID = re.compile(r"[\w.\-]+-\d{8}T\d{6}Z(?:-\d+)?")


def script_rel(root: Path, script: str) -> str:
    """The script's path relative to the project, as receipts store it."""
    p = Path(script).expanduser()
    p = p if p.is_absolute() else root / p
    try:
        return p.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return str(script)


# A receipt file is named after its run id. Same-second runs of one script for several units (for example one
# lineage each) can share a run id; projects keep each copy as <id>_<Unit>.json. The suffix is a plain unit word.
_UNIT_SUFFIX = re.compile(r"[A-Za-z][A-Za-z0-9]*(?:_[A-Za-z0-9]+)*")


def receipt_name_ok(stem: str, rid, receipt: dict | None = None) -> bool:
    """True when the file stem is the receipt id, or the id plus an underscore and a unit word.

    A suffixed copy must name its own unit: the suffix must be one argument of the receipt's command
    (for example --lineage Nerve). Same-id receipts come from runs on separate machines merged later."""
    if not isinstance(rid, str) or not rid:
        return False
    if stem == rid:
        return True
    if not (stem.startswith(rid + "_") and _UNIT_SUFFIX.fullmatch(stem[len(rid) + 1:])):
        return False
    if receipt is None:
        return True
    argv = receipt.get("argv") if isinstance(receipt, dict) else None
    return isinstance(argv, list) and stem[len(rid) + 1:] in [str(a) for a in argv]


def load_receipts(root: Path, *, strict=False) -> list[dict]:
    out = []
    d = root / RUNS_DIR
    for p in sorted(d.glob("*.json")) if d.is_dir() else []:
        if p.name == "input_hashes.json":
            continue
        try:
            r = json.loads(p.read_text(encoding="utf-8"))
            if strict:
                if (not isinstance(r, dict) or not receipt_name_ok(p.stem, r.get("id"), r) or not r.get("script")
                        or not isinstance(r["script"], str) or "exit_status" not in r):
                    raise ValueError("invalid receipt fields")
                dt.datetime.strptime(str(r.get("end_utc")), "%Y-%m-%dT%H:%M:%SZ")
        except (OSError, ValueError) as exc:
            if strict:
                raise ValueError(f"cannot establish latest run. Inspect damaged receipt {p.name}") from exc
            continue
        if isinstance(r, dict) and r.get("id") and r.get("script"):
            out.append(r)
    # Byte-identical copies of one run count once. Different receipts with one id, one script and one end
    # time cannot be ordered: the latest run is then ambiguous, whatever the file order.
    seen: dict[tuple, dict] = {}
    for r in out:
        key = (r["id"], r["script"], str(r.get("end_utc") or ""))
        if key in seen:
            if seen[key] != r and strict:
                raise ValueError(f"cannot establish latest run. Ambiguous receipts share id {r['id']} and end time")
            continue
        seen[key] = r
    out = list(seen.values())
    def run_order(r):
        # Same-second reruns get numeric suffixes. Lexical sorting puts -10 before -9.
        rid = str(r["id"])
        base, _, suffix = rid.rpartition("-")
        if base.endswith("Z") and suffix.isascii() and suffix.isdigit():
            return str(r.get("end_utc") or ""), base, len(suffix), suffix
        return str(r.get("end_utc") or ""), rid, 0, ""
    return sorted(out, key=run_order)


def check_receipt(root: Path, script: str) -> tuple[dict | None, str]:
    """The receipt that lets `script` feed the registry, or None and the plain reason why not."""
    rel = script_rel(root, script)
    hint = f"run: bra_registry.py --root {root} run {rel}"
    try:
        mine = [r for r in load_receipts(root, strict=True) if r.get("script") == rel]
    except ValueError as exc:
        return None, str(exc)
    sp = root / rel
    if not mine or not sp.is_file():
        return None, f"{rel} has no run receipt: this script has not run successfully since it last changed; {hint}"
    r = mine[-1]
    if type(r.get("exit_status")) is not int or r["exit_status"] != 0 or r.get("status", "success") != "success":
        return None, f"the last run of {rel} failed (exit {r.get('exit_status')}, receipt {r['id']}); fix it, then {hint}"
    if sha256(sp) != r.get("script_sha256"):
        return None, f"{rel} changed after receipt {r['id']}: this script has not run successfully since it last changed; {hint}"
    outs = r.get("outputs") or []
    if not outs:
        return None, (f"receipt {r['id']}: the run wrote no file under {' or '.join(d + '/' for d in OUTPUT_DIRS)}; "
                      "a registered number must come from a file the script wrote")
    for o in outs:
        op = root / str(o.get("path") or "")
        if not op.is_file():
            return None, f"output {o.get('path')} of receipt {r['id']} is gone; {hint}"
        if sha256(op) != o.get("sha256"):
            return None, f"output {o.get('path')} changed after the run (receipt {r['id']}); {hint}"
    return r, ""


def receipt_for_output(root: Path, script: str, source: str | None) -> tuple[dict | None, str]:
    """The successful run of `script` that wrote `source` as it is now, or None and the plain reason why not.

    Rule (author directive 2026-12-15, "do it"; BRA-L006): a registered number must come from a file that a
    successful run of the current script wrote, and the file must be unchanged since that run. The run need not
    be the script's latest one: a script run once per lineage or per check keeps one receipt per run, and each
    receipt still proves its own files. Unchanged means the same size and mtime as recorded, or the same SHA-256.
    Other files of that run may change later; only the source file is checked. With no source file under
    results/ or Reports/, this falls back to check_receipt (the latest run)."""
    rel = script_rel(root, script)
    src = script_rel(root, source) if source else ""
    if not src or src.split("/")[0] not in OUTPUT_DIRS:
        return check_receipt(root, script)
    hint = f"run: bra_registry.py --root {root} run {rel}"
    sp = root / rel
    try:  # a damaged receipt never lets an earlier success stand in for the latest run
        mine = [r for r in load_receipts(root, strict=True) if r.get("script") == rel]
    except ValueError as exc:
        return None, str(exc)
    if not mine or not sp.is_file():
        return None, f"{rel} has no run receipt: this script has not run successfully since it last changed; {hint}"
    ok = [r for r in mine if type(r.get("exit_status")) is int and r["exit_status"] == 0
          and r.get("status", "success") == "success"]
    if not ok:
        r = mine[-1]
        return None, f"the last run of {rel} failed (exit {r.get('exit_status')}, receipt {r['id']}); fix it, then {hint}"
    cur = sha256(sp)
    same = [r for r in ok if r.get("script_sha256") == cur]
    if not same:
        return None, (f"{rel} changed after receipt {ok[-1]['id']}: this script has not run successfully since it "
                      f"last changed; {hint}")
    op = root / src
    wrote = [(r, o) for r in reversed(same) for o in (r.get("outputs") or []) if o.get("path") == src]
    if not wrote:
        return None, (f"{src} was not written by any successful run of the current {rel}; a result's source file "
                      f"must come from a registered run; {hint}")
    if not op.is_file():
        return None, f"output {src} of receipt {wrote[0][0]['id']} is gone; {hint}"
    st = op.stat()
    digest = None
    for r, o in wrote:
        if (st.st_size, st.st_mtime_ns) == (o.get("size"), o.get("mtime_ns")):
            return r, ""
        digest = digest or sha256(op)
        if digest == o.get("sha256"):
            return r, ""
    return None, f"output {src} changed after the run (receipt {wrote[0][0]['id']}); {hint}"


# ----------------------------------------------------------------------------------------------- feature freeze
# Survival stage (author directive A1 of 2026-12-02; Astra review C). Before any script reads an outcome column,
# the omics feature is frozen in bra/feature_freeze.json. `bra_gate.py freeze` stamps the SHA-256 of the feature
# table and the time. The gate then compares the file's modification time with the run receipts: the last run of
# every script whose code names an outcome column must have started after the freeze.
FREEZE_FILE = "bra/feature_freeze.json"
DISCOVERY_STATUS = ("prespecified", "discovered_blind", "outcome_informed")
SPECIMEN_TIMING = ("at_or_before_origin", "after_origin")
CUTOFF_TYPES = ("continuous", "prespecified", "exploratory")
FREEZE_TEXT = ("feature", "definition", "units", "denominator", "aggregation", "qc_exclusions", "time_origin")
FREEZE_TEMPLATE = {
    "feature": "",               # name of the patient-level feature (one row per patient in the table)
    "definition": "",            # how it is computed, and by which script
    "units": "",
    "denominator": "",           # e.g. fraction of recovered cells of a lineage, or density per mm2 of tissue
    "aggregation": "",           # the rule that turns cells or spots into one value per patient
    "qc_exclusions": "",         # samples and cells excluded, and why ("none" is an answer)
    "discovery_status": "",      # prespecified | discovered_blind | outcome_informed (then exploratory only)
    "cutoff": {"type": "", "value": "", "source": ""},   # continuous | prespecified (value and source) | exploratory
    "time_origin": "",           # when the clock starts (response endpoints: treatment start)
    "specimen_timing": "",       # at_or_before_origin | after_origin
    "landmark": "", "narrowed_claim": "",   # one of them when the specimen was taken after the time origin
    "outcome_columns": [],       # clinical columns holding time, event or response (also read from the question)
    "feature_table": {"path": "", "sha256": ""},   # sha256 is written by `bra_gate.py freeze`
    "frozen_utc": "",            # written by `bra_gate.py freeze`
}


def needs_survival(root: Path) -> bool:
    """The survival stage applies when the approved question is about an outcome."""
    return (load(root, QUESTION_FILE) or {}).get("question_type") in OUTCOME_TYPES


def outcome_columns(root: Path) -> list[str]:
    """Outcome column names from the question, the design and the freeze, in that order, without repeats."""
    cols: list[str] = []
    for rel in (QUESTION_FILE, "bra/design.json", FREEZE_FILE):
        v = (load(root, rel) or {}).get("outcome_columns")
        for c in v if isinstance(v, list) else []:
            c = str(c).strip()
            if c and c not in cols:
                cols.append(c)
    return cols


def reads_outcomes(script: Path, cols: list[str]) -> list[str]:
    """The outcome columns a script's code names. A comment does not count."""
    if not cols or not script.is_file():
        return []
    try:
        raw = _cells(script)
    except (OSError, ValueError):
        return []
    lang = "r" if script.suffix.lower() in (".r", ".rmd", ".qmd") else "py"
    code = "\n".join(_strip_comments(raw, lang))
    return [c for c in cols if re.search(rf"(?<!\w){re.escape(c)}(?!\w)", code)]


def _receipt_time(r: dict) -> float | None:
    for key in ("start_utc", "end_utc"):
        try:
            t = dt.datetime.strptime(str(r.get(key)), "%Y-%m-%dT%H:%M:%SZ")
        except ValueError:
            continue
        return t.replace(tzinfo=dt.timezone.utc).timestamp()
    return None


def outcome_runs(root: Path, cols: list[str], scripts: list[str] | None = None) -> list[tuple[dict, list[str]]]:
    """The last receipt of each script whose code names an outcome column (limited to `scripts` when given)."""
    last: dict[str, dict] = {}
    for r in load_receipts(root):
        last[str(r["script"])] = r
    only = {script_rel(root, s) for s in scripts} if scripts is not None else None
    out = []
    for script, r in sorted(last.items()):
        if only is not None and script not in only:
            continue
        named = reads_outcomes(root / script, cols)
        if named:
            out.append((r, named))
    return out


def _table_header(path: Path) -> list[str]:
    """Column names of a delimited text table; [] for any other file."""
    if path.suffix.lower() not in (".csv", ".tsv", ".txt"):
        return []
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            first = f.readline()
    except (OSError, UnicodeDecodeError):
        return []
    sep = "\t" if first.count("\t") > first.count(",") else ","
    return [c.strip().strip('"') for c in first.rstrip("\r\n").split(sep)]


def check_feature_freeze(root: Path, scripts: list[str] | None = None) -> Findings:
    """F1 the freeze exists; F2 its fields are filled; F3 the feature table is the one that was frozen;
    F4 every script that names an outcome column last ran after the freeze; F5 a specimen taken after the time
    origin needs a landmark or a narrower claim; F6 the frozen table holds no outcome column.
    `scripts` limits F4 to those scripts (a registry write checks only the scripts it registers)."""
    F = Findings()
    cols = outcome_columns(root)
    runs = outcome_runs(root, cols, scripts)
    doc = load(root, FREEZE_FILE)
    if doc is None:
        F.h("F1", f"{FREEZE_FILE} is missing: freeze the feature (definition, units, denominator, aggregation, QC "
                  "exclusions, discovery status) before any outcome column is read; fill the file, then run "
                  "`bra_gate.py freeze` (skills/internal/survival/SKILL.md)")
        for r, named in runs:
            F.h("F4", f"{r['script']} names outcome column(s) {', '.join(named)} and ran (receipt {r['id']}) with no "
                      "frozen feature; freeze the feature, then run the script again")
        return F
    for key in FREEZE_TEXT:
        if not _txt(doc, key):
            F.h("F2", f"{key} is empty")
        elif is_placeholder(doc.get(key)):
            F.h("F2", f"{key} = '{doc.get(key)}' is a placeholder, not an answer")
    if doc.get("discovery_status") not in DISCOVERY_STATUS:
        F.h("F2", f"discovery_status must be one of {list(DISCOVERY_STATUS)}")
    elif doc.get("discovery_status") == "outcome_informed":
        F.w("F2", "discovery_status is outcome_informed: the feature was chosen with the outcome in view, so every "
                  "result on it is exploratory")
    if doc.get("specimen_timing") not in SPECIMEN_TIMING:
        F.h("F2", f"specimen_timing must be one of {list(SPECIMEN_TIMING)}")
    elif doc.get("specimen_timing") == "after_origin" and not _txt(doc, "landmark") and not _txt(doc, "narrowed_claim"):
        F.h("F5", f"the specimen was taken after the time origin ('{_txt(doc, 'time_origin')}'), so the feature was "
                  "not known when the clock started. Write landmark (start the clock at specimen collection, among "
                  "patients still at risk then) or narrowed_claim")
    cut = doc.get("cutoff") if isinstance(doc.get("cutoff"), dict) else {}
    if cut.get("type") not in CUTOFF_TYPES:
        F.h("F2", f"cutoff.type must be one of {list(CUTOFF_TYPES)} (continuous is the default choice)")
    elif cut.get("type") == "prespecified" and not (_txt(cut, "value") and _txt(cut, "source")):
        F.h("F2", "a prespecified cutoff needs cutoff.value and cutoff.source (where it was fixed before these outcomes)")
    elif cut.get("type") == "exploratory":
        F.w("F2", "cutoff.type is exploratory: report the cutoff result as exploratory, beside the continuous feature")
    if not cols:
        F.h("F2", "no outcome column is named: list the clinical columns that hold time, event or response in "
                  f"outcome_columns ({QUESTION_FILE} or {FREEZE_FILE})")
    ft = doc.get("feature_table") if isinstance(doc.get("feature_table"), dict) else {}
    rel = _txt(ft, "path")
    tp = Path(rel) if Path(rel).is_absolute() else root / rel
    if not rel or not tp.is_file():
        F.h("F3", f"feature_table.path '{rel}' is not a file: name the patient-level feature table")
    elif not _txt(ft, "sha256") or not _txt(doc, "frozen_utc"):
        F.h("F3", "the freeze is not stamped: run `bra_gate.py freeze --root <project>` to record the table's "
                  "SHA-256 and the time")
    elif sha256(tp) != ft.get("sha256"):
        F.h("F3", f"{rel} changed after the freeze; a changed feature is a new feature. Run `bra_gate.py freeze` "
                  "again, then run every outcome script again")
    if rel and tp.is_file():
        inside = [c for c in _table_header(tp) if c in cols]
        if inside:
            F.h("F6", f"{rel} holds outcome column(s) {', '.join(inside)}: the frozen table carries the patient id "
                      "and the feature only; outcomes are joined later, in the model script")
    frozen_at = int((root / FREEZE_FILE).stat().st_mtime)
    for r, named in runs:
        t = _receipt_time(r)
        if t is None or t < frozen_at:
            F.h("F4", f"{r['script']} names outcome column(s) {', '.join(named)}; its last run (receipt {r['id']}) "
                      f"started before {FREEZE_FILE} was last written. Run it again on the frozen feature. If the "
                      "feature was changed after outcomes were seen, set discovery_status to outcome_informed")
    return F


def freeze_for_status(root: Path) -> Findings:
    """The freeze as `status` sees it. Status must pass before any script runs, so two findings are warnings
    here: no freeze yet while no outcome script has run (the feature may not exist yet), and an outcome script
    that must run again (F4; it could never run again if status failed). The registry and the report gate use
    the strict check for the scripts whose results they take."""
    F = Findings()
    if not needs_survival(root):
        return F
    S = check_feature_freeze(root)
    F.warn += S.warn
    missing = load(root, FREEZE_FILE) is None
    for x in S.hard:
        code = x.split(":")[0]
        if (code == "F1" and len(S.hard) == 1) or (code == "F4" and not missing):
            F.warn.append(x)
        else:
            F.hard.append(x)
    return F


def cmd_freeze(a) -> int:
    root = Path(a.root).expanduser().resolve()
    p = root / FREEZE_FILE
    if not p.is_file():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(FREEZE_TEMPLATE, indent=1) + "\n")
        print(f"bra_gate: wrote the template {FREEZE_FILE}; fill it, then run `bra_gate.py freeze` again")
        return 1
    doc = load(root, FREEZE_FILE) or {}
    was = doc.get("feature_table") if isinstance(doc.get("feature_table"), dict) else {}
    rel = script_rel(root, a.table) if a.table else _txt(was, "path")
    tp = Path(rel) if Path(rel).is_absolute() else root / rel
    if rel and tp.is_file():
        now = dict(was, path=rel, sha256=sha256(tp))
        if now != was or not _txt(doc, "frozen_utc"):     # a new table or new content is a new freeze
            doc["feature_table"] = now
            doc["frozen_utc"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            p.write_text(json.dumps(doc, indent=1) + "\n")
    return check_feature_freeze(root).emit("freeze", a.json)


# ----------------------------------------------------------------------------------------------- lint
ALLOW = re.compile(r"bra-lint:\s*allow\s+(S\d+)\b(.*)", re.I)
PY_STOCHASTIC = re.compile(
    r"\b(sc\.(?:tl|pp)\.(?:pca|umap|tsne|leiden|louvain|neighbors|diffmap|draw_graph|paga)|"
    r"(?:train_test_split|KFold|StratifiedKFold|ShuffleSplit|RandomForest\w*|GradientBoosting\w*|KMeans|"
    r"MiniBatchKMeans|TSNE|UMAP|LogisticRegression|SVC|MLP\w*|ExtraTrees\w*|IsolationForest|"
    r"GaussianMixture|NMF|PCA|TruncatedSVD)\s*\()")
R_STOCHASTIC = re.compile(r"\b(RunUMAP|RunTSNE|FindClusters|RunPCA|kmeans|sample|sample\.int|rnorm|runif|"
                          r"createDataPartition|randomForest|bootstrap|boot)\s*\(")
PY_GLOBAL_SEED = re.compile(r"(np\.random\.seed|random\.seed|torch\.manual_seed|scvi\.settings\.seed|"
                            r"default_rng|set_seed|seed_everything)\s*\(\s*42\b")
R_SEED = re.compile(r"set\.seed\s*\(\s*42\b")
QC_PY = re.compile(r"sc\.pp\.(filter_cells|filter_genes|calculate_qc_metrics|scrublet)|scrublet|"
                   r"doublet|obs\[['\"](?:n_genes|pct_counts|total_counts)")
QC_R = re.compile(r"subset\s*\([^)]*(nFeature|nCount|percent\.mt)|perCellQCMetrics|quickPerCellQC|"
                  r"scDblFinder|DoubletFinder|filterByExpr|isOutlier")
NORM_PY = re.compile(r"sc\.pp\.(normalize_total|log1p|scale|regress_out)|sc\.experimental\.pp\.normalize_pearson")
NORM_R = re.compile(r"\b(NormalizeData|SCTransform|logNormCounts|ScaleData)\s*\(")
PVAL = re.compile(r"\b(ttest_ind|ttest_rel|mannwhitneyu|wilcoxon|ranksums|kruskal|pearsonr|spearmanr|kendalltau|"
                  r"chi2_contingency|fisher_exact|f_oneway|rank_genes_groups|wilcox\.test|t\.test|cor\.test|"
                  r"fisher\.test|chisq\.test|kruskal\.test|FindMarkers|FindAllMarkers)\b")
PADJ = re.compile(r"multipletests|fdrcorrection|false_discovery_control|p\.adjust|padj|pvals_adj|p_val_adj|"
                  r"qvalue|\bBH\b|fdr_bh", re.I)
AUC = re.compile(r"\b(roc_auc_score|auc\s*\(|roc\s*\(|roc_curve)")
AUC_CI = re.compile(r"bootstrap|ci\.auc|BCa|n_boot|resample", re.I)
UNPAIRED = re.compile(r"\b(ttest_ind|mannwhitneyu|ranksums)\b|wilcox\.test\s*\((?![^)]*paired\s*=\s*TRUE)")
M1M2 = re.compile(r"['\"](M1|M2)(?:[-_ ]?(?:like|macrophage|TAM))?['\"]")
MYELOID = re.compile(r"\b(macrophage|TAM|myeloid|monocyte)", re.I)
TAX = re.compile(r"cell_taxonomy|tam_taxonomy|score_states|score_ontogeny|bra_s6|bra_malignancy|bra_discovery\.reconcile|score_genes\s*\(")
GENIE = re.compile(r"data_mutations", re.I)
PANEL = re.compile(r"data_gene_panel|SEQ_ASSAY_ID|gene_panel", re.I)
SCVI_SETUP = re.compile(r"\b(SCVI|SCANVI|MRVI|TOTALVI)\.setup_anndata\s*\(([^)]*)\)", re.S)
COUNTS_LAYER = re.compile(r"layer\s*=\s*['\"][^'\"]*count", re.I)
CELL_DE = re.compile(r"\b(rank_genes_groups|FindMarkers|FindAllMarkers)\s*\(([^)]*)\)", re.S)
PSEUDOBULK = re.compile(r"pseudobulk|aggregate_and_filter|decoupler|get_pseudobulk|AggregateExpression|"
                        r"aggregateAcrossCells|dreamlet|pydeseq2|DESeq2|edgeR|muscat", re.I)
TUMOUR = re.compile(r"tumou?r|cancer|malignan|metasta|carcinoma", re.I)
MALIGNANT_SPLIT = re.compile(r"infercnv|copykat|scevan|numbat|cnv|non_?malignant|exclude_malignant|tme_only", re.I)
PROPORTION = re.compile(r"value_counts\s*\([^)]*normalize\s*=\s*True|crosstab\s*\([^)]*normalize|"
                        r"prop\.table|\b(proportion|fraction|abundance)s?\b", re.I)
COMPOSITIONAL = re.compile(r"sccoda|sccomp|propeller|speckle|milo|pertpy|dirichlet|clr\b|ilr\b|ancom", re.I)
UMAP_COORDS = re.compile(r"obsm\s*\[\s*['\"]X_(umap|tsne)['\"]\s*\]|Embeddings\s*\([^)]*['\"](umap|tsne)['\"]", re.I)
COORD_MATH = re.compile(r"\b(KMeans|DBSCAN|AgglomerativeClustering|GaussianMixture|pdist|cdist|euclidean|"
                        r"pairwise_distances|NearestNeighbors|kmeans|dist\s*\()", re.I)
FOUNDATION = re.compile(r"\b(scgpt|geneformer|uce|scfoundation|scprint|transcriptformer|nicheformer|c2s|cell2sentence)\b", re.I)
FM_BASELINE = re.compile(r"baseline|sc\.(tl|pp)\.pca|RunPCA|harmony|scvi\.model\.SC(VI|ANVI)|scib", re.I)
PERTURB_PRED = re.compile(r"\b(gears|cpa|chemcpa|predict_perturbation|perturbation_prediction|state_model)\b", re.I)
PERTURB_BASELINE = re.compile(r"linear_baseline|mean_baseline|additive_baseline|ahlmann|baseline", re.I)
FINE_BINS = re.compile(r"square_002um|bin_size\s*=\s*2\b|002um", re.I)
DECONV = re.compile(r"cell2location|rctd|spacexr|\bcard\b|stereoscope|destvi|tangram", re.I)
BIN_TO_CELL = re.compile(r"bin2cell|b2c\.|cellpose|baysor|stardist|segment|square_008um|square_016um", re.I)
AMBIENT_SOFT = re.compile(r"\b(SoupChannel|autoEstCont|adjustCounts|decontX|decontx|soupx)\b", re.I)
CUTPOINT = re.compile(r"\b(surv_cutpoint|surv_categorize|maxstat|cutp|optimal[._]cutpoints?|cutpointr)\b")
EXPLORATORY_CUT = re.compile(r"#\s*bra:\s*exploratory cutoff", re.I)
COX_MODEL = re.compile(r"\b(coxph|CoxPHFitter|CoxPHSurvivalAnalysis|CoxnetSurvivalAnalysis)\b")
PH_CHECK = re.compile(r"cox\.zph|check_assumptions|proportional_hazard_test|schoenfeld", re.I)
DOUBLET_CALL = re.compile(r"\b(scDblFinder|scrublet|doubletdetection|BoostClassifier|doubletFinder|DoubletFinder|"
                          r"cxds|bcds|cxds_bcds_hybrid|scds|SOLO)\b", re.I)


def _strip_comments(text: str, lang: str) -> list[str]:
    out = []
    for line in text.splitlines():
        s = line.split("#", 1)[0] if lang in ("py", "r") else line
        out.append(s)
    return out


def _cells(path: Path) -> str:
    """Code of a .py/.R file, or the code cells of a .ipynb."""
    if path.suffix == ".ipynb":
        nb = json.loads(path.read_text(encoding="utf-8"))
        return "\n".join("".join(c.get("source") or []) for c in nb.get("cells", []) if c.get("cell_type") == "code")
    return path.read_text(encoding="utf-8", errors="replace")


def lint_file(path: Path, design: dict | None) -> Findings:
    F = Findings()
    lang = "r" if path.suffix.lower() in (".r", ".rmd", ".qmd") else "py"
    raw = _cells(path)
    allowed = {m.group(1).upper(): m.group(2).strip() for m in ALLOW.finditer(raw)}
    for code, reason in allowed.items():
        if len(reason) < 8:
            F.h(code, f"{path.name}: 'bra-lint: allow {code}' needs a reason")
    lines = _strip_comments(raw, lang)
    code = "\n".join(lines)
    name = path.name

    def hit(rule: str, msg: str, warn: bool = False) -> None:
        if rule in allowed and len(allowed[rule]) >= 8:
            F.w(rule, f"{name}: {msg} [allowed: {allowed[rule]}]")
        elif warn:
            F.w(rule, f"{name}: {msg}")
        else:
            F.h(rule, f"{name}: {msg}")

    # S1 seeds
    if lang == "py":
        for i, ln in enumerate(lines, 1):
            m = PY_STOCHASTIC.search(ln)
            if m and "random_state" not in ln and "random_seed" not in ln:
                call = m.group(1).rstrip("( ")
                # multi-line calls: look ahead a few lines for the keyword
                window = "\n".join(lines[i - 1:i + 6])
                if re.search(r"random_state\s*=\s*42\b|random_seed\s*=\s*42\b", window):
                    continue
                hit("S1", f"line {i}: {call} without random_state=42 (L033)")
        if re.search(r"random_state\s*=\s*(?!42\b)\d+", code):
            hit("S1", "random_state set to a value other than 42 (L033)")
    else:
        if R_STOCHASTIC.search(code) and not R_SEED.search(code):
            hit("S1", "stochastic R call without set.seed(42) (L033)")

    # S2 QC before normalization
    norm_re, qc_re = (NORM_PY, QC_PY) if lang == "py" else (NORM_R, QC_R)
    n = norm_re.search(code)
    if n:
        q = qc_re.search(code)
        if not q:
            hit("S2", "normalizes without a QC/doublet step in this script; if QC ran in an earlier script add "
                      "'# bra-lint: allow S2 qc in <script>'")
        elif q.start() > n.start():
            hit("S2", "normalization appears before the first QC filter")

    # S3 multiplicity
    pv = PVAL.search(code)
    if pv and not PADJ.search(code):
        hit("S3", f"{pv.group(1)} produces p-values but nothing adjusts them (BH-FDR, L032)")

    # S4 AUROC CI
    if AUC.search(code) and not AUC_CI.search(code):
        hit("S4", "AUROC without a bootstrap CI (L031)")

    # S5 paired design needs paired tests
    if design and design.get("paired") and UNPAIRED.search(code):
        hit("S5", "design is paired but the script uses an unpaired test (use ttest_rel / wilcoxon / paired=TRUE)")

    # S6 discovery and reference comparison across lineages
    if M1M2.search(code):
        hit("S6", "Avoid binary M1/M2 assignments. Preserve the observed programme (L059).")
    discovery = re.search(r"\bbra_independent\b|\bbra_discovery\.freeze\s*\(", code)
    if discovery and TAX.search(code):
        hit("S6", "Separate discovery from taxonomy scoring to preserve independence", warn=True)
    if MYELOID.search(code) and re.search(r"(state|subtype|polariz|annotat)", code, re.I) and not TAX.search(code):
        if not discovery and not re.search(r"\bbra_discovery\.reconcile\s*\(", code):
            hit("S6", "Keep discovery IDs neutral. Use the taxonomy scorer for reference scores only.", warn=True)

    # S7 GENIE panel coverage
    if GENIE.search(code) and not PANEL.search(code):
        hit("S7", "reads mutation calls without panel coverage: off-panel genes must be NaN, not wild-type (L061)")

    # S8 count models need raw counts (scvi-tools docs: unnormalized RNA counts)
    for m in SCVI_SETUP.finditer(code):
        if NORM_PY.search(code[:m.start()]) and not COUNTS_LAYER.search(m.group(2)):
            hit("S8", f"{m.group(1)}.setup_anndata after normalization without layer='counts'; count models need raw counts")

    # S9 cell-level DE across the design's comparison (L029, D3)
    comp = str((design or {}).get("comparison", {}).get("variable", "") or "") if design else ""
    test_level = (design or {}).get("test_level")
    if comp and test_level in ("pseudobulk", "mixed_model") and not PSEUDOBULK.search(code):
        for m in CELL_DE.finditer(code):
            if re.search(rf"['\"]{re.escape(comp)}['\"]", m.group(2)):
                hit("S9", f"{m.group(1)} tests the design comparison '{comp}' on cells; the design says {test_level} (L029)")
                break

    # S10 tumour integration with malignant cells left in (warning)
    if SCVI_SETUP.search(code) and TUMOUR.search(code) and not MALIGNANT_SPLIT.search(code):
        hit("S10", "integrates tumour data with no malignant/CNV split; patient-specific malignant cells can drive the "
                   "latent space. Say where malignant cells are handled", warn=True)

    # S11 composition compared without a compositional method (warning)
    if PROPORTION.search(code) and PVAL.search(code) and not COMPOSITIONAL.search(code):
        hit("S11", "tests cell-type proportions with a per-type test; proportions are compositional. Use a method from "
                   "bio-single-cell-differential-abundance (Milo, scCODA, sccomp, propeller)", warn=True)

    # S12-S15 external review 2026-11-29 (scseq-methods-system DAG_04/05/06/10), warnings
    if UMAP_COORDS.search(code) and (COORD_MATH.search(code) or PVAL.search(code)):
        hit("S12", "clusters, distances or tests on UMAP/t-SNE coordinates; use the PCA or latent space or the kNN graph",
            warn=True)
    if FOUNDATION.search(code) and not FM_BASELINE.search(code):
        hit("S13", "foundation-model embeddings with no simple baseline (HVG+PCA, Harmony or scVI) on the same data",
            warn=True)
    if PERTURB_PRED.search(code) and not PERTURB_BASELINE.search(code):
        hit("S14", "perturbation predictor with no linear or mean baseline (Ahlmann-Eltze 2025, Nat Methods)", warn=True)
    if FINE_BINS.search(code) and DECONV.search(code) and not BIN_TO_CELL.search(code):
        hit("S15", "spot deconvolution on 2 um bins; aggregate or segment bins into cells first (bin2cell, Cellpose)",
            warn=True)

    # S16 author decision 2026-11-29 (Meier et al. 2026, doi:10.64898/2026.10.13.758369): doublets before
    # SoupX/DecontX. CellBender is exempt and may run first.
    amb = AMBIENT_SOFT.search(code)
    if amb:
        dbl = DOUBLET_CALL.search(code)
        if not dbl:
            hit("S16", f"{amb.group(1)} with no doublet call in this script; call doublets on uncorrected counts first. "
                       "If that ran in an earlier script add '# bra-lint: allow S16 doublets in <script>'")
        elif dbl.start() > amb.start():
            hit("S16", f"{amb.group(1)} runs before doublet detection; SoupX and DecontX mask doublets (Meier 2026). "
                       "Call doublets first, or use CellBender")

    # S17 a cutoff searched against the outcome is exploratory and must say so (author directive A1, 2026-12-02)
    cp = CUTPOINT.search(code)
    if cp:
        if EXPLORATORY_CUT.search(raw):
            F.w("S17", f"{name}: {cp.group(1)} searches the cutoff that best separates the outcome; it is labelled "
                       "exploratory. Report it as exploratory, beside the result for the continuous feature")
        else:
            hit("S17", f"{cp.group(1)} searches the cutoff that best separates the outcome, which inflates the "
                       "effect and its P value. Use the continuous feature or a cutoff fixed beforehand, or add the "
                       "line '# bra: exploratory cutoff' and report the result as exploratory")

    # S18 a Cox model needs a proportional-hazards check (warning)
    cx = COX_MODEL.search(code)
    if cx and not PH_CHECK.search(code):
        hit("S18", f"{cx.group(1)} with no proportional-hazards check in this script (cox.zph, check_assumptions, "
                   "proportional_hazard_test or Schoenfeld residuals); a hazard ratio is one number only if hazards "
                   "are proportional", warn=True)
    return F


def cmd_lint(a) -> int:
    root = Path(a.root).expanduser().resolve() if a.root else None
    design = load(root, "bra/design.json") if root else None
    F = Findings()
    for s in a.scripts:
        p = Path(s)
        if not p.is_absolute() and root and not p.exists():
            p = root / s
        if not p.is_file():
            F.h("S0", f"{s}: not found")
            continue
        r = lint_file(p, design)
        F.hard += r.hard
        F.warn += r.warn
    return F.emit("lint", a.json)


# ----------------------------------------------------------------------------------------------- report
REPORT_SECTIONS = [
    "Question", "Data and provenance", "Sample metadata", "Design", "Skills used", "Pack gaps", "Methods", "Quality control",
    "Results", "Sensitivity analyses", "Validation", "Headline review", "Limitations", "Reproducibility", "Files",
]


def _section(text: str, name: str) -> str | None:
    m = re.search(rf"^#{{2,3}}\s+(?:\d+[.)]\s*)?{name}.*?$(.*?)(?=^#{{2,3}}\s|\Z)", text, re.M | re.S | re.I)
    return m.group(1) if m else None


def _rows(body: str) -> list[list[str]]:
    """Data rows of the first markdown table in body (header and separator dropped)."""
    rows = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in body.splitlines() if ln.strip().startswith("|")]
    return [r for r in rows[2:] if any(r)] if len(rows) >= 2 else []


def check_pack_gaps(F: Findings, text: str, skills_body: str) -> None:
    """R7: every step neither pack covers is reported as a pack gap (author directive 2026-11-28)."""
    gaps = [r[0] for r in _rows(skills_body) if any(re.search(r"none \(gap\)", c, re.I) for c in r[1:])]
    body = _section(text, "Pack gaps")
    if body is None:
        return  # R1 already reports the missing section
    rows = _rows(body)
    if not gaps:
        if rows or not re.search(r"\bno pack gaps\b", body, re.I):
            F.h("R7", "Pack gaps must say 'No pack gaps' when every stage has a skill, or the Skills used table "
                      "is missing a 'none (gap)' row")
        return
    if not re.search(r"\|\s*Stage\s*\|.*\|\s*Search", body, re.I):
        F.h("R7", "Pack gaps must be a table: | Stage | What was needed | Searched | Closest skill and why it does not fit |")
        return
    listed = {r[0].lower(): r for r in rows}
    for g in gaps:
        r = listed.get(g.lower())
        if r is None:
            F.h("R7", f"stage '{g}' is 'none (gap)' but not listed under Pack gaps")
        elif len(r) < 3 or not r[2] or r[2] in ("-", "?"):
            F.h("R7", f"Pack gaps row '{g}' must say what was searched in the skill index")


def _tables(body: str) -> list[list[list[str]]]:
    """Every markdown table in body, as rows of cells (header first, separator dropped)."""
    out, cur = [], []
    for ln in body.splitlines() + [""]:
        if ln.strip().startswith("|"):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                cur.append(cells)
        elif cur:
            out.append(cur)
            cur = []
    return out


NOT_DONE = re.compile(r"^(no|not run|not verified|none|n/a|-|)$", re.I)


def check_run_status(F: Findings, root: Path, text: str, results: dict) -> None:
    """R9: the Results section says for each result whether it was planned, ran (receipt id) and was verified
    (registry key). A row may be planned and not run; it may not be verified without a successful run."""
    body = _section(text, "Results")
    if body is None:
        return  # R1 already reports the missing section
    table = next((t for t in _tables(body) if {"planned", "ran", "verified"} <= {c.lower().split()[0] for c in t[0] if c}), None)
    if table is None:
        F.h("R9", "Results must hold the run-status table: | Result | Planned | Ran (receipt id) | Verified (registry key) |")
        return
    col = {c.lower().split()[0]: i for i, c in enumerate(table[0]) if c}
    receipts = {r["id"]: r for r in load_receipts(root)}
    listed = set()
    for row in table[1:]:
        cell = lambda k: row[col[k]].replace("`", "").strip() if col[k] < len(row) else ""  # noqa: E731
        name = row[0] or "?"
        if not cell("planned"):
            F.h("R9", f"run-status row '{name}': Planned is empty (yes with the design item, or no)")
        ran = None
        if not NOT_DONE.match(cell("ran")):
            m = RECEIPT_ID.search(cell("ran"))
            ran = receipts.get(m.group(0)) if m else None
            if ran is None or ran.get("exit_status") != 0:
                F.h("R9", f"run-status row '{name}': Ran must name the receipt id of a successful run in {RUNS_DIR}/ "
                          f"(got '{cell('ran')}'), or say 'not run'")
        if NOT_DONE.match(cell("verified")):
            continue
        for key in [k for k in re.split(r"[,;\s]+", cell("verified").strip("[]")) if k]:
            cur = (results.get(key) or {}).get("current") or {}
            if key not in results:
                F.h("R9", f"run-status row '{name}': '{key}' is not a registry key; a result is verified only by its "
                          "registry entry")
                continue
            listed.add(key)
            if ran is None:
                F.h("R9", f"run-status row '{name}': {key} is marked verified but the row names no successful run")
            elif cur.get("script") and script_rel(root, str(cur["script"])) != ran.get("script"):
                F.h("R9", f"run-status row '{name}': receipt {ran['id']} is a run of {ran.get('script')}, but {key} "
                          f"comes from {cur.get('script')}")
    for key, e in results.items():
        if (e.get("current") or {}).get("status") == "retired" or key in listed:
            continue
        if key.endswith(".q") and key[:-2] in listed:
            continue
        F.h("R9", f"registry key {key} is not in the run-status table")


# R10: the headline review. One table per headline finding, one row per item (first cell names the item).
CLAIM_CEILINGS = ("putative state", "association", "mechanism needs experiment", "validated in independent cohort")
HEADLINE_ITEMS = ("finding", "effect", "denominator", "strongest alternative", "positive control", "negative control",
                  "claim ceiling", "method evidence", "confidence", "next decision")
NEXT_DECISION = re.compile(r"^(stop\b|report as exploratory\b|advance to\s+\S.{2,})", re.I)
EVIDENCE_LEVELS = ("peer_reviewed", "preprint", "software_only", "unverified")
METHOD_LEVEL = re.compile(r"([\w.\-]+)\s*[:=(]\s*(" + "|".join(EVIDENCE_LEVELS) + r")\b")
EVIDENCE_WORD = re.compile(r"\b(" + "|".join(EVIDENCE_LEVELS) + r"|not in (?:the )?catalog)\b", re.I)
NO_ESTIMATE = re.compile(r"^(descriptive|no estimate)\b", re.I)
ABOVE_CEILING = re.compile(r"\b(causes?|caused|drives?|driven by|mechanism|mediates?|pathway activation|"
                           r"signal(?:l)?ing|predicts? benefit)\b", re.I)
PRACTICE = re.compile(r"practice[- ]changing", re.I)


def _plain(cell: str) -> str:
    return re.sub(r"[`*]", "", cell or "").strip()


def _section_deep(text: str, name: str) -> str | None:
    """Like _section, but keeps deeper sub-headings: the body runs to the next heading of the same or a higher
    level (a finding may sit under its own ### heading)."""
    m = re.search(rf"^(#{{2,3}})\s+(?:\d+[.)]\s*)?{name}.*?$", text, re.M | re.I)
    if not m:
        return None
    rest = text[m.end():]
    nxt = re.search(rf"^#{{1,{len(m.group(1))}}}\s", rest, re.M)
    return rest[:nxt.start()] if nxt else rest


def check_headline(F: Findings, root: Path, text: str) -> None:
    """R10: every headline finding has a complete table and a claim ceiling from the list. R11 (warning): wording
    above the ceiling."""
    body = _section_deep(text, "Headline review")
    if body is None:
        return  # R1 already reports the missing section
    # a headline table is any table in the section with at least two of the item rows (so a table that lacks
    # its ceiling row is still checked, not skipped)
    tables = [t for t in _tables(body)
              if sum(any(_plain(r[0]).lower().startswith(k) for k in HEADLINE_ITEMS) for r in t if r) >= 2]
    if not tables:
        F.h("R10", "Headline review must hold one table per headline finding, with the rows: "
                   "Finding, Effect (95% CI), Denominator, Strongest alternative explanation, Positive control, "
                   "Negative control, Claim ceiling, Method evidence, Confidence, Next decision")
        return
    design = load(root, "bra/design.json") or {}
    val = design.get("validation") or {}
    catalog = load_catalog()
    for i, table in enumerate(tables, 1):
        row: dict[str, str] = {}
        for r in table:
            key = next((k for k in HEADLINE_ITEMS if r and _plain(r[0]).lower().startswith(k)), None)
            if key and key not in row:
                row[key] = _plain(" | ".join(r[1:]))
        name = f"headline table {i}" + (f" ('{row['finding'][:40]}')" if row.get("finding") else "")
        for key in HEADLINE_ITEMS:
            v = row.get(key)
            if v is None:
                F.h("R10", f"{name}: the row '{key}' is missing")
            elif not v or is_placeholder(v) or v.lower() in ("none", "none.", "todo"):
                F.h("R10", f"{name}: '{key}' is empty; a control that was not run still names what it would be")
        if not any(r and _plain(r[0]).lower().startswith("second implementation") for r in table):
            F.w("R10", f"{name}: add a 'Second implementation' row (pair and status from Reports/crosscheck.json, "
                       "or not run with the reason)")
        ceiling = (row.get("claim ceiling") or "").lower().rstrip(".")
        confidence = row.get("confidence", "").lower()
        if not re.fullmatch(r"(unknown|low|moderate|high) [-] .{8,}", confidence):
            F.h("R10", f"{name}: confidence needs unknown, low, moderate or high followed by ' - ' and a reason")
        if confidence.startswith("high ") and (ceiling != "validated in independent cohort" or
                any(re.search(r"not run|not tested|pending|unknown", row.get(k, ""), re.I)
                    for k in ("positive control", "negative control"))):
            F.h("R10", f"{name}: high confidence needs external validation and completed controls")
        if row.get("claim ceiling") and ceiling not in CLAIM_CEILINGS:
            F.h("R10", f"{name}: claim ceiling '{row['claim ceiling']}' must be one of: {'; '.join(CLAIM_CEILINGS)}")
        if ceiling == "validated in independent cohort" and not (val.get("type") == "external" and val.get("datasets")):
            F.h("R10", f"{name}: the ceiling 'validated in independent cohort' needs an external validation "
                       "dataset in bra/design.json (validation.type external, datasets)")
        eff = row.get("effect") or ""
        if eff and not NO_ESTIMATE.match(eff) and not (re.search(r"\d", eff) and re.search(r"\bCI\b", eff, re.I)):
            F.h("R10", f"{name}: Effect must give the estimate with its 95% CI, or start with 'descriptive' "
                       "when nothing was estimated")
        den = row.get("denominator") or ""
        if den and not re.search(r"\d", den):
            F.h("R10", f"{name}: Denominator must give the number of patients (and cells, when cells are counted)")
        nd = row.get("next decision") or ""
        if nd and not NEXT_DECISION.match(nd):
            F.h("R10", f"{name}: Next decision must start with 'stop', 'report as exploratory' or "
                       "'advance to <named validation or experiment>'")
        ev = row.get("method evidence") or ""
        if ev and not EVIDENCE_WORD.search(ev):
            F.h("R10", f"{name}: Method evidence must give each method's evidence level from the methods catalog "
                       f"({', '.join(EVIDENCE_LEVELS)}), or 'not in catalog'")
        for mid, level in METHOD_LEVEL.findall(ev):
            have = (catalog.get(mid) or {}).get("evidence_level")
            if have and have != level:
                F.h("R10", f"{name}: {mid} is '{have}' in the methods catalog, not '{level}'")
        find = row.get("finding") or ""
        if ceiling in CLAIM_CEILINGS[:2] and ABOVE_CEILING.search(find):
            F.w("R11", f"{name}: the finding says '{ABOVE_CEILING.search(find).group(0)}' but its ceiling is "
                       f"'{ceiling}'; reword it at the ceiling")
    if PRACTICE.search(text) and not any("validated in independent cohort" in _plain(c).lower()
                                         for t in tables for r in t for c in r[1:]):
        F.w("R11", "the report says 'practice-changing'; no finding is validated in an independent cohort, so "
                   "remove the word or say what validation is still needed")


def check_red_team(F: Findings, root: Path, report: Path) -> None:
    """R12 (warning only; author decision 2026-12-17: the red team never blocks anything)."""
    try:
        import bra_redteam
        rel = report.resolve().relative_to(root.resolve()).as_posix()
        for w in bra_redteam.status(root, rel)["warnings"]:
            F.w("R12", w)
    except Exception as exc:  # noqa: BLE001 - an advisory check must never break the report gate
        F.w("R12", f"red-team status unavailable ({type(exc).__name__}: {exc})")


def check_crosscheck_disclosed(F: Findings, root: Path, text: str) -> None:
    """R13 (warning): a DISAGREE or INCOMPARABLE second implementation is named in the report, and no headline
    keeps confidence above low while one stands. Found by the red-team scorecard 2026-12-17: the reviewer saw a
    hidden DISAGREE in 3 of 3 runs but rated it MEDIUM, so the rule lives in code, not in the prompt."""
    entries = load(root, "Reports/crosscheck.json") or {}
    bad = {k: e.get("status") for k, e in entries.items() if isinstance(e, dict)
           and e.get("status") in ("DISAGREE", "INCOMPARABLE")}
    if not bad:
        return
    for key, status in sorted(bad.items()):
        if status not in text:
            F.w("R13", f"second implementation {status} for {key} is not stated in the report")
    body = _section_deep(text, "Headline review") or ""
    for t in _tables(body):
        for row in t:
            if row and _plain(row[0]).lower().startswith("confidence") and len(row) > 1 \
                    and re.match(r"\s*(moderate|high)\b", _plain(row[1]), re.I):
                F.w("R13", "a headline keeps " + _plain(row[1]).split()[0].lower() + " confidence while a second "
                    "implementation disagrees (" + ", ".join(sorted(bad)) + "); cap it at low")


def check_report(root: Path, report: Path) -> Findings:
    F = check_status(root)
    if not report.is_file():
        F.h("R0", f"{report} not found")
        return F
    if not re.match(r"analysis_report_[\w\-]+_\d{4}-\d{2}-\d{2}\.md$", report.name):
        F.h("R0", "report name must be analysis_report_<slug>_YYYY-MM-DD.md (L026)")
    text = report.read_text(encoding="utf-8")
    heads = [h.strip().lower() for h in re.findall(r"^#{2,3}\s+(?:\d+[.)]\s*)?(.+)$", text, re.M)]
    for sec in REPORT_SECTIONS:
        if not any(h.startswith(sec.lower()) for h in heads):
            F.h("R1", f"section '{sec}' is missing")
    m = re.search(r"^#{2,3}\s+(?:\d+[.)]\s*)?Skills used.*?$(.*?)(?=^#{2,3}\s|\Z)", text, re.M | re.S | re.I)
    if m:
        body = m.group(1)
        if not re.search(r"\|\s*Stage\s*\|.*\|\s*Skill\s*\|", body, re.I):
            F.h("R2", "Skills used must be a table with Stage and Skill columns")
        check_pack_gaps(F, text, body)
    check_headline(F, root, text)
    check_red_team(F, root, report)
    check_crosscheck_disclosed(F, root, text)
    if not re.search(r"\b(seed|random_state)\D{0,12}42\b", text):
        F.h("R3", "Reproducibility must state seed 42")
    if not re.search(r"\b(version|v\d+\.\d+|==\d)", text, re.I):
        F.h("R3", "Reproducibility must list software versions")
    reg = load(root, REGISTRY)
    if reg is None:
        F.h("R4", f"{REGISTRY} is missing; register results with tools/bra_registry.py")
    else:
        results = reg.get("results") or {}
        if not results:
            F.h("R4", "the registry holds no results")
        design = load(root, "bra/design.json")
        receipt_problem: dict = {}
        check_run_status(F, root, text, results)
        for key, e in results.items():
            cur = e.get("current") or {}
            if cur.get("status") in ("retired",):
                continue
            script = cur.get("script")
            if not script:
                F.h("R5", f"registry key {key}: no script; every result must come from a script under scripts/")
                continue
            sp = root / script
            if not sp.is_file():
                F.h("R5", f"registry key {key}: script {script} not found")
                continue
            lf = lint_file(sp, design)
            for x in lf.hard:
                F.h("R5", f"registry key {key} comes from a script that fails lint: {x}")
            rkey = (script, cur.get("source_file") or "")
            if rkey not in receipt_problem:
                receipt_problem[rkey] = receipt_for_output(root, script, cur.get("source_file"))[1]
            if receipt_problem[rkey]:
                F.h("R8", f"registry key {key}: {receipt_problem[rkey]}")
            if cur.get("p") not in (None, "") and not key.endswith(".q") and f"{key}.q" not in results \
                    and not (design or {}).get("multiple_testing") == "none_single_test":
                F.h("R6", f"registry key {key}: has a p-value but no sibling key {key}.q holding its BH-FDR q (L032)")
        if needs_survival(root):                       # results of outcome scripts need a feature frozen first
            cols = outcome_columns(root)
            scripts = sorted({str((e.get("current") or {}).get("script")) for e in results.values()
                              if (e.get("current") or {}).get("script")
                              and (e.get("current") or {}).get("status") != "retired"})
            reading = [s for s in scripts if reads_outcomes(root / s, cols)]
            if reading:
                F.hard += [x for x in check_feature_freeze(root, reading).hard if x not in F.hard]
    return F


def cmd_check(a, fn, title) -> int:
    root = Path(a.root).expanduser().resolve()
    return fn(root).emit(title, a.json)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="BRA gates")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init")
    p.add_argument("--root", required=True)
    p.add_argument("--name", required=True)
    p.add_argument("--question", required=True)
    p.add_argument("--modality", required=True)
    for name in ("intake", "question", "design", "status"):
        p = sub.add_parser(name)
        p.add_argument("--root", required=True)
        p.add_argument("--json", action="store_true")
    p = sub.add_parser("approve")
    p.add_argument("--root", required=True)
    p.add_argument("--stage", choices=("question", "design"), default="design")
    p.add_argument("--by", required=True)
    p.add_argument("--quote", required=True)
    p = sub.add_parser("contrast")
    p.add_argument("--root", required=True)
    p.add_argument("--json", action="store_true")
    p.add_argument("table")
    p = sub.add_parser("inspect")
    p.add_argument("--root", required=True)
    p.add_argument("--json", action="store_true")
    p.add_argument("--method", action="append", help="module id; repeat for several. Default: design.methods")
    p.add_argument("--catalog", help="methods-catalog.json (default: the plugin's)")
    p = sub.add_parser("freeze")
    p.add_argument("--root", required=True)
    p.add_argument("--json", action="store_true")
    p.add_argument("--table", help="the patient-level feature table (default: feature_table.path in the file)")
    p = sub.add_parser("survival")
    p.add_argument("--root", required=True)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("lint")
    p.add_argument("--root")
    p.add_argument("--json", action="store_true")
    p.add_argument("scripts", nargs="+")
    p = sub.add_parser("report")
    p.add_argument("--root", required=True)
    p.add_argument("--json", action="store_true")
    p.add_argument("report")
    a = ap.parse_args(argv)
    if a.cmd == "init":
        return cmd_init(a)
    if a.cmd == "intake":
        return cmd_check(a, check_intake, "intake")
    if a.cmd == "question":
        return cmd_check(a, check_question, "question")
    if a.cmd == "design":
        return cmd_check(a, check_design, "design")
    if a.cmd == "contrast":
        return cmd_contrast(a)
    if a.cmd == "approve":
        return cmd_approve(a)
    if a.cmd == "status":
        return cmd_status(a)
    if a.cmd == "inspect":
        return cmd_inspect(a)
    if a.cmd == "freeze":
        return cmd_freeze(a)
    if a.cmd == "survival":
        return cmd_check(a, check_feature_freeze, "survival")
    if a.cmd == "lint":
        return cmd_lint(a)
    if a.cmd == "report":
        root = Path(a.root).expanduser().resolve()
        rp = Path(a.report)
        rp = rp if rp.is_absolute() else root / rp
        return check_report(root, rp).emit("report", a.json)
    return 2


if __name__ == "__main__":
    sys.exit(main())
