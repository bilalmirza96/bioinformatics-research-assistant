#!/usr/bin/env python3
"""bra_gate.py - the gates of the Bioinformatics Research Assistant (BRA). Standard library only.

A BRA project is a folder holding bra/project.json. Its state lives in bra/ (never specs/ or plans/, which
would make the CRA hooks treat it as a clinical project) and its results in Reports/OMICS_RESULTS_REGISTRY.json.

  python3 bra_gate.py init     --root <dir> --name <name> --question "<question>" --modality scrna|bulk-rna|...
  python3 bra_gate.py intake   --root <dir>          # check bra/intake.json (metadata read from source first)
  python3 bra_gate.py design   --root <dir>          # check bra/design.json against the intake
  python3 bra_gate.py approve  --root <dir> --by "<name>" --quote "<the author's approving words, exactly>"
  python3 bra_gate.py status   --root <dir>          # exit 0 only when intake and design pass and are approved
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
  S6     L059 / L107 myeloid states only through the TAM taxonomy module, never single genes or M1/M2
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
  R7     author directive 2026-11-28: every step the packs do not cover is reported as a pack gap
  D9     BRA-L002: read each tool's own docs and paper, show the benchmarks, and give a reason for every
         setting before the tool is used (doublet tools ran at defaults on author-filtered data, although
         the scDblFinder vignette advises dbr.sd = 1 for that case)
  D10    BRA-L002: every decision is logged for an independent reviewer
"""
from __future__ import annotations

import argparse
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
                              "created": today(), "bra_version": "0.1.0"}, indent=1) + "\n")
    for rel, doc in (("bra/intake.json", INTAKE_TEMPLATE), ("bra/design.json", DESIGN_TEMPLATE)):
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
DESIGN_TEMPLATE = {
    "question": "", "exploratory": False,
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


# ----------------------------------------------------------------------------------------------- design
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
    log = str(doc.get("decision_log") or "").strip()
    if not log or not (root / log).is_file():
        F.h("D10", "decision_log must name an existing file (bra/decisions.md): log every decision for an "
                   "independent reviewer (BRA-L002)")
    return F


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
        elif not any(b.get("independent") for b in bench):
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


def cmd_approve(a) -> int:
    root = Path(a.root).expanduser().resolve()
    for chk in (check_intake(root), check_design(root)):
        if chk.hard:
            print("bra_gate: cannot record approval; fix the hard findings first:")
            for x in chk.hard:
                print("  " + x)
            return 1
    if len(a.quote.strip()) < 3:
        print("bra_gate: --quote must hold the author's approving words, copied exactly")
        return 2
    rec = {"by": a.by, "quote": a.quote, "date": today(),
           "files": {rel: sha256(root / rel) for rel in APPROVED_FILES}}
    (root / "bra" / "approvals").mkdir(parents=True, exist_ok=True)
    (root / APPROVAL).write_text(json.dumps(rec, indent=1) + "\n")
    print(f"approval recorded in {APPROVAL}; any later edit to intake or design reopens it")
    return 0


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


def cmd_status(a) -> int:
    root = Path(a.root).expanduser().resolve()
    F = Findings()
    for chk in (check_intake(root), check_design(root), check_approval(root)):
        F.hard += chk.hard
        F.warn += chk.warn
    return F.emit("status", a.json)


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
TAX = re.compile(r"tam_taxonomy|score_states|score_ontogeny")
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

    # S6 myeloid states
    if M1M2.search(code):
        hit("S6", "M1/M2 labels; myeloid states come from templates/tam-taxonomy (L059)")
    if MYELOID.search(code) and re.search(r"(state|subtype|polariz|annotat)", code, re.I) and not TAX.search(code):
        hit("S6", "myeloid state work without the TAM taxonomy module (L059, L107)", warn=True)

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
    "Results", "Sensitivity analyses", "Validation", "Limitations", "Reproducibility", "Files",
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


def check_report(root: Path, report: Path) -> Findings:
    F = Findings()
    for chk in (check_intake(root), check_design(root), check_approval(root)):
        F.hard += chk.hard
        F.warn += chk.warn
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
            if cur.get("p") not in (None, "") and not key.endswith(".q") and f"{key}.q" not in results \
                    and not (design or {}).get("multiple_testing") == "none_single_test":
                F.h("R6", f"registry key {key}: has a p-value but no sibling key {key}.q holding its BH-FDR q (L032)")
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
    for name in ("intake", "design", "status"):
        p = sub.add_parser(name)
        p.add_argument("--root", required=True)
        p.add_argument("--json", action="store_true")
    p = sub.add_parser("approve")
    p.add_argument("--root", required=True)
    p.add_argument("--by", required=True)
    p.add_argument("--quote", required=True)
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
    if a.cmd == "design":
        return cmd_check(a, check_design, "design")
    if a.cmd == "approve":
        return cmd_approve(a)
    if a.cmd == "status":
        return cmd_status(a)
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
