"""Tests for the BRA gates, lint, guard, registry wrapper, input inspection, run receipts and skill text. Run: python3 -m pytest -q tools/tests"""
from __future__ import annotations

import gzip
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

PLUGIN = Path(__file__).resolve().parents[2]
TOOLS = PLUGIN / "tools"
sys.path.insert(0, str(TOOLS))
import bra_gate as G  # noqa: E402
import bra_inspect as BI  # noqa: E402

GUARD = PLUGIN / "hooks" / "bra_guard.py"
QUOTE = "Yes, approved, go ahead with the pseudobulk design"


# ------------------------------------------------------------------------------------------- fixtures
GOOD_TOOL = {"name": "scDblFinder", "version": "1.26.9", "task": "doublet scores per sample",
             "author_docs": ["https://plger.github.io/scDblFinder/articles/scDblFinder.html"],
             "paper": "Germain et al. 2021 F1000Research",
             "benchmarks": [{"source": "Neavin et al. 2024 Genome Biology", "independent": True,
                             "finding": "among the best doublet tools"}],
             "settings": {"dbr.sd": {"value": 1, "reason": "author-filtered data; cells loaded not known (vignette)"},
                          "samples": {"value": "capture id", "reason": "doublets form only within one capture"}}}


GOOD_QUESTION = {"decision": "run the validation cohort if the state rises after treatment",
                 "aim": "confirmatory", "question_type": "differential_expression",
                 "population": "adults with resectable esophageal cancer", "specimen": "tumor biopsy",
                 "timepoint": "longitudinal", "comparison": "post vs pre", "endpoint": "gene expression per cell type",
                 "time_origin": "", "unit_of_inference": "patient", "smallest_effect": "log2 fold change of 1",
                 "treatment_arms": "treated_only", "narrowed_claim": "", "validation_cohort": "",
                 "no_validation_reason": "no second cohort exists", "landmark": ""}
QUESTION_QUOTE = "Yes, that is the question I want answered"


def write_question(root: Path, approve: bool = True, **over) -> dict:
    q = dict(GOOD_QUESTION, **over)
    (root / "bra/question.json").write_text(json.dumps(q))
    if approve:
        assert G.main(["approve", "--root", str(root), "--stage", "question", "--by", "Author",
                       "--quote", QUESTION_QUOTE]) == 0
    return q


def q_codes(root: Path) -> set:
    return {x.split(":")[0] for x in G.check_question(root).hard}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def make_project(tmp: Path, *, paired: bool = True, n_pat: int = 4, approve: bool = False) -> Path:
    root = tmp / "proj"
    assert G.main(["init", "--root", str(root), "--name", "T", "--question", "q", "--modality", "scrna"]) == 0
    raw = root / "data/raw/counts.h5"
    raw.write_bytes(b"synthetic")
    samples = []
    for i in range(1, n_pat + 1):
        for tp in (("pre", "post") if paired else ("pre",)):
            samples.append({"sample_id": f"P{i}_{tp}", "dataset": "D1", "patient_id": f"P{i}",
                            "condition": tp, "timepoint": tp, "tissue": "tumor", "batch": "b1",
                            "label_source": "GEO series matrix !Sample_characteristics_ch1 'timepoint'"})
    if not paired:  # two groups of different patients
        for i, s in enumerate(samples):
            s["condition"] = "A" if i % 2 == 0 else "B"
    intake = {"datasets": [{"id": "D1", "accession": "GSE000001", "metadata_source": "https://example.org/GSE000001_series_matrix.txt",
                            "organism": "human", "assay": "10x 3p v3",
                            "raw_files": [{"path": "data/raw/counts.h5", "sha256": sha(raw), "copied_from": "https://example.org"}]}],
              "samples": samples, "pairing": "paired" if paired else "none", "metadata_verified": True}
    (root / "bra/intake.json").write_text(json.dumps(intake))
    q = write_question(root, comparison="post vs pre" if paired else "A vs B")
    design = dict(G.DESIGN_TEMPLATE, question="post vs pre", paired=paired,
                  estimand={"comparison": q["comparison"], "unit": "patient", "population": q["population"],
                            "endpoint": q["endpoint"]},
                  comparison={"variable": "condition", "groups": ["pre", "post"] if paired else ["A", "B"]},
                  small_cohort_sensitivity={"leave_one_patient_out": True, "dominance_check": True},
                  validation={"type": "none", "datasets": [], "reason": "no second cohort exists"},
                  tools=[GOOD_TOOL])
    (root / "bra/design.json").write_text(json.dumps(design))
    if approve:
        assert G.main(["approve", "--root", str(root), "--by", "Author", "--quote", QUOTE]) == 0
    return root


GOOD_PY = """import scanpy as sc
from statsmodels.stats.multitest import multipletests
adata = sc.read_h5ad("data/raw/x.h5ad")
sc.pp.filter_cells(adata, min_genes=200)
sc.pp.normalize_total(adata)
sc.pp.log1p(adata)
sc.pp.neighbors(adata, random_state=42)
sc.tl.leiden(adata, random_state=42)
"""


def lint_codes(tmp: Path, code: str, name: str = "s.py", design: dict | None = None) -> tuple[set, set]:
    p = tmp / name
    p.write_text(code)
    F = G.lint_file(p, design)
    return {x.split(":")[0] for x in F.hard}, {x.split(":")[0] for x in F.warn}


def run_guard(event: str, payload: dict) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-S", str(GUARD), event], input=json.dumps(payload),
                          capture_output=True, text=True)


def transcript(tmp: Path, *texts: str) -> str:
    p = tmp / "t.jsonl"
    with p.open("w") as f:
        for t in texts:
            f.write(json.dumps({"type": "user", "message": {"role": "user", "content": t}}) + "\n")
        f.write(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "fake " + QUOTE}]}}) + "\n")
    return str(p)


# ------------------------------------------------------------------------------------------- intake / design
def test_clean_project_passes(tmp_path):
    root = make_project(tmp_path)
    assert not G.check_intake(root).hard
    assert not G.check_design(root).hard


def test_intake_filename_label_and_missing_patient(tmp_path):
    root = make_project(tmp_path)
    doc = json.loads((root / "bra/intake.json").read_text())
    doc["samples"][0]["label_source"] = "suffix _1 means tumor"
    doc["samples"][1]["patient_id"] = ""
    doc["metadata_verified"] = False
    (root / "bra/intake.json").write_text(json.dumps(doc))
    codes = {x.split(":")[0] for x in G.check_intake(root).hard}
    assert {"I2", "I3", "I6"} <= codes


def test_intake_placeholder_labels_count_as_missing(tmp_path):
    """BRA-L003: 18 libraries reached a finished QC with cancer of origin "not stated"; presence checks passed it."""
    root = make_project(tmp_path)
    doc = json.loads((root / "bra/intake.json").read_text())
    doc["samples"][0]["tissue"] = "Not stated"
    doc["samples"][1]["patient_id"] = "unknown"
    doc["samples"][2]["tissue"] = "unknown primary"          # a real clinical category
    (root / "bra/intake.json").write_text(json.dumps(doc))
    hard = [x for x in G.check_intake(root).hard if x.startswith("I7")]
    assert len(hard) == 2 and any("tissue" in x for x in hard) and any("patient_id" in x for x in hard)
    doc["label_exceptions"] = [{"sample_id": doc["samples"][0]["sample_id"], "field": "tissue",
                                "source": "paper and GEO searched; no site given", "reason": "not reported"},
                               {"sample_id": doc["samples"][1]["sample_id"], "field": "patient_id", "source": ""}]
    (root / "bra/intake.json").write_text(json.dumps(doc))
    hard = [x for x in G.check_intake(root).hard if x.startswith("I7")]
    assert len(hard) == 1 and "patient_id" in hard[0]          # an exception without a source does not count


def test_intake_datasets_path_and_sha_drift(tmp_path):
    root = make_project(tmp_path)
    doc = json.loads((root / "bra/intake.json").read_text())
    doc["datasets"][0]["raw_files"].append({"path": "/x/Claude_Research/Datasets/Lung/a.csv", "sha256": "0"})
    (root / "bra/intake.json").write_text(json.dumps(doc))
    (root / "data/raw/counts.h5").write_bytes(b"changed")
    hard = G.check_intake(root).hard
    assert any("Datasets/" in x for x in hard) and any("differs" in x for x in hard)


def test_design_tools_need_docs_benchmarks_and_reasons(tmp_path):
    """BRA-L002: doublet tools ran at defaults on author-filtered data; the vignette advised dbr.sd = 1."""
    root = make_project(tmp_path)
    assert not G.check_design(root).hard
    d = json.loads((root / "bra/design.json").read_text())
    d["tools"] = []
    (root / "bra/design.json").write_text(json.dumps(d))
    assert any(x.startswith("D9") for x in G.check_design(root).hard)
    t = dict(GOOD_TOOL, author_docs=[], benchmarks=[], settings={"dbr.sd": {"value": "default", "reason": ""}})
    d["tools"] = [t]
    (root / "bra/design.json").write_text(json.dumps(d))
    hard = [x for x in G.check_design(root).hard if x.startswith("D9")]
    assert any("author_docs" in x for x in hard) and any("benchmark" in x for x in hard)
    assert any("dbr.sd" in x for x in hard)
    d["tools"] = [dict(GOOD_TOOL, benchmarks=[{"source": "Germain 2021", "independent": False}])]
    (root / "bra/design.json").write_text(json.dumps(d))
    F = G.check_design(root)
    assert not F.hard and any(x.startswith("D9") for x in F.warn)


def test_design_needs_decision_log(tmp_path):
    root = make_project(tmp_path)
    assert (root / "bra/decisions.md").is_file()
    (root / "bra/decisions.md").unlink()
    assert any(x.startswith("D10") for x in G.check_design(root).hard)


def test_template_tool_entry_fails(tmp_path):
    root = make_project(tmp_path)
    d = json.loads((root / "bra/design.json").read_text())
    d["tools"] = [dict(G.DESIGN_TEMPLATE["tools"][0], name="X", version="1", task="t", paper="p",
                       author_docs=["u"], benchmarks=[{"source": "b", "independent": True}])]
    (root / "bra/design.json").write_text(json.dumps(d))
    assert any("<parameter>" in x for x in G.check_design(root).hard)


def test_design_cell_level_pseudoreplication(tmp_path):
    root = make_project(tmp_path)
    d = json.loads((root / "bra/design.json").read_text())
    d["test_level"] = "cell"
    (root / "bra/design.json").write_text(json.dumps(d))
    assert any(x.startswith("D3") for x in G.check_design(root).hard)


def test_design_paired_mismatch_and_small_cohort(tmp_path):
    root = make_project(tmp_path)
    d = json.loads((root / "bra/design.json").read_text())
    d["paired"] = False
    d["small_cohort_sensitivity"] = {"leave_one_patient_out": False}
    (root / "bra/design.json").write_text(json.dumps(d))
    codes = {x.split(":")[0] for x in G.check_design(root).hard}
    assert {"D6", "D7"} <= codes


def test_design_one_patient_per_group(tmp_path):
    root = make_project(tmp_path, paired=False, n_pat=2)
    assert any(x.startswith("D5") for x in G.check_design(root).hard)


def test_approval_records_and_drift_reopens(tmp_path):
    root = make_project(tmp_path, approve=True)
    assert not G.check_approval(root).hard
    d = json.loads((root / "bra/design.json").read_text())
    d["multiple_testing"] = "holm"
    (root / "bra/design.json").write_text(json.dumps(d))
    assert any(x.startswith("A2") for x in G.check_approval(root).hard)


def test_approve_refused_when_design_fails(tmp_path):
    root = make_project(tmp_path)
    d = json.loads((root / "bra/design.json").read_text())
    d["seed"] = 7
    (root / "bra/design.json").write_text(json.dumps(d))
    assert G.main(["approve", "--root", str(root), "--by", "A", "--quote", QUOTE]) == 1


# ------------------------------------------------------------------------------------------- lint
def test_lint_clean_script(tmp_path):
    hard, _ = lint_codes(tmp_path, GOOD_PY)
    assert not hard


def test_lint_seed_missing_and_wrong(tmp_path):
    hard, _ = lint_codes(tmp_path, GOOD_PY.replace("sc.tl.leiden(adata, random_state=42)", "sc.tl.leiden(adata)"))
    assert "S1" in hard
    hard, _ = lint_codes(tmp_path, GOOD_PY + "sc.tl.umap(adata, random_state=0)\n")
    assert "S1" in hard


def test_lint_seed_multiline_call(tmp_path):
    code = GOOD_PY + "from sklearn.model_selection import train_test_split\nX, Y = train_test_split(\n    a, b,\n    random_state=42)\n"
    hard, _ = lint_codes(tmp_path, code)
    assert "S1" not in hard


def test_lint_r_seed(tmp_path):
    hard, _ = lint_codes(tmp_path, "obj <- RunUMAP(obj)\n", name="s.R")
    assert "S1" in hard
    hard, _ = lint_codes(tmp_path, "set.seed(42)\nobj <- RunUMAP(obj)\n", name="s.R")
    assert "S1" not in hard


def test_lint_qc_order(tmp_path):
    code = "import scanpy as sc\nsc.pp.normalize_total(a)\nsc.pp.filter_cells(a, min_genes=200)\n"
    assert "S2" in lint_codes(tmp_path, code)[0]
    code = "import scanpy as sc\nsc.pp.normalize_total(a)\n"
    assert "S2" in lint_codes(tmp_path, code)[0]
    code = "# bra-lint: allow S2 qc ran in scripts/01_qc.py\nimport scanpy as sc\nsc.pp.normalize_total(a)\n"
    hard, warn = lint_codes(tmp_path, code)
    assert "S2" not in hard and "S2" in warn


def test_lint_allow_needs_reason(tmp_path):
    code = "# bra-lint: allow S2\nimport scanpy as sc\nsc.pp.normalize_total(a)\n"
    assert "S2" in lint_codes(tmp_path, code)[0]


def test_lint_pvalues_need_adjustment(tmp_path):
    code = "from scipy.stats import mannwhitneyu\np = mannwhitneyu(a, b).pvalue\n"
    assert "S3" in lint_codes(tmp_path, code)[0]
    code += "from statsmodels.stats.multitest import multipletests\nq = multipletests([p], method='fdr_bh')[1]\n"
    assert "S3" not in lint_codes(tmp_path, code)[0]


def test_lint_auroc_needs_bootstrap(tmp_path):
    code = "from sklearn.metrics import roc_auc_score\nauc = roc_auc_score(y, s)\n"
    assert "S4" in lint_codes(tmp_path, code)[0]
    code += "from scipy.stats import bootstrap\nci = bootstrap((y, s), f, paired=True, method='BCa', random_state=42)\n"
    assert "S4" not in lint_codes(tmp_path, code)[0]


def test_lint_paired_design_unpaired_test(tmp_path):
    code = "from scipy.stats import mannwhitneyu\nfrom statsmodels.stats.multitest import multipletests\np=mannwhitneyu(a,b)\nq=multipletests(p)\n"
    assert "S5" in lint_codes(tmp_path, code, design={"paired": True})[0]
    assert "S5" not in lint_codes(tmp_path, code, design={"paired": False})[0]


def test_lint_m1m2_and_genie(tmp_path):
    assert "S6" in lint_codes(tmp_path, "labels = {'c1': 'M1', 'c2': 'M2'}\n")[0]
    assert "S7" in lint_codes(tmp_path, "import pandas as pd\nm = pd.read_csv('data_mutations_extended.txt', sep='\\t')\n")[0]



def test_lint_s6_accepts_cell_taxonomy(tmp_path):
    """2026-12-08: myeloid states may come from the cell taxonomy module (TAM module is a crosswalk)."""
    with_ct = "import cell_taxonomy as CT\nCT.score_states(adata, 'Myeloid', lineage_mask=m)  # macrophage state annotation\n"
    without = "adata.obs['state'] = 'macrophage SPP1'  # macrophage state annotation\n"
    hard_ct, warn_ct = lint_codes(tmp_path, with_ct)
    hard_no, warn_no = lint_codes(tmp_path, without)
    assert "S6" not in hard_ct | warn_ct
    assert "S6" in warn_no

def test_lint_comment_does_not_count_as_code(tmp_path):
    code = "import scanpy as sc\n# sc.tl.leiden(adata)\n"
    assert "S1" not in lint_codes(tmp_path, code)[0]


def test_lint_notebook(tmp_path):
    nb = {"cells": [{"cell_type": "code", "source": ["import scanpy as sc\n", "sc.tl.leiden(a)\n"]}]}
    p = tmp_path / "n.ipynb"
    p.write_text(json.dumps(nb))
    assert any(x.startswith("S1") for x in G.lint_file(p, None).hard)


# ------------------------------------------------------------------------------------------- guard
def test_guard_outside_project_allows(tmp_path):
    r = run_guard("bash", {"tool_input": {"command": "python3 scripts/01_qc.py"}, "cwd": str(tmp_path)})
    assert r.returncode == 0


def test_guard_blocks_script_before_approval(tmp_path):
    root = make_project(tmp_path)
    (root / "scripts/01_qc.py").write_text(GOOD_PY)
    r = run_guard("bash", {"tool_input": {"command": "python3 scripts/01_qc.py"}, "cwd": str(root)})
    assert r.returncode == 2 and "approve" in r.stderr


def test_guard_allows_clean_script_after_approval(tmp_path):
    root = make_project(tmp_path, approve=True)
    (root / "scripts/01_qc.py").write_text(GOOD_PY)
    r = run_guard("bash", {"tool_input": {"command": "cd " + str(root) + " && python3 scripts/01_qc.py"}, "cwd": str(root)})
    assert r.returncode == 0, r.stderr


def test_guard_blocks_lint_failure(tmp_path):
    root = make_project(tmp_path, approve=True)
    (root / "scripts/02_cluster.py").write_text("import scanpy as sc\nsc.tl.leiden(a)\n")
    r = run_guard("bash", {"tool_input": {"command": f"python3 {root}/scripts/02_cluster.py"}, "cwd": str(tmp_path)})
    assert r.returncode == 2 and "S1" in r.stderr


def test_guard_reading_a_script_is_allowed(tmp_path):
    root = make_project(tmp_path)
    (root / "scripts/01_qc.py").write_text("sc.tl.leiden(a)\n")
    r = run_guard("bash", {"tool_input": {"command": "cat scripts/01_qc.py"}, "cwd": str(root)})
    assert r.returncode == 0


def test_guard_pipeline_needs_approval(tmp_path):
    root = make_project(tmp_path)
    r = run_guard("bash", {"tool_input": {"command": "nextflow run nf-core/scrnaseq -profile docker"}, "cwd": str(root)})
    assert r.returncode == 2


def test_guard_approval_quote_must_be_typed_by_user(tmp_path):
    root = make_project(tmp_path)
    cmd = f'python3 {TOOLS}/bra_gate.py approve --root {root} --by Author --quote "{QUOTE}"'
    t_no = transcript(tmp_path, "please run the design check")
    r = run_guard("bash", {"tool_input": {"command": cmd}, "cwd": str(root), "transcript_path": t_no})
    assert r.returncode == 2
    t_yes = transcript(tmp_path, "looks right. " + QUOTE + ".")
    r = run_guard("bash", {"tool_input": {"command": cmd}, "cwd": str(root), "transcript_path": t_yes})
    assert r.returncode == 0, r.stderr


def test_guard_blocks_shell_write_to_approvals(tmp_path):
    root = make_project(tmp_path)
    r = run_guard("bash", {"tool_input": {"command": "echo '{}' > bra/approvals/design.json"}, "cwd": str(root)})
    assert r.returncode == 2


def test_guard_blocks_file_tool_write_to_approvals(tmp_path):
    root = make_project(tmp_path)
    r = run_guard("write", {"tool_input": {"file_path": str(root / "bra/approvals/design.json")}, "cwd": str(root)})
    assert r.returncode == 2
    r = run_guard("write", {"tool_input": {"file_path": str(root / "bra/design.json")}, "cwd": str(root)})
    assert r.returncode == 0


# ------------------------------------------------------------------------------------------- report
HEADLINE_ROWS = {"Finding": "The x score is higher after treatment (association)",
                 "Effect (95% CI)": "log2 fold change 1.2 (95% CI 0.1 to 2.0), q = 0.04 [DE.x]",
                 "Denominator": "4 patients, 4 complete pairs; 1,900 cells",
                 "Strongest alternative explanation": "Fewer cells were recovered from treated tissue",
                 "Positive control": "Known treatment-induced genes rise in the same contrast",
                 "Negative control": "Not run: housekeeping-gene scores should not differ",
                 "Confidence": "low - negative control pending",
                 "Claim ceiling": "association",
                 "Method evidence": "pseudobulk_deseq2_edger: peer_reviewed; project scoring script: not in catalog",
                 "Next decision": "report as exploratory"}


def headline(**over) -> str:
    """One headline table (report section 12). A value of None drops the row."""
    rows = {**HEADLINE_ROWS, **{k.replace("_", " "): v for k, v in over.items()}}
    return "| Item | Entry |\n|---|---|\n" + "\n".join(f"| {k} | {v} |" for k, v in rows.items() if v is not None)


REPORT = "\n".join(f"## {i}. {s}\n{headline() if s == 'Headline review' else 'text'}\n"
                   for i, s in enumerate(G.REPORT_SECTIONS, 1))


def write_registry(root: Path, script: str) -> None:
    reg = {"results": {"DE.x": {"label": "x", "current": {"value": "1.2", "ci": [0.1, 2], "p": "0.01", "q": "0.04",
                                                           "script": script, "status": "current"}, "history": []},
                       "DE.x.q": {"label": "x q", "current": {"value": "0.04", "script": script, "status": "current"}, "history": []}}}
    (root / G.REGISTRY).write_text(json.dumps(reg))


def fake_receipt(root: Path, script: str, exit_status: int = 0, stamp: str = "20261128T120000Z") -> str:
    """A receipt as `bra_registry.py run` writes it, for a run that wrote one file under Reports/."""
    out = root / f"Reports/out_{Path(script).stem}.json"
    if not out.exists():
        out.write_text("{}")
    st = out.stat()
    rid = f"{Path(script).stem}-{stamp}"
    rec = {"id": rid, "script": script, "script_sha256": sha(root / script), "exit_status": exit_status,
           "status": "success" if exit_status == 0 else "failed",
           "end_utc": f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:8]}T{stamp[9:11]}:{stamp[11:13]}:{stamp[13:15]}Z",
           "outputs": [{"path": out.relative_to(root).as_posix(), "sha256": sha(out), "size": st.st_size,
                        "mtime_ns": st.st_mtime_ns}]}
    (root / "bra/runs").mkdir(exist_ok=True)
    (root / f"bra/runs/{rid}.json").write_text(json.dumps(rec))
    return rid


def status_table(*rows: str) -> str:
    return "| Result | Planned | Ran (receipt id) | Verified (registry key) |\n|---|---|---|---|\n" + "\n".join(rows)


def report_body(results: str) -> str:
    body = REPORT.replace("## 5. Skills used\ntext", "## 5. Skills used\n| Stage | Script | Skill | Tool |\n|---|---|---|---|\n| 1 | s | bio-x | scanpy |")
    body = body.replace("## 14. Reproducibility\ntext", "## 14. Reproducibility\nseed 42; scanpy version 1.12.4")
    body = body.replace("## 6. Pack gaps\ntext", "## 6. Pack gaps\nNo pack gaps.")
    return body.replace("## 9. Results\ntext", "## 9. Results\n" + results)


def test_report_gate(tmp_path):
    root = make_project(tmp_path, approve=True)
    (root / "scripts/01_qc.py").write_text(GOOD_PY)
    write_registry(root, "scripts/01_qc.py")
    rid = fake_receipt(root, "scripts/01_qc.py")
    rp = root / "Reports/analysis_report_test_2026-11-28.md"
    rp.write_text(report_body(status_table(f"| DE x | yes | {rid} | DE.x |")))
    F = G.check_report(root, rp)
    assert not F.hard, F.hard
    (root / "scripts/01_qc.py").write_text("sc.tl.leiden(a)\n")   # script no longer lint-clean
    assert any(x.startswith("R5") for x in G.check_report(root, rp).hard)
    reg = json.loads((root / G.REGISTRY).read_text())
    del reg["results"]["DE.x.q"]
    (root / G.REGISTRY).write_text(json.dumps(reg))
    assert any(x.startswith("R6") for x in G.check_report(root, rp).hard)


def _gap_report(root: Path, gaps_section: str) -> Path:
    (root / "scripts/01_qc.py").write_text(GOOD_PY)
    write_registry(root, "scripts/01_qc.py")
    rid = fake_receipt(root, "scripts/01_qc.py")
    body = REPORT.replace("## 5. Skills used\ntext", "## 5. Skills used\n| Stage | Script | Skill | Tool |\n|---|---|---|---|\n"
                          "| 1 QC | s | bio-x | scanpy |\n| 2 Velocity | s | none (gap) | custom |")
    body = body.replace("## 9. Results\ntext", "## 9. Results\n" + status_table(f"| DE x | yes | {rid} | DE.x |"))
    body = body.replace("## 14. Reproducibility\ntext", "## 14. Reproducibility\nseed 42; scanpy version 1.12.4")
    body = body.replace("## 6. Pack gaps\ntext", "## 6. Pack gaps\n" + gaps_section)
    rp = root / "Reports/analysis_report_gap_2026-11-28.md"
    rp.write_text(body)
    return rp


def test_pack_gap_must_be_reported(tmp_path):
    root = make_project(tmp_path, approve=True)
    r7 = lambda rp: [x for x in G.check_report(root, rp).hard if x.startswith("R7")]  # noqa: E731
    assert r7(_gap_report(root, "No pack gaps."))                      # gap stage hidden behind 'No pack gaps'
    assert r7(_gap_report(root, "Velocity was custom."))               # not a table
    table = "| Stage | What was needed | Searched | Closest skill and why it does not fit |\n|---|---|---|---|\n"
    assert r7(_gap_report(root, table + "| 3 Other | x | grep velocity | none |"))      # gap stage not listed
    assert r7(_gap_report(root, table + "| 2 Velocity | velocity | - | none |"))       # no search recorded
    assert not r7(_gap_report(root, table + "| 2 Velocity | RNA velocity | grep 'velocity' skill-index.tsv | scvelo lacks Y |"))


def test_report_missing_sections(tmp_path):
    root = make_project(tmp_path, approve=True)
    rp = root / "Reports/analysis_report_test_2026-11-28.md"
    rp.write_text("## 1. Question\nx\n")
    codes = {x.split(":")[0] for x in G.check_report(root, rp).hard}
    assert {"R1", "R3", "R4"} <= codes


# ------------------------------------------------------------------------------------------- registry wrapper
def test_registry_refuses_unlinted_script(tmp_path):
    root = make_project(tmp_path, approve=True)
    (root / "scripts/02.py").write_text("sc.tl.leiden(a)\n")
    r = subprocess.run([sys.executable, str(TOOLS / "bra_registry.py"), "--root", str(root), "upsert", "--id", "x",
                        "--label", "x", "--value", "1", "--script", "scripts/02.py"], capture_output=True, text=True)
    assert r.returncode != 0 and "lint" in r.stderr


def test_registry_refuses_master_registry_flag(tmp_path):
    root = make_project(tmp_path, approve=True)
    r = subprocess.run([sys.executable, str(TOOLS / "bra_registry.py"), "--root", str(root), "render", "--registry", "x"],
                       capture_output=True, text=True)
    assert r.returncode != 0


# ------------------------------------------------------------------------------------------- skill text and index
def test_router_is_small_and_routes_every_stage():
    text = (PLUGIN / "skills/bioinformatics-research-assistant/SKILL.md").read_text()
    assert len(text.split()) * 1.33 < 1000, "router over its 1000-token budget"
    for stage in ("project-init", "intake", "question", "design", "analyze", "survival", "report", "resume-project"):
        assert f"skills/internal/{stage}/SKILL.md" in text
        assert (PLUGIN / f"skills/internal/{stage}/SKILL.md").is_file()


def test_no_analysis_skills_of_our_own():
    # Author directive A4 (2026-12-02) replaces "methods come only from bioSkills and K-Dense" (2026-11-28): pack
    # skills first, then BRA modules built from published code, each labelled. Modules live in modules/, never in
    # skills/: BRA has eight stages and a shared taxonomy review skill, so
    # 112 modules add no skill descriptions to a session.
    found = sorted(p.parent.name for p in (PLUGIN / "skills").rglob("SKILL.md"))
    assert found == sorted(["bioinformatics-research-assistant", "project-init", "intake", "question", "design", "analyze",
                            "survival", "report", "resume-project", "taxonomy"]), found
    router = (PLUGIN / "skills/bioinformatics-research-assistant/SKILL.md").read_text()
    for needle in ("Pack skills first, then BRA modules", "BRA writes no new algorithm", "`BRA module`",
                   "`peer_reviewed`, `preprint`,", "A preprint is allowed and labelled", "modules/SCHEMA.md",
                   "Cap every claim"):
        assert needle in router, needle
    assert "come only from" not in router
    analyze = (PLUGIN / "skills/internal/analyze/SKILL.md").read_text()
    assert "Skill: BRA module <id>" in analyze and "Skill: none (gap)" in analyze


def test_taxonomy_preserves_ambiguous_and_missing_labels(tmp_path):
    from bra_taxonomy import lookup
    path = tmp_path / 'catalog.json'
    assert lookup('A', path)['status'] == 'unavailable'
    states = {'A': {'synonyms': [{'state': 'Broad'}, {'state': 'Alias'}]},
              'B': {'synonyms': [{'state': 'Broad'}]}}
    path.write_text(json.dumps({'version': 'fixture', 'lineages': {'L': {'states': states}}}))
    assert lookup('A', path)['status'] == 'record_found'
    assert lookup('Alias', path)['status'] == 'candidate_only'
    shared = lookup(' broad ', path)
    assert shared['status'] == 'ambiguous' and shared['assignment'] is None
    assert {m['id'] for m in shared['matches']} == {'A', 'B'}
    assert lookup('missing', path)['status'] == 'gap'
    assert lookup('missing', path)['gap']


def test_bra_scoring_edition_preserves_pins_and_separates_names(monkeypatch, tmp_path):
    from bra_taxonomy import DEFAULT, EDITION, catalog_path, lookup
    monkeypatch.delenv('BRA_TAXONOMY_JSON', raising=False)
    assert catalog_path() == DEFAULT
    assert lookup('AT0')['version'] == EDITION
    assert lookup('pre-TB secretory')['status'] == 'gap'
    assert lookup('Mono_FCG3RA')['matches'][0]['matched_fields'] == ['search_alias']
    assert lookup('Mono_FCGR3A')['matches'][0]['record']['type_specimen']['state'] == 'Mono_FCGR3A'
    monkeypatch.setenv('BRA_TAXONOMY_JSON', str(tmp_path / 'pin.json'))
    assert lookup('AT0')['status'] == 'unavailable'
    assert catalog_path(DEFAULT) == DEFAULT


def test_bra_scoring_edition_withholds_unresolved_and_conflicting_genes():
    from bra_taxonomy import DEFAULT
    catalog = json.loads(DEFAULT.read_text(encoding='utf8'))
    for group in catalog['lineages'].values():
        for state in group['states'].values():
            tiers = state.get('marker_evidence', {})
            held = set(tiers.get('D', [])) | set(tiers.get('X', []))
            identity = catalog['identity'][state['identity']]
            programme = catalog['programmes'].get(state.get('programme'), {})
            for panel in (state, identity, programme):
                assert held.isdisjoint(panel.get('genes', []))
            assert held.isdisjoint(state.get('specific_genes', []))
            assert set(state.get('countermarker_conflicts', [])).isdisjoint(state.get('anti_genes', []))
            assert not any(c in state.get('synonyms', []) for c in state.get('comparators', []))
    private = catalog['sibling_groups']['SIB.bgc_bmem_bna']['private_genes']['BPL.BGC']
    assert {'MARCKSL1', 'HMGN1'}.isdisjoint(private)


def test_taxonomy_index_refresh_and_isolation(tmp_path, monkeypatch):
    from bra_taxonomy import lookup
    from bra_taxonomy_index import GUIDE, section
    monkeypatch.setenv('BRA_TAXONOMY_CACHE', str(tmp_path / 'cache'))
    path = tmp_path / 'pin.json'
    def write(label):
        path.write_text(json.dumps({'version': 'custom', 'lineages': {
            'L': {'states': {'custom': {'label': label}}}}}))
    write('Old')
    lookup('Old', path)['matches'][0]['record']['label'] = 'mutated'
    assert lookup('Old', path)['matches'][0]['record']['label'] == 'Old'
    write('Replacement')
    assert lookup('Old', path)['status'] == 'gap'
    assert lookup('Replacement', path)['status'] == 'candidate_only'
    assert not (tmp_path / 'cache').exists()
    key = 'MYL.MDM.ifn1_antiviral'
    original = section(GUIDE / 'supplements.md', key)
    assert 'CMPK2' in original and (tmp_path / 'cache' / 'taxonomy-v1.sqlite').exists()
    monkeypatch.setenv('BRA_TAXONOMY_CACHE', 'off')
    assert section(GUIDE / 'supplements.md', key) == original


def test_taxonomy_site_ambiguity_and_project_counterevidence(tmp_path, monkeypatch):
    from bra_taxonomy import lookup, DEFAULT, EDITION
    from bra_taxonomy_review import SPP1
    monkeypatch.setenv('BRA_TAXONOMY_CACHE', 'off')
    folder = tmp_path / 'bra'
    folder.mkdir()
    intake = folder / 'intake.json'
    intake.write_text('{"samples":[{"tissue":"lung"}]}')
    result = lookup(SPP1, DEFAULT, root=tmp_path)
    hit = result['matches'][0]
    assert hit['hierarchy']['identity'] == 'MYL.MDM'
    assert hit['confidence']['assignment'] == 'unassessed'
    assert hit['differential']['alternatives']
    assert all('@bon' not in a['id'] for a in hit['differential']['alternatives'])
    assert result['stopping_rule']['action'] == 'stop_at_record'
    intake.write_text('{"samples":[{"tissue":"lung"},{"tissue":"bone"}]}')
    assert lookup(SPP1, DEFAULT, root=tmp_path)['tissue'] is None
    claim = {'id': 'test', 'taxonomy_id': SPP1, 'taxonomy_version': EDITION,
             'contradictions': ['source'], 'confidence': {'assignment': 'high'}}
    (folder / 'evidence.json').write_text(json.dumps({'claims': [claim]}))
    result = lookup(SPP1, DEFAULT, root=tmp_path, tissue='bone')
    assert result['stopping_rule']['action'] == 'qualify_claim'
    assert result['matches'][0]['confidence']['project_reviews'][0]['recorded_only'] == {}
    assert lookup('pre-TB secretory', DEFAULT, root=tmp_path)['stopping_rule']['action'] == 'preserve_source'
    broader = lookup('MYL.MDM', DEFAULT, root=tmp_path)
    assert broader['stopping_rule']['action'] == 'stop_at_parent'
    child = next(h for h in broader['matches'] if h['id'] == SPP1)
    assert child['confidence']['project_reviews'][0]['contradictions'] == ['source']


def test_scientific_stopping_priorities():
    from bra_taxonomy_review import check_priority
    assert check_priority({'priority': 'standard'}) == ('unnecessary', False)
    assert check_priority({'priority': 'standard', 'basis_source': 'method, section 2'}) == ('standard', True)
    assert check_priority({'decision_changed': 'narrow claim'}) == ('recommended', True)
    assert check_priority({'decision_changed': True, 'resolved': True}) == ('unnecessary', False)
    assert check_priority({'decision_changed': True, 'priority': 'beyond_standard'}) == ('beyond_standard', False)


def test_taxonomy_evidence_is_version_specific_and_preserves_uncertainty():
    from bra_taxonomy import evidence_card
    key = 'MYL.RTM.perivascular_interstitial'
    card = evidence_card(key, '0.5.3')
    assert 'Kupffer' in card['note'] and '38972873' in card['note']
    assert (PLUGIN / card['file']).is_file()
    assert (PLUGIN / card['review_file']).is_file()
    assert 'gap' in evidence_card(key, 'future')
    assert 'gap' in evidence_card('MYL.unknown', '0.5.3')


def test_taxonomy_original_tables_preserve_direction_and_marker_scope():
    from bra_taxonomy import evidence_card
    interferon = evidence_card('MYL.MDM.ifn1_antiviral', '0.5.3')
    assert 'CMPK2' in interferon['marker_follow_up']
    assert '17_IFNMac3' in interferon['supplement_review']
    assert (PLUGIN / interferon['supplement_file']).is_file()
    nk_like = evidence_card('TCL.INN.nk_like_cytotoxic', '0.5.3')
    assert 'Direction conflict' in nk_like['marker_follow_up']
    assert 'PRF1' in nk_like['marker_follow_up']
    basal = evidence_card('HOS.BAS.airway_stem_basal@lng', '0.5.3')
    assert 'countermarker overlap KRT17' in basal['supplement_review']
    assert basal['countermarker_policy'] == 'context_only'


def test_taxonomy_gc_independent_memory_is_not_a_gc_match(tmp_path):
    from bra_taxonomy import lookup
    path = tmp_path / 'catalog.json'
    term = 'C4 GC-independent memory B'
    state = {'synonyms': [{'source': 'Qian 2020', 'state': term}]}
    path.write_text(json.dumps({'version': '0.5.3', 'lineages': {
        'B_and_Plasma': {'states': {'BPL.BGC.germinal_centre': state}}}}))
    answer = lookup(term, path)
    assert answer['status'] == 'gap' and not answer['matches']
    assert '32561858' in answer['comparators'][0]['evidence']['review']


def test_engine_uses_only_the_two_packs():
    text = (PLUGIN / "skills/internal/analyze/biomedagent-engine.md").read_text()
    assert "<plugin>/skills/references/skill-index.tsv" in text
    assert "references/tool-catalog.md" not in text
    assert "Skill: [skill name from skill-index.tsv" in text


def test_skill_index_rows():
    rows = (PLUGIN / "skills/references/skill-index.tsv").read_text().splitlines()
    assert rows[0] == "pack\tcategory\tname\tpath\tdescription"
    packs = {p["id"] for p in json.loads((PLUGIN / "skills/references/packs.json").read_text())["packs"]}
    assert {r.split("\t")[0] for r in rows[1:]} == packs


def test_report_template_matches_gate():
    text = (PLUGIN / "skills/references/report-template.md").read_text()
    for s in G.REPORT_SECTIONS:
        assert f". {s}" in text, s


# ------------------------------------------------- lint S8-S11 (external review 2026-11-29)
PB_DESIGN = {"comparison": {"variable": "timepoint", "groups": ["pre", "post"]}, "test_level": "pseudobulk"}


def test_lint_scvi_needs_counts_layer(tmp_path):
    code = "import scanpy as sc, scvi\nsc.pp.filter_cells(a, min_genes=200)\nsc.pp.normalize_total(a)\nsc.pp.log1p(a)\nscvi.model.SCVI.setup_anndata(a, batch_key='patient')\n"
    assert "S8" in lint_codes(tmp_path, code)[0]
    ok = code.replace("batch_key='patient'", "layer='counts', batch_key='patient'")
    assert "S8" not in lint_codes(tmp_path, ok)[0]


def test_lint_cell_level_de_on_design_comparison(tmp_path):
    code = "import scanpy as sc\nsc.tl.rank_genes_groups(a, groupby='timepoint', method='wilcoxon')\npvals_adj = 1\n"
    assert "S9" in lint_codes(tmp_path, code, design=PB_DESIGN)[0]
    # markers between clusters are fine
    assert "S9" not in lint_codes(tmp_path, code.replace("'timepoint'", "'leiden'"), design=PB_DESIGN)[0]
    assert "S9" not in lint_codes(tmp_path, code, design={**PB_DESIGN, "test_level": "cell"})[0]


def test_lint_tumour_integration_malignant_warning(tmp_path):
    code = "import scvi\n# tumour cohort\na = load('tumor.h5ad')\nscvi.model.SCVI.setup_anndata(a, layer='counts')\n"
    hard, warn = lint_codes(tmp_path, code)
    assert "S10" in warn and "S10" not in hard
    hard, warn = lint_codes(tmp_path, code.replace("load('tumor.h5ad')", "load('tumor.h5ad')\na = a[a.obs.infercnv_class == 'non_malignant']"))
    assert "S10" not in warn


def test_lint_composition_warning(tmp_path):
    code = "from scipy.stats import mannwhitneyu\nfrom statsmodels.stats.multitest import multipletests\nprops = obs.groupby('patient').cell_type.value_counts(normalize=True)\np = mannwhitneyu(x, y)\nq = multipletests(p)\n"
    assert "S11" in lint_codes(tmp_path, code)[1]
    assert "S11" not in lint_codes(tmp_path, "import pertpy\n" + code)[1]


def test_lint_allow_two_digit_rule(tmp_path):
    code = "# bra-lint: allow S10 malignant cells removed in scripts/02_cnv.py\nimport scvi\na = load('tumor.h5ad')\nscvi.model.SCVI.setup_anndata(a, layer='counts')\n"
    hard, warn = lint_codes(tmp_path, code)
    assert "S10" not in hard


# ------------------------------------------------- lint S12-S15 (warnings, 2026-11-29)
def test_lint_umap_inference_warning(tmp_path):
    code = "from sklearn.cluster import KMeans\nX = a.obsm['X_umap']\nKMeans(n_clusters=5, random_state=42).fit(X)\n"
    hard, warn = lint_codes(tmp_path, code)
    assert "S12" in warn and "S12" not in hard
    assert "S12" not in lint_codes(tmp_path, code.replace("X_umap", "X_pca"))[1]


def test_lint_foundation_model_baseline_warning(tmp_path):
    code = "import scgpt\nemb = scgpt.tasks.embed_data(a)\n"
    assert "S13" in lint_codes(tmp_path, code)[1]
    assert "S13" not in lint_codes(tmp_path, code + "base = sc.tl.pca(a)  # baseline\n")[1]


def test_lint_perturbation_baseline_warning(tmp_path):
    code = "from gears import GEARS\nm = GEARS(data)\n"
    assert "S14" in lint_codes(tmp_path, code)[1]
    assert "S14" not in lint_codes(tmp_path, code + "lin = fit_linear_baseline(data)\n")[1]


def test_lint_fine_bin_deconvolution_warning(tmp_path):
    code = "a = read('binned_outputs/square_002um')\nimport cell2location\n"
    assert "S15" in lint_codes(tmp_path, code)[1]
    assert "S15" not in lint_codes(tmp_path, "import bin2cell as b2c\n" + code)[1]


# ------------------------------------------------- lint S16 (author decision 2026-11-29)
def test_lint_doublets_before_soupx(tmp_path):
    bad = "library(SoupX)\nsc <- autoEstCont(sc)\nout <- adjustCounts(sc)\nsce <- scDblFinder(sce)\nset.seed(42)\n"
    assert "S16" in lint_codes(tmp_path, bad, name="s.R")[0]
    good = "set.seed(42)\nsce <- scDblFinder(sce)\nlibrary(SoupX)\nsc <- autoEstCont(sc)\n"
    assert "S16" not in lint_codes(tmp_path, good, name="s.R")[0]


def test_lint_decontx_without_doublets_needs_allow(tmp_path):
    code = "set.seed(42)\nsce <- decontX(sce)\n"
    assert "S16" in lint_codes(tmp_path, code, name="s.R")[0]
    allowed = "# bra-lint: allow S16 doublets called in scripts/01_doublets.R\n" + code
    assert "S16" not in lint_codes(tmp_path, allowed, name="s.R")[0]


def test_lint_cellbender_first_is_fine(tmp_path):
    code = "import scanpy as sc\na = cellbender_out\nsc.pp.scrublet(a, random_state=42)\n"
    assert "S16" not in lint_codes(tmp_path, code)[0]


# ------------------------------------------------- methods landscape (author directive 2026-12-01)
def test_methods_landscape_is_wired_in():
    ref = PLUGIN / "skills/references/methods-landscape.md"
    assert ref.is_file()
    text = ref.read_text()
    for section in ("Evidence levels", "How to use this file", "Sources"):
        assert section in text, section
    assert "skills/references/methods-landscape.md" in (
        PLUGIN / "skills/bioinformatics-research-assistant/SKILL.md").read_text()
    for stage in ("design", "analyze"):
        assert "methods-landscape.md" in (PLUGIN / f"skills/internal/{stage}/SKILL.md").read_text(), stage


# ------------------------------------------------- module schema and catalog (expert upgrade 2026-12-02)
import build_catalog as BC  # noqa: E402

PACK_SKILL = "bio-single-cell-doublet-detection"


def _module(mid: str, **over) -> dict:
    mod = {"id": mid, "name": mid.upper(), "kind": "full", "stage_id": "S02", "stage_name": "QC",
           "question_types": [], "answers": "one line", "extends": [], "input_contract": ["raw_counts"],
           "output_contract": ["calls"], "contraindications": [], "ecosystem": "R",
           "package": {"name": mid, "url": "", "install": "", "version_tested": ""},
           "paper": {"doi": "", "pmid": "", "title": "", "journal": "", "year": ""},
           "evidence_level": "unverified", "benchmark": {"doi": "", "finding": ""}, "pack_skill": None,
           "code_source": {"url": "", "licence": "", "retrieved": ""}, "author_decisions": [],
           "verified": {"by": "", "date": "", "how": ""}}
    mod.update(over)
    return mod


def _pointer(mid: str = "ptr", **over) -> dict:
    return _module(mid, **dict({"kind": "pointer", "pack_skill": PACK_SKILL}, **over))


def _full(mid: str = "ful", **over) -> dict:
    base = {"paper": {"doi": "10.1000/xyz123", "pmid": "", "title": "", "journal": "", "year": ""},
            "evidence_level": "peer_reviewed", "question_types": ["differential_expression"],
            "code_source": {"url": "https://example.org/pkg/vignette", "licence": "MIT", "retrieved": "2026-12-02"},
            "verified": {"by": "verify_evidence.py", "date": "2026-12-02", "how": "Crossref type journal-article"}}
    return _module(mid, **dict(base, **over))


def _write_module(modules: Path, mod: dict, example: bool | None = None) -> Path:
    folder = modules / mod["id"]
    folder.mkdir(parents=True)
    (folder / "module.json").write_text(BC.dump_json(mod))
    label = BC.label_line(mod)
    (folder / "MODULE.md").write_text(f"# {mod['name']}\n\n{label}\n")
    if example if example is not None else BC.status_of(mod) == "full":
        (folder / "example.R").write_text(f"# {label}\nset.seed(42)\n")
    return folder


def _index(tmp: Path) -> Path:
    p = tmp / "skill-index.tsv"
    p.write_text("pack\tcategory\tname\tpath\tdescription\n"
                 f"bioSkills\tsingle-cell\t{PACK_SKILL}\t~/x/SKILL.md\tDetect doublets\n")
    return p


def _module_errors(tmp: Path, mod: dict, **kw) -> list:
    folder = _write_module(tmp / "modules", mod, **kw)
    return BC.validate_module(folder, BC.load_skill_names(_index(tmp)))[1]


def _catalog_args(tmp: Path) -> list:
    return ["--modules", str(tmp / "modules"), "--index", str(_index(tmp)), "--out-dir", str(tmp / "out")]


def test_skill_index_names_come_from_the_name_column():
    names = BC.load_skill_names(BC.SKILL_INDEX)
    assert PACK_SKILL in names and "scanpy" in names
    assert "bioSkills" not in names and "name" not in names


@pytest.mark.parametrize("make,status", [(_pointer, "pointer"), (_full, "full"), (lambda: _module("stb"), "stub")])
def test_module_schema_accepts_good_modules(tmp_path, make, status):
    mod = make()
    assert BC.status_of(mod) == status
    assert _module_errors(tmp_path, mod) == []


def test_module_schema_full_needs_licence(tmp_path):
    mod = _full(code_source={"url": "https://example.org/pkg/vignette", "licence": "", "retrieved": "2026-12-02"})
    errs = _module_errors(tmp_path, mod)
    assert any("code_source.licence" in x for x in errs), errs


def test_module_schema_full_needs_code_doi_and_example(tmp_path):
    mod = _full(paper={"doi": "", "pmid": "", "title": "", "journal": "", "year": ""}, evidence_level="unverified")
    errs = _module_errors(tmp_path, mod, example=False)
    assert any("paper.doi" in x for x in errs) and any("example.R or example.py" in x for x in errs), errs
    # software_only needs no paper, but still a signed check
    ok = _full("sw", paper={"doi": "", "pmid": "", "title": "", "journal": "", "year": ""},
               evidence_level="software_only",
               verified={"by": "Bilal Mirza", "date": "2026-12-02", "how": "no paper; repository read"})
    assert _module_errors(tmp_path, ok) == []


def test_module_schema_pointer_unknown_pack_skill(tmp_path):
    errs = _module_errors(tmp_path, _pointer(pack_skill="bio-no-such-skill"))
    assert any("not in skill-index.tsv" in x for x in errs), errs
    errs = _module_errors(tmp_path, _pointer("ptr2", pack_skill=None))
    assert any("needs pack_skill" in x for x in errs), errs


def test_module_schema_unknown_question_type(tmp_path):
    errs = _module_errors(tmp_path, _pointer(question_types=["differential_expression", "mind_reading"]))
    assert any("unknown question_type 'mind_reading'" in x for x in errs), errs


def test_module_schema_unknown_evidence_level(tmp_path):
    errs = _module_errors(tmp_path, _pointer(evidence_level="trust_me"))
    assert any("unknown evidence_level 'trust_me'" in x for x in errs), errs


def test_module_schema_level_needs_a_signed_lookup(tmp_path):
    errs = _module_errors(tmp_path, _pointer(evidence_level="peer_reviewed"))
    assert any("verified.by" in x for x in errs) and any("needs paper.doi" in x for x in errs), errs


def test_module_schema_label_line_and_folder_name(tmp_path):
    folder = _write_module(tmp_path / "modules", _pointer())
    (folder / "MODULE.md").write_text("# no label here\n")
    errs = BC.validate_module(folder, {PACK_SKILL})[1]
    assert any("label line" in x for x in errs), errs
    other = _write_module(tmp_path / "modules", _pointer("right_name"))
    other.rename(tmp_path / "modules" / "wrong_name")
    errs = BC.validate_module(tmp_path / "modules" / "wrong_name", {PACK_SKILL})[1]
    assert any("does not match the folder name" in x for x in errs), errs


def test_module_schema_collects_every_error(tmp_path):
    mod = _pointer(pack_skill="bio-no-such-skill", evidence_level="trust_me", question_types=["mind_reading"])
    del mod["answers"]
    mod["surprise"] = 1
    errs = _module_errors(tmp_path, mod)
    assert len(errs) >= 5, errs


def test_catalog_build_is_deterministic(tmp_path, capsys):
    for mod in (_pointer("zeta", stage_id="S07", stage_name="DE"), _full("alpha", extends=["zeta"]), _module("stb")):
        _write_module(tmp_path / "modules", mod)
    args = _catalog_args(tmp_path)
    assert BC.main(args) == 0
    out = tmp_path / "out"
    first = {n: (out / n).read_bytes() for n in (BC.CATALOG_NAME, BC.LANDSCAPE_NAME)}
    assert BC.main(args) == 0
    assert first == {n: (out / n).read_bytes() for n in first}
    cat = json.loads(first[BC.CATALOG_NAME])
    assert [m["id"] for m in cat["modules"]] == ["alpha", "stb", "zeta"]           # stage, then id
    assert cat["counts"] == {"full": 1, "pointer": 1, "stub": 1, "total": 3}
    page = first[BC.LANDSCAPE_NAME].decode()
    assert "doublet detection runs before" in page                                 # author decisions win
    assert page.index("`stb`") > page.index("## Stubs awaiting published code")    # stubs only under that heading
    assert page.index("`alpha`") < page.index("## Stubs awaiting published code")
    capsys.readouterr()


def test_catalog_check_detects_drift(tmp_path, capsys):
    folder = _write_module(tmp_path / "modules", _pointer())
    args = _catalog_args(tmp_path)
    assert BC.main(args + ["--check"]) == 1                    # nothing written yet
    assert not (tmp_path / "out").exists()                     # --check never writes
    assert BC.main(args) == 0 and BC.main(args + ["--check"]) == 0
    mod = json.loads((folder / "module.json").read_text())
    mod["answers"] = "a changed line"
    (folder / "module.json").write_text(BC.dump_json(mod))
    before = (tmp_path / "out" / BC.CATALOG_NAME).read_bytes()
    assert BC.main(args + ["--check"]) == 1
    assert "DRIFT" in capsys.readouterr().out
    assert (tmp_path / "out" / BC.CATALOG_NAME).read_bytes() == before


def test_catalog_build_fails_on_any_bad_module(tmp_path, capsys):
    _write_module(tmp_path / "modules", _pointer())
    _write_module(tmp_path / "modules", _pointer("bad", extends=["nobody"]))
    assert BC.main(_catalog_args(tmp_path)) == 1
    assert "extends unknown module 'nobody'" in capsys.readouterr().out
    assert not (tmp_path / "out").exists()


def test_real_modules_build_with_zero_errors():
    catalog, landscape, errs = BC.build(BC.MODULES_DIR, BC.SKILL_INDEX)
    assert errs == []
    mods = json.loads(catalog)["modules"]
    assert len(mods) >= 103
    by_id = {m["id"]: m for m in mods}
    assert by_id["soupx"]["status"] == "full" and by_id["scdblfinder"]["status"] == "pointer"
    for m in mods:  # an unverified method never carries a level; a stub never carries code
        assert m["status"] != "stub" or m["evidence_level"] == "unverified"
    # the committed files are current
    assert (BC.OUT_DIR / BC.CATALOG_NAME).read_text() == catalog
    assert (BC.OUT_DIR / BC.LANDSCAPE_NAME).read_text() == landscape


def test_real_example_files_pass_lint():
    examples = [p for name in BC.EXAMPLES for p in sorted(BC.MODULES_DIR.glob(f"*/{name}"))]
    assert any(p.parent.name == "soupx" for p in examples)
    for p in examples:
        assert G.lint_file(p, None).hard == [], p


# ------------------------------------------------- question stage (expert upgrade 2026-12-02, plan section 2)
import bra_suggest as BS  # noqa: E402

# Astra's worked example: does a macrophage state predict benefit, asked of post-treatment resections only
ESO = dict(GOOD_QUESTION, aim="exploratory", question_type="response_prediction", timepoint="post-treatment",
           specimen="surgical resection", comparison="responders vs non-responders",
           endpoint="pathologic response", time_origin="surgery", no_validation_reason="")


def test_question_q1_required_fields_and_controlled_lists(tmp_path):
    root = make_project(tmp_path)
    assert not G.check_question(root).hard
    write_question(root, approve=False, decision="", population="unknown", question_type="find_cool_cells",
                   aim="both", timepoint="later", unit_of_inference="lesion", treatment_arms="some")
    hard = [x for x in G.check_question(root).hard if x.startswith("Q1")]
    for word in ("decision", "population", "question_type", "aim", "timepoint", "unit_of_inference", "treatment_arms"):
        assert any(word in x for x in hard), word
    (root / "bra/question.json").unlink()
    assert q_codes(root) == {"Q1"}


def test_question_q1_smallest_effect_hard_only_when_confirmatory(tmp_path):
    root = make_project(tmp_path)
    write_question(root, approve=False, smallest_effect="")
    assert "Q1" in q_codes(root)
    write_question(root, approve=False, smallest_effect="", aim="exploratory")
    F = G.check_question(root)
    assert not F.hard and any(x.startswith("Q1") for x in F.warn)


def test_question_q2_post_treatment_cannot_predict(tmp_path):
    root = make_project(tmp_path)
    write_question(root, approve=False, **dict(ESO, treatment_arms="controlled"))
    assert q_codes(root) == {"Q2"}
    assert G.main(["approve", "--root", str(root), "--stage", "question", "--by", "A", "--quote", QUESTION_QUOTE]) == 1
    write_question(root, approve=False, **dict(ESO, treatment_arms="controlled", question_type="outcome_association"))
    assert q_codes(root) == {"Q2"}
    write_question(root, approve=False, **dict(ESO, treatment_arms="controlled",
                   narrowed_claim="the state differs by response among resected patients"))
    assert not q_codes(root)
    write_question(root, approve=False, **dict(ESO, treatment_arms="controlled", timepoint="pre-treatment",
                                               time_origin="diagnosis"))
    assert not q_codes(root)                                     # pre-treatment biopsies can predict


def test_question_q3_treated_only_is_association_only(tmp_path):
    root = make_project(tmp_path)
    pre = dict(ESO, timepoint="pre-treatment", specimen="biopsy", time_origin="diagnosis")
    write_question(root, approve=False, **pre)
    assert q_codes(root) == {"Q3"}
    write_question(root, approve=False, **dict(pre, narrowed_claim="the state marks good responders"))
    assert q_codes(root) == {"Q3"}                               # narrowed, but does not say association
    write_question(root, approve=False, **dict(pre, narrowed_claim="association with response among treated patients"))
    assert not q_codes(root)
    # a benefit claim in the words, whatever the question type
    write_question(root, approve=False, question_type="composition_change",
                   decision="use the state to pick patients who benefit from chemoradiation")
    assert q_codes(root) == {"Q3"}
    write_question(root, approve=False, question_type="composition_change", treatment_arms="controlled",
                   decision="use the state to pick patients who benefit from chemoradiation")
    assert not q_codes(root)


def test_question_q4_confirmatory_needs_cohort_or_reason(tmp_path):
    root = make_project(tmp_path)
    write_question(root, approve=False, no_validation_reason="")
    assert q_codes(root) == {"Q4"}
    write_question(root, approve=False, no_validation_reason="", validation_cohort="GSE000002, different patients")
    assert not q_codes(root)
    write_question(root, approve=False, no_validation_reason="", aim="exploratory")
    assert not q_codes(root)


def test_question_q5_outcome_needs_time_origin_at_or_after_specimen(tmp_path):
    root = make_project(tmp_path)
    surv = dict(GOOD_QUESTION, question_type="outcome_association", timepoint="pre-treatment",
                endpoint="overall survival", treatment_arms="controlled", time_origin="")
    write_question(root, approve=False, **surv)
    assert q_codes(root) == {"Q5"}
    write_question(root, approve=False, **dict(surv, time_origin="diagnosis"))
    assert not q_codes(root)
    # an outcome named only in the endpoint still counts
    write_question(root, approve=False, question_type="composition_change", endpoint="recurrence-free survival")
    assert q_codes(root) == {"Q5"}
    # resection specimen, clock started at diagnosis: the feature did not exist yet
    post = dict(surv, timepoint="post-treatment", time_origin="diagnosis",
                narrowed_claim="")
    write_question(root, approve=False, **post)
    assert q_codes(root) == {"Q2", "Q5"}
    write_question(root, approve=False, **dict(post, question_type="signature_validation"))
    assert q_codes(root) == {"Q5"}
    write_question(root, approve=False, **dict(post, question_type="signature_validation", landmark="surgery"))
    assert not q_codes(root)
    write_question(root, approve=False, **dict(post, question_type="signature_validation", time_origin="surgery"))
    assert not q_codes(root)


def test_design_needs_an_approved_question(tmp_path):
    root = make_project(tmp_path)
    assert not G.check_design(root).hard
    (root / "bra/approvals/question.json").unlink()
    assert any(x.startswith("D11") for x in G.check_design(root).hard)
    assert G.main(["approve", "--root", str(root), "--by", "A", "--quote", QUOTE]) == 1
    assert G.main(["status", "--root", str(root)]) == 1
    write_question(root, comparison="post vs pre")
    assert not G.check_design(root).hard
    write_question(root, approve=False, comparison="post vs pre", decision="something else")   # edited after approval
    hard = G.check_status(root).hard
    assert any(x.startswith("QA2") for x in hard) and any(x.startswith("D11") for x in hard)


def test_design_estimand_must_match_the_question(tmp_path):
    root = make_project(tmp_path)
    d = json.loads((root / "bra/design.json").read_text())
    d["estimand"] = {"comparison": "post vs pre", "unit": "cell", "population": "", "endpoint": "survival"}
    d["exploratory"] = True
    d["min_patients_per_group"] = 1
    (root / "bra/design.json").write_text(json.dumps(d))
    hard = G.check_design(root).hard
    d12 = [x for x in hard if x.startswith("D12")]
    for word in ("estimand.population is empty", "estimand.endpoint", "estimand.unit", "exploratory"):
        assert any(word in x for x in d12), word
    assert any(x.startswith("D13") for x in hard)
    del d["estimand"]
    (root / "bra/design.json").write_text(json.dumps(d))
    assert sum(x.startswith("D12") and "is empty" in x for x in G.check_design(root).hard) == 4


def test_question_approval_goes_through_the_guard_quote_check(tmp_path):
    root = make_project(tmp_path)
    cmd = f'python3 {TOOLS}/bra_gate.py approve --root {root} --stage question --by Author --quote "{QUESTION_QUOTE}"'
    r = run_guard("bash", {"tool_input": {"command": cmd}, "cwd": str(root),
                           "transcript_path": transcript(tmp_path, "what does Q2 mean?")})
    assert r.returncode == 2
    r = run_guard("bash", {"tool_input": {"command": cmd}, "cwd": str(root),
                           "transcript_path": transcript(tmp_path, QUESTION_QUOTE)})
    assert r.returncode == 0, r.stderr
    r = run_guard("write", {"tool_input": {"file_path": str(root / "bra/approvals/question.json")}, "cwd": str(root)})
    assert r.returncode == 2


def test_init_writes_a_question_template_and_report_template_reuses_the_estimand(tmp_path):
    root = tmp_path / "new"
    assert G.main(["init", "--root", str(root), "--name", "T", "--question", "q", "--modality", "scrna"]) == 0
    q = json.loads((root / "bra/question.json").read_text())
    for key in ("decision", "aim", "question_type", "population", "specimen", "timepoint", "comparison", "endpoint",
                "time_origin", "unit_of_inference", "smallest_effect", "treatment_arms"):
        assert key in q, key
    assert set(G.ESTIMAND_KEYS) == set(json.loads((root / "bra/design.json").read_text())["estimand"])
    template = (PLUGIN / "skills/references/report-template.md").read_text()
    assert "bra/question.json" in template and "`estimand`" in template
    skill = (PLUGIN / "skills/internal/question/SKILL.md").read_text()
    for needle in ("bra_suggest.py", "--stage question", "Complete responders", "one question per message"):
        assert needle in skill, needle
    assert set(G.QUESTION_TYPES) == set(BC.QUESTION_TYPES)


# ------------------------------------------------- suggester
def _cat(mid: str, qts, level="unverified", kind="pointer", status=None, extends=(), bench="") -> dict:
    return {"id": mid, "name": mid.upper(), "kind": kind, "question_types": list(qts), "answers": f"{mid} answers",
            "extends": list(extends), "evidence_level": level, "benchmark": {"doi": bench, "finding": ""},
            "pack_skill": f"bio-{mid}" if kind == "pointer" else None,
            "code_source": {"url": "" if status == "stub" else "https://example.org", "licence": "", "retrieved": ""},
            "status": status or kind}


SMALL_CATALOG = [
    _cat("stub_de", ["differential_expression"], kind="full", status="stub"),
    _cat("unver_ptr", ["differential_expression"]),
    _cat("pre_ptr", ["differential_expression"], level="preprint"),
    _cat("peer_full", ["differential_expression"], level="peer_reviewed", kind="full", extends=["ext_only"]),
    _cat("peer_ptr", ["differential_expression"], level="peer_reviewed"),
    _cat("peer_ptr_bench", ["differential_expression"], level="peer_reviewed", bench="10.1000/b"),
    _cat("soft_ptr", ["differential_expression"], level="software_only"),
    _cat("ext_only", ["trajectory_fate"], level="peer_reviewed"),
    _cat("gsea", ["pathway_program"], level="peer_reviewed"),
    _cat("niche", ["spatial_niche"], level="peer_reviewed"),
    _cat("qc_step", [], level="peer_reviewed"),
]


def test_suggester_ranking(tmp_path):
    s = BS.suggest(GOOD_QUESTION, SMALL_CATALOG, "10x 3p v3; scrna")
    assert [a["id"] for a in s["answers"]] == ["peer_ptr_bench", "peer_ptr", "peer_full", "pre_ptr", "soft_ptr",
                                               "unver_ptr", "stub_de"]
    by = {a["id"]: a for a in s["answers"]}
    assert by["peer_ptr"]["source"] == "pack skill bio-peer_ptr" and by["peer_full"]["source"] == "BRA module"
    assert "no published code yet" in by["stub_de"]["source"]
    assert by["peer_ptr"]["first_choice"] and not by["unver_ptr"]["first_choice"] and not by["stub_de"]["first_choice"]
    assert "qc_step" not in {x["id"] for x in s["answers"] + s["extensions"]}      # supporting steps are not answers
    assert s["narrowed_question"] is None


def test_suggester_extensions_and_neighbours(tmp_path):
    s = BS.suggest(GOOD_QUESTION, SMALL_CATALOG, "10x 3p v3; scrna")
    ext = {e["id"]: e for e in s["extensions"]}
    assert set(ext) == {"ext_only", "gsea"}                       # extends first, then the neighbour table
    assert [e["id"] for e in s["extensions"]][0] == "ext_only" and ext["ext_only"]["why"] == "extends peer_full"
    assert ext["gsea"]["why"] == "neighbouring question: pathway_program"
    assert all(e["role"] == "extension" and not e["first_choice"] for e in s["extensions"])
    s = BS.suggest(dict(GOOD_QUESTION, question_type="cell_communication"), SMALL_CATALOG, "10x 3p v3; scrna")
    assert not s["answers"] and "no module" in s["note"]
    niche = next(e for e in s["extensions"] if e["id"] == "niche")
    assert "spatial" in niche["needs"]                            # needs data the project does not have
    s = BS.suggest(dict(GOOD_QUESTION, question_type="cell_communication"), SMALL_CATALOG, "Visium spatial")
    assert "needs" not in next(e for e in s["extensions"] if e["id"] == "niche")


def test_suggester_cli_narrows_and_works_on_the_shipped_catalog(tmp_path, capsys):
    root = make_project(tmp_path)
    write_question(root, approve=False, **ESO)
    assert BS.main(["--root", str(root)]) == 0
    out = capsys.readouterr().out
    assert "Narrower question" in out and "Q2" in out and "Q3" in out
    s = json.loads((root / "bra/suggestions.json").read_text())
    assert s["narrowed_question"]["rules"] == ["Q2", "Q3"] and s["narrowed_question"]["written"] == ""
    assert s["data_type"] == "10x 3p v3; scrna"
    shipped = {m["id"]: m for m in json.loads((PLUGIN / "skills/references/methods-catalog.json").read_text())["modules"]}
    for e in s["answers"] + s["extensions"]:
        assert shipped[e["id"]]["question_types"], e["id"]
        assert e["first_choice"] is False or shipped[e["id"]]["evidence_level"] != "unverified"
    for qt in G.QUESTION_TYPES:                                   # every type runs, verified modules or not
        write_question(root, approve=False, question_type=qt, time_origin="diagnosis", treatment_arms="controlled")
        assert BS.main(["--root", str(root), "--json"]) == 0
        s = json.loads(capsys.readouterr().out)
        assert all(qt in shipped[a["id"]]["question_types"] for a in s["answers"])
        levels = [(not a["first_choice"], BS.EVIDENCE_RANK[a["evidence_level"]])
                  for a in s["answers"] if a["status"] != "stub"]
        assert levels == sorted(levels)
    write_question(root, approve=False, question_type="nonsense")
    assert BS.main(["--root", str(root)]) == 1
    (root / "bra/question.json").unlink()
    assert BS.main(["--root", str(root)]) == 2


# ------------------------------------------------- post-QC contrast check (plan section 3, Astra D3)
HEAD = "sample,patient,group,pair_id,site,batch,regimen,macrophage,cd8_t"


def contrast(root: Path, rows: list, head: str = HEAD) -> tuple[int, set, set]:
    table = root / "Reports/contrast_table.csv"
    table.write_text("\n".join([head] + rows) + "\n")
    rc = G.main(["contrast", "--root", str(root), "Reports/contrast_table.csv"])
    rec = json.loads((root / "bra/contrast.json").read_text())
    return rc, {x.split(":")[0] for x in rec["hard"]}, {x.split(":")[0] for x in rec["warn"]}


def paired_rows(n: int = 4, mac=(200, 180), cd8=(300, 250)) -> list:
    return [f"P{i}_{tp},P{i},{tp},P{i},S{i % 2},b{i},CROSS,{mac[j]},{cd8[j]}"
            for i in range(1, n + 1) for j, tp in enumerate(("pre", "post"))]


def unpaired_rows(site=("S1", "S2", "S1", "S2", "S1", "S2"), regimen=("X",) * 6, cells=(100,) * 6) -> list:
    return [f"s{i},P{i},{'A' if i < 3 else 'B'},,{site[i]},b{i},{regimen[i]},{cells[i]},50" for i in range(6)]


def test_contrast_valid_paired_design_passes(tmp_path):
    root = make_project(tmp_path, approve=True)
    assert any(x.startswith("C0") for x in G.check_contrast(root).hard)          # not run yet
    rc, hard, warn = contrast(root, paired_rows())
    assert rc == 0 and not hard and not warn
    rec = json.loads((root / "bra/contrast.json").read_text())
    assert rec["targets"]["macrophage"]["pre"] == {"patients": 4, "cells": 800, "top_patient": "P4",
                                                   "top_patient_share": 0.25}
    assert rec["targets"]["macrophage"]["complete_pairs"] == 4 and rec["min_patients_per_group"] == 3
    assert not G.check_contrast(root).hard
    (root / "Reports/contrast_table.csv").write_text(HEAD + "\n")               # table changed after the check
    assert any("changed after the contrast check" in x for x in G.check_contrast(root).hard)


def test_contrast_lineage_lost_in_one_arm(tmp_path):
    root = make_project(tmp_path, approve=True)
    rows = paired_rows()
    rows = [r.replace(",180,", ",0,") if i in (1, 3) else r for i, r in enumerate(rows)]   # macrophages gone in 2 post
    rc, hard, warn = contrast(root, rows)
    assert rc == 1 and "C1" in hard
    rec = json.loads((root / "bra/contrast.json").read_text())
    assert any("macrophage: group 'post' has 2" in x for x in rec["hard"])
    assert not any("cd8_t: group" in x for x in rec["hard"])                     # the other lineage still stands
    assert rec["targets"]["macrophage"]["complete_pairs"] == 2 and "C2" in hard and "C2" in warn


def test_contrast_many_cells_from_few_patients_do_not_rescue(tmp_path):
    root = make_project(tmp_path, paired=False, n_pat=8, approve=True)
    rows = [f"s{i},P{i},{'A' if i < 2 else 'B'},,S{i % 2},b{i},X,{5000 if i < 2 else 100},50" for i in range(6)]
    rc, hard, warn = contrast(root, rows)
    assert rc == 1 and hard == {"C1"} and "C5" in warn
    d = json.loads((root / "bra/design.json").read_text())
    d["min_patients_per_group"] = 2                                              # the design may lower the minimum
    (root / "bra/design.json").write_text(json.dumps(d))
    rc, hard, warn = contrast(root, rows)
    assert rc == 0 and "C5" in warn


def test_contrast_pair_lost(tmp_path):
    root = make_project(tmp_path, approve=True)
    rc, hard, _ = contrast(root, paired_rows()[:-1])                             # P4 post removed by QC
    assert rc == 1 and "C2" in hard
    rec = json.loads((root / "bra/contrast.json").read_text())
    assert any("pair 'P4' lost its post member" in x for x in rec["hard"])
    no_ids = [",".join(c if k != 3 else "" for k, c in enumerate(r.split(","))) for r in paired_rows()]
    rc, hard, _ = contrast(root, no_ids)                                         # paired design without pair ids
    assert rc == 1 and hard == {"C2"}


def test_evidence_fetch_limits(tmp_path, monkeypatch):
    import io
    import verify_evidence as verifier
    stream = io.BytesIO(b"x" * 4_000_001)
    monkeypatch.setattr(verifier.urllib.request, "urlopen", lambda *a, **kw: stream)
    for url in ((tmp_path / "file").as_uri(), "http://example.org", "https://user@example.org"):
        assert verifier.fetch(url) == (0, b"")
        assert not stream.closed
    assert verifier.fetch("https://example.org") == (0, b"")
    assert stream.closed


def test_contrast_target_support_and_repeated_patients():
    rows = [dict(patient=str(i), group=str(i // 4), site=str(i % 2), T=10,
                 B=10 if i % 2 == i // 4 else 0) for i in range(8)]
    design = {"min_patients_per_group": 2}
    issues, _ = G.contrast_findings(rows, ["T", "B"], design)
    assert len(issues.hard) == 1 and "B: site perfectly separates" in issues.hard[0]
    thin = [dict(r, site="A" if i < 5 else "B") for i, r in enumerate(rows)]
    issues, _ = G.contrast_findings(thin, ["T"], design)
    assert not issues.hard and any("depends on one patient" in w for w in issues.warn)
    rows[-1]["patient"] = rows[0]["patient"]
    assert any("independent arm" in h for h in G.contrast_findings(rows, ["T"], design)[0].hard)


def test_contrast_site_equals_group(tmp_path):
    root = make_project(tmp_path, paired=False, n_pat=8, approve=True)
    rc, hard, _ = contrast(root, unpaired_rows())
    assert rc == 0 and not hard
    rc, hard, _ = contrast(root, unpaired_rows(site=("S1", "S1", "S1", "S2", "S2", "S2")))
    assert rc == 1 and hard == {"C3"}
    assert any("site perfectly separates" in x for x in json.loads((root / "bra/contrast.json").read_text())["hard"])
    d = json.loads((root / "bra/design.json").read_text())                       # an accepted, recorded overlap
    d["contrast_exceptions"] = [{"factor": "site", "reason": "each site ran one arm; stated as a limitation"}]
    (root / "bra/design.json").write_text(json.dumps(d))
    rc, hard, warn = contrast(root, unpaired_rows(site=("S1", "S1", "S1", "S2", "S2", "S2")))
    assert rc == 0 and "C3" in warn


def test_contrast_regimen_equals_group(tmp_path):
    root = make_project(tmp_path, paired=False, n_pat=8, approve=True)
    rc, hard, _ = contrast(root, unpaired_rows(regimen=("CROSS", "CROSS", "CROSS", "FLOT", "FLOT", "FLOT")))
    assert rc == 1 and hard == {"C3"}
    assert any("regimen perfectly separates" in x for x in json.loads((root / "bra/contrast.json").read_text())["hard"])
    rc, hard, _ = contrast(root, unpaired_rows(regimen=("CROSS", "FLOT", "CROSS", "FLOT", "FLOT", "CROSS")))
    assert rc == 0                                                               # one batch per patient is not a confound


def test_contrast_one_patient_over_half_the_cells_warns(tmp_path):
    root = make_project(tmp_path, paired=False, n_pat=8, approve=True)
    rc, hard, warn = contrast(root, unpaired_rows(cells=(900, 100, 100, 100, 100, 100)))
    assert rc == 0 and not hard and warn == {"C4"}
    assert any("P0 gives 900 of 1100" in x for x in json.loads((root / "bra/contrast.json").read_text())["warn"])


def test_contrast_bad_table(tmp_path):
    root = make_project(tmp_path, approve=True)
    rc, hard, _ = contrast(root, ["P1_pre,P1,pre,many"], head="sample,patient,group,macrophage")
    assert rc == 1 and hard == {"C0"}
    rc, hard, _ = contrast(root, ["P1_pre,P1,pre"], head="sample,patient,group")
    assert rc == 1 and hard == {"C0"}
    assert G.main(["contrast", "--root", str(root), "Reports/none.csv"]) == 1


def test_registry_refuses_without_a_passing_contrast(tmp_path):
    root = make_project(tmp_path, approve=True)
    (root / "scripts/03_de.py").write_text(GOOD_PY)
    cmd = [sys.executable, str(TOOLS / "bra_registry.py"), "--root", str(root), "upsert", "--id", "x",
           "--label", "x", "--value", "1", "--script", "scripts/03_de.py"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    assert r.returncode != 0 and "contrast" in r.stderr and "bra/contrast.json is missing" in r.stderr
    contrast(root, paired_rows()[:-1])
    r = subprocess.run(cmd, capture_output=True, text=True)
    assert r.returncode != 0 and "C2" in r.stderr
    contrast(root, paired_rows())
    r = subprocess.run(cmd, capture_output=True, text=True)
    assert "contrast check has not passed" not in r.stderr                        # past the BRA preflight
    assert not G.needs_contrast({"test_level": "none"}) and not G.needs_contrast({"test_level": "cell"})
    assert G.needs_contrast({"test_level": "mixed_model"}) and G.needs_contrast({"test_level": "patient"})


def test_analyze_skill_orders_the_contrast_check():
    text = (PLUGIN / "skills/internal/analyze/SKILL.md").read_text()
    assert "bra_gate.py contrast" in text and "before any inferential script" in text



# ------------------------------------------------- input inspection (plan section 4, Astra D6)
GENES_HUMAN = ["MT-CO1", "MT-ND1", "CD3E", "CD8A", "LYZ", "SPP1"]


def write_10x(d: Path, values, genes=GENES_HUMAN, n_cells: int = 5, field: str = "integer") -> Path:
    """A tiny 10x matrix folder: gzip matrix.mtx, features.tsv and barcodes.tsv."""
    d.mkdir(parents=True, exist_ok=True)
    lines = [f"%%MatrixMarket matrix coordinate {field} general", "%metadata_json: {}",
             f"{len(genes)} {n_cells} {len(values)}"]
    lines += [f"{i % len(genes) + 1} {i % n_cells + 1} {v}" for i, v in enumerate(values)]
    with gzip.open(d / "matrix.mtx.gz", "wt") as f:
        f.write("\n".join(lines) + "\n")
    with gzip.open(d / "features.tsv.gz", "wt") as f:
        f.write("".join(f"ENSG{i:011d}\t{g}\tGene Expression\n" for i, g in enumerate(genes)))
    with gzip.open(d / "barcodes.tsv.gz", "wt") as f:
        f.write("".join(f"BC{i}-1\n" for i in range(n_cells)))
    return d


def inspect(root: Path, path: Path, *extra: str) -> dict:
    assert BI.main([str(path), "--root", str(root), *extra]) == 0
    doc = json.loads((root / "bra/inspection.json").read_text())
    return doc["inputs"][-1]["facts"]


def n_codes(root: Path) -> tuple[set, set]:
    F = G.check_inspection(root)
    return {x.split(":")[0] for x in F.hard}, {x.split(":")[0] for x in F.warn}


def write_h5ad(path: Path, *, counts_layer: bool = True, donor_col: str | None = "patient", mouse: bool = False,
               spatial: bool = False) -> Path:
    why = "not importable in this Python; run the tests with ~/.venvs/data/bin/python"
    ad = pytest.importorskip("anndata", reason="anndata " + why)
    np = pytest.importorskip("numpy", reason="numpy " + why)
    sp = pytest.importorskip("scipy.sparse", reason="scipy " + why)
    pd = pytest.importorskip("pandas", reason="pandas " + why)
    rng = np.random.default_rng(42)
    counts = sp.csr_matrix(rng.poisson(1.0, size=(60, 8)).astype("float32"))
    norm = counts.copy()
    norm.data = np.log1p(norm.data / 3.0)
    genes = ["mt-Co1", "mt-Nd1", "Cd3e", "Cd8a", "Lyz2", "Spp1", "Actb", "Gapdh"] if mouse else \
        ["MT-CO1", "MT-ND1", "CD3E", "CD8A", "LYZ", "SPP1", "ACTB", "GAPDH"]
    obs = pd.DataFrame({"cluster": pd.Categorical([str(i % 3) for i in range(60)])}, index=[f"c{i}" for i in range(60)])
    if donor_col:
        obs[donor_col] = pd.Categorical([f"P{i % 4 + 1}" for i in range(60)])
    a = ad.AnnData(X=norm, obs=obs, var=pd.DataFrame(index=genes))
    if counts_layer:
        a.layers["counts"] = counts
    if spatial:
        a.obsm["spatial"] = rng.random((60, 2))
    a.write_h5ad(path)
    return path


def test_inspect_h5ad_layers_counts_donors_and_mito(tmp_path):
    root = make_project(tmp_path)
    facts = inspect(root, write_h5ad(root / "data/raw/x.h5ad"))
    assert facts["layers"]["value"] == ["counts"] and facts["layers"]["status"] == "observed"
    cp = facts["count_provenance"]
    assert cp["value"] == "integer" and cp["status"] == "observed" and "not proof" in cp["how"]
    assert facts["counts_matrix"]["value"] == "layers/counts"
    assert facts["matrices"]["value"]["X"]["verdict"] == "non_integer"        # X is log-normalized
    assert facts["n_cells"]["value"] == 60 and facts["n_genes"]["value"] == 8
    assert facts["donor_key"]["value"] == "patient" and facts["donor_key"]["status"] == "declared"
    cpd = facts["cells_per_donor"]
    assert cpd["status"] == "declared" and cpd["value"]["n_donors"] == 4 and cpd["value"]["counts"]["P1"] == 15
    assert facts["mito_prefix"]["value"] == "MT-" and facts["mito_prefix"]["status"] == "observed"
    assert facts["spatial_coordinates"]["value"] is False and facts["spatial_bin_size_um"]["status"] == "unknown"
    assert not n_codes(root)[0]


def test_inspect_h5ad_normalized_only_mouse_no_donor_key(tmp_path):
    root = make_project(tmp_path)
    facts = inspect(root, write_h5ad(root / "data/raw/m.h5ad", counts_layer=False, donor_col=None, mouse=True,
                                     spatial=True))
    assert facts["count_provenance"]["value"] == "non_integer" and facts["count_provenance"]["status"] == "observed"
    assert facts["counts_matrix"]["status"] == "unknown"
    assert facts["mito_prefix"]["value"] == "mt-"
    assert facts["donor_key"]["status"] == "unknown" and facts["donor_key"]["value"] is None
    assert "--donor-key" in facts["donor_key"]["how"]
    assert facts["spatial_coordinates"]["value"] is True
    hard, warn = n_codes(root)
    assert not hard and "N3" in warn                                          # unknown facts warn, never stop
    facts = inspect(root, root / "data/raw/m.h5ad", "--donor-key", "cluster")   # the caller names the key
    assert facts["donor_key"]["value"] == "cluster" and facts["cells_per_donor"]["value"]["n_donors"] == 3
    assert len(json.loads((root / "bra/inspection.json").read_text())["inputs"]) == 1   # same path: replaced


def test_inspect_10x_folder_integer_and_normalized(tmp_path):
    root = make_project(tmp_path)
    facts = inspect(root, write_10x(root / "data/raw/s1/filtered_feature_bc_matrix", [1, 2, 5, 1, 3, 7, 1]))
    assert facts["format"]["value"] == "10x_mtx"
    assert facts["count_provenance"]["value"] == "integer" and "not a random sample" in facts["count_provenance"]["how"]
    assert facts["n_genes"]["value"] == 6 and facts["n_cells"]["value"] == 5
    assert facts["mito_prefix"]["value"] == "MT-"
    assert facts["donor_key"]["status"] == "unknown" and "bra/intake.json" in facts["donor_key"]["how"]
    assert facts["spatial_platform"]["value"] == "none"
    facts = inspect(root, write_10x(root / "data/raw/s2", [0.69, 1.38, 2.2, 0.69], field="real",
                                    genes=["mt-Co1", "Cd3e", "Lyz2"]))
    assert facts["count_provenance"]["value"] == "non_integer"
    assert facts["mito_prefix"]["value"] == "mt-"
    assert len(json.loads((root / "bra/inspection.json").read_text())["inputs"]) == 2
    assert not n_codes(root)[0]


def test_inspect_spatial_bin_size_from_folder_names_and_scalefactors(tmp_path):
    root = make_project(tmp_path)
    outs = root / "data/raw/hd/outs"
    for um in ("002", "008", "016"):
        write_10x(outs / f"binned_outputs/square_{um}um/filtered_feature_bc_matrix", [1, 2, 3])
        (outs / f"binned_outputs/square_{um}um/spatial").mkdir()
        (outs / f"binned_outputs/square_{um}um/spatial/tissue_positions.parquet").write_bytes(b"PAR1")
    facts = inspect(root, outs)
    b = facts["spatial_bin_size_um"]
    assert b["value"] == [2.0, 8.0, 16.0] and b["status"] == "declared" and "folder name" in b["how"]
    assert facts["spatial_platform"]["value"] == "Visium HD" and facts["spatial_platform"]["status"] == "declared"
    assert facts["spatial_coordinates"]["value"] is True
    assert facts["count_provenance"]["value"] == "integer" and facts["format"]["value"] == "spaceranger"
    one = outs / "binned_outputs/square_008um"
    (one / "spatial/scalefactors_json.json").write_text(json.dumps({"bin_size_um": 8.0, "microns_per_pixel": 0.27}))
    b = inspect(root, one)["spatial_bin_size_um"]
    assert b["value"] == [8.0] and b["status"] == "observed"                  # read from the file, not the name
    vis = root / "data/raw/visium/outs"                                       # standard Visium: no size in the file
    write_10x(vis / "filtered_feature_bc_matrix", [1, 2])
    (vis / "spatial").mkdir()
    (vis / "spatial/scalefactors_json.json").write_text(json.dumps({"spot_diameter_fullres": 90.1}))
    (vis / "spatial/tissue_positions_list.csv").write_text("BC0-1,1,0,0,10,10\n")
    facts = inspect(root, vis)
    assert facts["spatial_platform"]["value"] == "Visium" and facts["spatial_bin_size_um"]["status"] == "unknown"
    assert facts["spatial_coordinates"]["value"] is True


def test_inspect_csv_counts_table_and_rds(tmp_path):
    root = make_project(tmp_path)
    t = root / "data/raw/bulk.csv"
    t.write_text("gene,S1,S2,S3\n" + "".join(f"{g},{i},{i * 2},0\n" for i, g in enumerate(GENES_HUMAN, 1)))
    facts = inspect(root, t)
    assert facts["format"]["value"] == "table" and facts["count_provenance"]["value"] == "integer"
    assert facts["n_genes"]["value"] == 6 and facts["n_cells"]["value"] == 3 and facts["mito_prefix"]["value"] == "MT-"
    t2 = root / "data/raw/tpm.tsv"
    t2.write_text("gene\tS1\tS2\nmt-Co1\t1.5\t0.25\nCd3e\t3.25\t0\n")
    facts = inspect(root, t2)
    assert facts["count_provenance"]["value"] == "non_integer" and facts["mito_prefix"]["value"] == "mt-"
    rds = root / "data/raw/obj.rds"
    rds.write_bytes(b"not read")
    facts = inspect(root, rds)
    assert all(facts[k]["status"] == "unknown" and "needs R" in facts[k]["how"] for k in G.INSPECTION_FACTS)
    (root / "bra/r_facts.json").write_text(json.dumps({"count_provenance": "integer", "n_cells": 10, "mito_prefix": None}))
    facts = inspect(root, rds, "--r-facts", str(root / "bra/r_facts.json"))
    assert facts["count_provenance"]["value"] == "integer" and facts["count_provenance"]["status"] == "declared"
    assert facts["n_cells"]["value"] == 10 and facts["mito_prefix"]["status"] == "unknown"
    assert not n_codes(root)[0]


def test_inspection_contract_and_stale_file(tmp_path):
    root = make_project(tmp_path)
    assert n_codes(root)[0] == {"N0"}                                         # no inspection yet
    d = write_10x(root / "data/raw/s1", [1, 2, 3])
    inspect(root, d)
    hard, warn = n_codes(root)
    assert not hard and "N4" in warn                                          # intake raw file counts.h5 not inspected
    assert G.main(["inspect", "--root", str(root)]) == 0
    doc = json.loads((root / "bra/inspection.json").read_text())
    doc["inputs"][0]["facts"]["count_provenance"] = {"value": "integer", "status": "sure", "how": "trust me"}
    doc["inputs"][0]["facts"]["n_cells"] = {"value": 5, "status": "unknown", "how": "edited"}
    del doc["inputs"][0]["facts"]["mito_prefix"]
    (root / "bra/inspection.json").write_text(json.dumps(doc))
    assert sum(x.startswith("N1") for x in G.check_inspection(root).hard) == 3
    inspect(root, d)
    write_10x(d, [1, 2, 3, 4])                                                # the data changed after inspection
    assert "N2" in n_codes(root)[0]
    assert G.main(["inspect", "--root", str(root)]) == 1


CAT_MODS = [{"id": "count_model", "name": "Count model", "input_contract": ["raw_counts", "batch_key"]},
            {"id": "pb_de", "name": "Pseudobulk DE", "input_contract": ["raw_counts", "donor_id_replicates>=3"]},
            {"id": "pb_big", "name": "Mixed model", "input_contract": ["donor_id_replicates>=10"]},
            {"id": "niche", "name": "Niche", "input_contract": ["spatial_coords", "cell_type_labels"]},
            {"id": "fine_bins", "name": "Bin to cell", "input_contract": ["2um_bins"]},
            {"id": "plots", "name": "Marker plots", "input_contract": ["log1p_matrix", "pca_embedding_or_counts"]}]


def catalog(tmp: Path) -> Path:
    p = tmp / "catalog.json"
    p.write_text(json.dumps({"modules": CAT_MODS}))
    return p


def blocked(root: Path, cat: Path, *ids: str) -> dict:
    F, res = G.check_methods(root, list(ids), cat)
    assert all(x.startswith(("M1", "M2")) for x in F.hard + F.warn), F.hard
    return {r["id"]: r["status"] for r in res}


def test_method_blocked_only_when_its_contract_fact_is_missing(tmp_path):
    root, cat = make_project(tmp_path), catalog(tmp_path)
    ids = [m["id"] for m in CAT_MODS]
    st = blocked(root, cat, *ids)                                             # no inspection at all
    assert st["plots"] == "pass" and all(st[i] == "blocked" for i in ids if i != "plots")
    inspect(root, write_h5ad(root / "data/raw/m.h5ad", counts_layer=False, donor_col=None))   # normalized only
    st = blocked(root, cat, *ids)
    assert st == {"count_model": "blocked", "pb_de": "blocked", "pb_big": "blocked", "niche": "blocked",
                  "fine_bins": "blocked", "plots": "pass"}
    F, _ = G.check_methods(root, ["count_model"], cat)
    assert len(F.hard) == 1 and "method 'count_model' is blocked" in F.hard[0] and "raw_counts" in F.hard[0]
    assert "Descriptive alternative" in F.hard[0] and "Only this method" in F.hard[0]
    F, _ = G.check_methods(root, ["pb_de"], cat)
    assert len(F.hard) == 2 and any("donor_key is unknown" in x for x in F.hard)
    inspect(root, write_h5ad(root / "data/raw/x.h5ad", spatial=True))         # counts, 4 donors, coordinates
    st = blocked(root, cat, *ids)
    assert st == {"count_model": "pass", "pb_de": "pass", "pb_big": "blocked", "niche": "pass",
                  "fine_bins": "blocked", "plots": "pass"}
    F, res = G.check_methods(root, ["pb_de", "pb_big", "fine_bins"], cat)
    assert any(x.startswith("M2") and "pb_de" in x and "declared" in x for x in F.warn)
    assert any("4 donor(s) found and 10 needed" in x for x in F.hard)
    assert any("fine_bins" in x and "spatial_bin_size_um is unknown" in x for x in F.hard)
    assert next(r for r in res if r["id"] == "pb_de")["input"] == "data/raw/x.h5ad"
    assert G.check_methods(root, ["nope"], cat)[0].hard[0].startswith("M0")
    # the command: a blocked method fails its own call; a passing method's call exits 0
    assert G.main(["inspect", "--root", str(root), "--catalog", str(cat), "--method", "fine_bins"]) == 1
    assert G.main(["inspect", "--root", str(root), "--catalog", str(cat), "--method", "count_model"]) == 0
    assert G.main(["inspect", "--root", str(root), "--catalog", str(cat), "--method", "plots"]) == 0
    doc = json.loads((root / "bra/design.json").read_text())                  # without --method: design.methods
    doc["methods"] = ["count_model", "pb_big"]
    (root / "bra/design.json").write_text(json.dumps(doc))
    assert G.main(["inspect", "--root", str(root), "--catalog", str(cat)]) == 1


def test_method_donors_come_from_intake_for_a_10x_folder_and_bins_from_the_folder(tmp_path):
    root, cat = make_project(tmp_path, n_pat=4), catalog(tmp_path)
    outs = root / "data/raw/hd"
    for um in ("008", "016"):
        write_10x(outs / f"square_{um}um/filtered_feature_bc_matrix", [1, 2, 3])
    inspect(root, outs)
    st = blocked(root, cat, "pb_de", "pb_big", "fine_bins", "niche")
    assert st == {"pb_de": "pass", "pb_big": "blocked", "fine_bins": "blocked", "niche": "blocked"}
    F, _ = G.check_methods(root, ["fine_bins"], cat)
    assert "bin sizes present are [8.0, 16.0]" in F.hard[0]
    write_10x(outs / "square_002um/filtered_feature_bc_matrix", [1, 2, 3])
    inspect(root, outs)
    assert blocked(root, cat, "fine_bins") == {"fine_bins": "pass"}


def test_design_methods_field_is_optional_and_checked(tmp_path):
    root = make_project(tmp_path)
    assert "methods" in G.DESIGN_TEMPLATE
    doc = json.loads((root / "bra/design.json").read_text())
    d14 = lambda: (any(x.startswith("D14") for x in G.check_design(root).hard),  # noqa: E731
                   any(x.startswith("D14") for x in G.check_design(root).warn))
    doc["methods"] = "scvi"
    (root / "bra/design.json").write_text(json.dumps(doc))
    assert d14() == (True, False)
    doc["methods"] = ["no_such_module_id"]
    (root / "bra/design.json").write_text(json.dumps(doc))
    assert d14() == (False, True)
    del doc["methods"]
    (root / "bra/design.json").write_text(json.dumps(doc))
    assert d14() == (False, False)


def test_shipped_catalog_contract_names_map_to_inspection_facts():
    mods = G.load_catalog()
    assert mods, "methods-catalog.json did not load"
    names = {c for m in mods.values() for c in m.get("input_contract") or []}
    mapped = {c for c in names if any(pat.match(c) for pat, _, _ in G.CONTRACT_FACTS)}
    assert "raw_counts" in mapped                                             # the table reaches the real catalog
    for c in mapped:
        assert "_or_" not in c and not c.endswith("_optional"), c             # a choice is never a hard need


def test_intake_and_analyze_skills_wire_the_inspector_and_the_receipt():
    intake = (PLUGIN / "skills/internal/intake/SKILL.md").read_text()
    assert "bra_inspect.py" in intake and "bra_gate.py inspect" in intake and "Rscript -e" in intake
    analyze = (PLUGIN / "skills/internal/analyze/SKILL.md").read_text()
    assert "bra_gate.py inspect --root <project> --method" in analyze
    assert "bra_registry.py --root <project> run" in analyze
    template = (PLUGIN / "skills/references/report-template.md").read_text()
    assert "| Result | Planned | Ran (receipt id) | Verified (registry key) |" in template


# ------------------------------------------------- run receipts (plan section 5, Astra D7)
REG_TOOL = TOOLS / "bra_registry.py"
OK_SCRIPT = ("import json, sys\n"
             "json.dump({'cd8': 1.2, 'args': sys.argv[1:]}, open('Reports/de.json', 'w'))\n"
             "print('wrote Reports/de.json')\n")
FAIL_SCRIPT = OK_SCRIPT + "sys.exit(3)\n"


def run_script(root: Path, script: str, *args: str, with_root: bool = True) -> subprocess.CompletedProcess:
    cmd = [sys.executable, str(REG_TOOL)] + (["--root", str(root)] if with_root else []) + ["run", script, *args]
    return subprocess.run(cmd, capture_output=True, text=True, cwd=root, env={**os.environ, "BRA_PYTHON": sys.executable})


def upsert(root: Path, script: str, source: str = "Reports/de.json") -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(REG_TOOL), "--root", str(root), "upsert", "--id", "DE.cd8", "--label", "x",
                           "--value", "1.2", "--script", script, "--source-file", source], capture_output=True, text=True)


def receipt_project(tmp: Path) -> Path:
    root = make_project(tmp, approve=True)
    contrast(root, paired_rows())                                             # past the contrast preflight
    return root


def test_receipt_lint_clean_script_never_run_is_refused(tmp_path):
    root = receipt_project(tmp_path)
    (root / "scripts/03_de.py").write_text(OK_SCRIPT)
    r = upsert(root, "scripts/03_de.py")
    assert r.returncode != 0 and "has not run successfully since it last changed" in r.stderr
    assert "bra_registry.py --root" in r.stderr and "run scripts/03_de.py" in r.stderr
    assert G.check_receipt(root, "scripts/03_de.py")[0] is None


def test_receipt_failed_run_is_refused(tmp_path):
    root = receipt_project(tmp_path)
    (root / "scripts/03_de.py").write_text(FAIL_SCRIPT)
    r = run_script(root, "scripts/03_de.py")
    assert r.returncode == 3                                                  # the script's own exit status
    rec = G.load_receipts(root)[-1]
    assert rec["exit_status"] == 3 and rec["status"] == "failed"
    r = upsert(root, "scripts/03_de.py")
    assert r.returncode != 0 and "failed (exit 3" in r.stderr


def test_receipt_success_is_recorded_and_accepted(tmp_path):
    root = receipt_project(tmp_path)
    (root / "scripts/03_de.py").write_text(OK_SCRIPT)
    r = run_script(root, "scripts/03_de.py", "--", "--alpha", "0.05")
    assert r.returncode == 0 and "wrote Reports/de.json" in r.stdout          # output is streamed
    rec = G.load_receipts(root)[-1]
    assert re.fullmatch(r"03_de-\d{8}T\d{6}Z", rec["id"]) and rec["script"] == "scripts/03_de.py"
    assert rec["exit_status"] == 0 and rec["argv"][-2:] == ["--alpha", "0.05"] and rec["cwd"] == str(root.resolve())
    assert rec["script_sha256"] == sha(root / "scripts/03_de.py") and rec["wall_seconds"] >= 0
    assert rec["start_utc"].endswith("Z") and rec["end_utc"] >= rec["start_utc"]
    assert rec["interpreter"]["path"] == sys.executable
    assert rec["interpreter"]["version"] == ".".join(str(x) for x in sys.version_info[:3])
    assert [o["path"] for o in rec["outputs"]] == ["Reports/de.json"]         # not the contrast table from before
    assert rec["outputs"][0]["sha256"] == sha(root / "Reports/de.json")
    assert rec["inputs"] == [{"path": "data/raw/counts.h5", "sha256": sha(root / "data/raw/counts.h5"), "size": 9,
                              "hash_reused": False, "matches_intake": True}]
    assert "wrote Reports/de.json" in (root / rec["log"]).read_text()
    assert json.loads((root / "Reports/de.json").read_text())["args"] == ["--alpha", "0.05"]
    got, problem = G.check_receipt(root, "scripts/03_de.py")
    assert got and got["id"] == rec["id"] and not problem
    r = upsert(root, "scripts/03_de.py")
    assert "bra_registry: refused" not in r.stderr                            # past every BRA check
    r = upsert(root, "scripts/03_de.py", source="Reports/contrast_table.csv")
    assert r.returncode != 0 and "was not written by any successful run" in r.stderr
    assert run_script(root, "scripts/03_de.py", with_root=False).returncode == 0   # project found from the script
    recs = G.load_receipts(root)
    assert len(recs) == 2 and len({x["id"] for x in recs}) == 2               # a second run gets its own receipt
    assert all(x["inputs"][0]["hash_reused"] for x in recs[1:]) or recs[0]["inputs"][0]["hash_reused"]


def test_receipt_records_package_versions(tmp_path):
    root = receipt_project(tmp_path)
    (root / "scripts/04.py").write_text("import json\nimport pytest\nfrom pathlib import Path\n"
                                        "Path('Reports/o.json').write_text(json.dumps({'a': 1}))\n")
    assert run_script(root, "scripts/04.py").returncode == 0
    assert G.load_receipts(root)[-1]["packages"] == {"pytest": pytest.__version__}   # stdlib imports carry no version


def test_receipt_script_edited_after_the_run_is_refused(tmp_path):
    root = receipt_project(tmp_path)
    (root / "scripts/03_de.py").write_text(OK_SCRIPT)
    assert run_script(root, "scripts/03_de.py").returncode == 0
    (root / "scripts/03_de.py").write_text(OK_SCRIPT + "# changed the threshold\n")
    r = upsert(root, "scripts/03_de.py")
    assert r.returncode != 0 and "has not run successfully since it last changed" in r.stderr


def test_receipt_output_changed_or_gone_after_the_run_is_refused(tmp_path):
    root = receipt_project(tmp_path)
    (root / "scripts/03_de.py").write_text(OK_SCRIPT)
    assert run_script(root, "scripts/03_de.py").returncode == 0
    (root / "Reports/de.json").write_text(json.dumps({"cd8": 9.9}))
    r = upsert(root, "scripts/03_de.py")
    assert r.returncode != 0 and "Reports/de.json changed after the run" in r.stderr
    (root / "Reports/de.json").unlink()
    assert "is gone" in G.check_receipt(root, "scripts/03_de.py")[1]


PER_UNIT_SCRIPT = ("import json, sys\nfrom pathlib import Path\nu = sys.argv[1]\n"
                   "Path(f'Reports/{u}.json').write_text(json.dumps({'unit': u, 'v': 1.0}))\n"
                   "Path('Reports/README.md').write_text(u)\nprint('wrote', u)\n")


def test_receipt_earlier_clean_run_of_same_script_is_accepted(tmp_path):
    """BRA-L006: a script run once per unit keeps one receipt per run; each still proves its own file."""
    root = receipt_project(tmp_path)
    (root / "scripts/05_unit.py").write_text(PER_UNIT_SCRIPT)
    assert run_script(root, "scripts/05_unit.py", "--", "a").returncode == 0
    assert run_script(root, "scripts/05_unit.py", "--", "b").returncode == 0   # the latest run wrote b only
    got, problem = G.receipt_for_output(root, "scripts/05_unit.py", "Reports/a.json")
    assert got and not problem and got["argv"][-1] == "a"                     # proven by the earlier run
    r = upsert(root, "scripts/05_unit.py", source="Reports/a.json")
    assert "bra_registry: refused" not in r.stderr
    assert (root / "Reports/README.md").read_text() == "b"                    # shared file rewritten later
    assert G.receipt_for_output(root, "scripts/05_unit.py", "Reports/b.json")[0]["argv"][-1] == "b"


def test_receipt_earlier_run_still_refused_when_file_or_script_changed(tmp_path):
    root = receipt_project(tmp_path)
    (root / "scripts/05_unit.py").write_text(PER_UNIT_SCRIPT)
    assert run_script(root, "scripts/05_unit.py", "--", "a").returncode == 0
    assert run_script(root, "scripts/05_unit.py", "--", "b").returncode == 0
    (root / "Reports/a.json").write_text(json.dumps({"unit": "a", "v": 9.9}))   # hand edit after the run
    r = upsert(root, "scripts/05_unit.py", source="Reports/a.json")
    assert r.returncode != 0 and "Reports/a.json changed after the run" in r.stderr
    assert "not written by any successful run" in G.receipt_for_output(root, "scripts/05_unit.py",
                                                                       "Reports/zz.json")[1]
    (root / "scripts/05_unit.py").write_text(PER_UNIT_SCRIPT + "# new threshold\n")
    assert "has not run successfully since it last changed" in G.receipt_for_output(
        root, "scripts/05_unit.py", "Reports/b.json")[1]


def test_receipt_run_needs_approval_lint_and_a_script(tmp_path):
    root = make_project(tmp_path)                                             # design not approved
    (root / "scripts/01.py").write_text(OK_SCRIPT)
    r = run_script(root, "scripts/01.py")
    assert r.returncode != 0 and "not approved" in r.stderr and not G.load_receipts(root)
    assert G.main(["approve", "--root", str(root), "--by", "Author", "--quote", QUOTE]) == 0
    (root / "scripts/02.py").write_text("sc.tl.leiden(a)\n")
    r = run_script(root, "scripts/02.py")
    assert r.returncode != 0 and "lint" in r.stderr and not G.load_receipts(root)
    (root / "notes.py").write_text(OK_SCRIPT)
    assert "under scripts/" in run_script(root, "notes.py").stderr
    (root / "scripts/03.sh").write_text("echo hi\n")
    assert ".py or .R" in run_script(root, "scripts/03.sh").stderr
    assert not G.load_receipts(root)


def test_report_gate_needs_receipts_and_the_run_status_table(tmp_path):
    root = make_project(tmp_path, approve=True)
    (root / "scripts/01_qc.py").write_text(GOOD_PY)
    write_registry(root, "scripts/01_qc.py")
    rp = root / "Reports/analysis_report_test_2026-11-28.md"
    codes = lambda: {x.split(":")[0] for x in G.check_report(root, rp).hard}  # noqa: E731
    rp.write_text(report_body("text"))                                        # no run, no table
    assert codes() == {"R8", "R9"}
    rid = fake_receipt(root, "scripts/01_qc.py")
    rp.write_text(report_body(status_table(f"| DE x | yes | {rid} | DE.x |")))
    assert not G.check_report(root, rp).hard
    rp.write_text(report_body(status_table(f"| DE x | yes | `{rid}` | DE.x |", "| Trajectory | yes | not run | no |")))
    assert not G.check_report(root, rp).hard                                  # planned and not run is honest
    for row, why in ((f"| DE x | yes | {rid} | DE.zzz |", "not a registry key"),
                     ("| DE x | yes | not run | DE.x |", "names no successful run"),
                     ("| DE x | yes | 01_qc-20200101T000000Z | DE.x |", "receipt id of a successful run"),
                     (f"| DE x |  | {rid} | DE.x |", "Planned is empty"),
                     (f"| Other | yes | {rid} | no |", "DE.x is not in the run-status table")):
        rp.write_text(report_body(status_table(row)))
        assert any(x.startswith("R9") and why in x for x in G.check_report(root, rp).hard), why
    rp.write_text(report_body(status_table(f"| DE x | yes | {rid} | DE.x |")))
    (root / "Reports/out_01_qc.json").write_text("{\"edited\": true}")        # output changed after the run
    assert codes() == {"R8"}
    fake_receipt(root, "scripts/01_qc.py", exit_status=1, stamp="20991231T235959Z")   # a later, failed run
    assert any(x.startswith("R8") and "failed" in x for x in G.check_report(root, rp).hard)


# ------------------------------------------------- survival stage (plan section 6, author directive A1, Astra C)
CUT_R = 'set.seed(42)\nlibrary(survminer)\nres.cut <- surv_cutpoint(d, time = "time", event = "event", variables = "score")\n'


def test_lint_cutpoint_search_needs_the_exploratory_line(tmp_path):
    hard, _ = lint_codes(tmp_path, CUT_R, "s.R")
    assert "S17" in hard
    hard, warn = lint_codes(tmp_path, "# bra: exploratory cutoff\n" + CUT_R, "s.R")
    assert "S17" not in hard and "S17" in warn                               # allowed, and still flagged for the report
    for call in ("mt <- maxstat.test(Surv(t, e) ~ x, data=d, smethod='LogRank')", "cutp(fit)",
                 "res.cat <- surv_categorize(res.cut)", "cp <- cutpointr(d, x, y)"):
        assert "S17" in lint_codes(tmp_path, "set.seed(42)\n" + call + "\n", "s.R")[0], call
    assert "S17" in lint_codes(tmp_path, "from cutpoints import optimal_cutpoint\nc = optimal_cutpoint(df)\n")[0]
    hard, warn = lint_codes(tmp_path, "# maxstat was considered and not used\ncutpoint <- 0.5\nhigh <- d$score > cutpoint\n", "s.R")
    assert "S17" not in hard | warn                                          # a fixed cutoff is not a search


def test_lint_cox_model_needs_a_proportional_hazards_check(tmp_path):
    py = "from lifelines import CoxPHFitter\ncph = CoxPHFitter()\ncph.fit(df, 'time', 'event')\n"
    hard, warn = lint_codes(tmp_path, py)
    assert "S18" in warn and "S18" not in hard
    assert "S18" not in lint_codes(tmp_path, py + "cph.check_assumptions(df)\n")[1]
    r = "library(survival)\nfit <- coxph(Surv(t, e) ~ x, data = d)\n"
    assert "S18" in lint_codes(tmp_path, r, "s.R")[1]
    assert "S18" not in lint_codes(tmp_path, r + "cox.zph(fit)\n", "s.R")[1]
    sk = "from sksurv.linear_model import CoxnetSurvivalAnalysis\nm = CoxnetSurvivalAnalysis(l1_ratio=0.9)\n"
    assert "S18" in lint_codes(tmp_path, sk)[1]
    assert "S18" not in lint_codes(tmp_path, sk + "res = proportional_hazard_test(cph, df)\n")[1]
    assert "S18" not in lint_codes(tmp_path, "# coxph is fitted in 07_cox.R\nx <- 1\n", "s.R")[1]


SURV_SCRIPT = ("import json\n"
               "outcome = ['os_months', 'os_event']\n"
               "json.dump({'hr': 1.4, 'cols': outcome}, open('Reports/cox.json', 'w'))\n")
FEATURE_SCRIPT = ("import json\n# os_months is not read here\n"
                  "json.dump({'n': 4}, open('Reports/feature.json', 'w'))\n")


def survival_project(tmp: Path) -> Path:
    """An approved project whose question is an outcome association, with the outcome columns named."""
    root = make_project(tmp)
    q = write_question(root, question_type="outcome_association", timepoint="pre-treatment",
                       endpoint="overall survival", time_origin="diagnosis", treatment_arms="controlled",
                       outcome_columns=["os_months", "os_event"])
    doc = json.loads((root / "bra/design.json").read_text())
    doc["estimand"]["endpoint"] = q["endpoint"]
    (root / "bra/design.json").write_text(json.dumps(doc))
    assert G.main(["approve", "--root", str(root), "--by", "Author", "--quote", QUOTE]) == 0
    contrast(root, paired_rows())
    return root


def write_freeze(root: Path, stamp: bool = True, table: str = "patient_id,spp1_fraction\nP1,0.2\nP2,0.4\n", **over) -> int:
    (root / "Reports/feature_table.csv").write_text(table)
    doc = dict(G.FREEZE_TEMPLATE, feature="SPP1+ macrophage fraction", definition="scripts/05_feature.py, TAM taxonomy",
               units="fraction", denominator="recovered myeloid cells", aggregation="cells pooled per patient",
               qc_exclusions="none", discovery_status="discovered_blind",
               cutoff={"type": "continuous", "value": "", "source": ""}, time_origin="diagnosis",
               specimen_timing="at_or_before_origin", feature_table={"path": "Reports/feature_table.csv", "sha256": ""})
    doc.update(over)
    (root / G.FREEZE_FILE).write_text(json.dumps(doc))
    return G.main(["freeze", "--root", str(root)]) if stamp else -1


def f_codes(root: Path) -> set:
    return {x.split(":")[0] for x in G.check_feature_freeze(root).hard}


def test_feature_freeze_missing(tmp_path):
    root = survival_project(tmp_path)
    assert G.needs_survival(root) and G.outcome_columns(root) == ["os_months", "os_event"]
    assert f_codes(root) == {"F1"}
    st = G.check_status(root)                                                 # the feature may not exist yet:
    assert not st.hard and any(x.startswith("F1") for x in st.warn)           # status warns, omics scripts still run
    (root / "scripts/05_feature.py").write_text(FEATURE_SCRIPT)               # names an outcome column in a comment only
    assert run_script(root, "scripts/05_feature.py").returncode == 0
    (root / "scripts/06_cox.py").write_text(SURV_SCRIPT)
    assert G.reads_outcomes(root / "scripts/06_cox.py", G.outcome_columns(root)) == ["os_months", "os_event"]
    r = run_script(root, "scripts/06_cox.py")                                 # reads outcomes: refused without a freeze
    assert r.returncode != 0 and "feature freeze is not in order" in r.stderr and "F1" in r.stderr
    assert [x["script"] for x in G.load_receipts(root)] == ["scripts/05_feature.py"]
    fake_receipt(root, "scripts/06_cox.py", stamp="20200101T000000Z")         # it ran anyway, with no freeze
    assert f_codes(root) == {"F1", "F4"} and {x.split(":")[0] for x in G.check_status(root).hard} == {"F1", "F4"}
    assert G.main(["freeze", "--root", str(root)]) == 1                       # writes the template to fill
    assert json.loads((root / G.FREEZE_FILE).read_text()) == G.FREEZE_TEMPLATE


def test_feature_freeze_not_needed_for_other_question_types(tmp_path):
    root = make_project(tmp_path, approve=True)
    assert not G.needs_survival(root)
    assert not G.freeze_for_status(root).hard and not G.freeze_for_status(root).warn
    (root / "scripts/06_cox.py").write_text(SURV_SCRIPT)
    contrast(root, paired_rows())
    assert run_script(root, "scripts/06_cox.py").returncode == 0


def test_feature_freeze_present_and_its_fields(tmp_path):
    root = survival_project(tmp_path)
    assert write_freeze(root, stamp=False) == -1 and f_codes(root) == {"F3"}  # filled but not stamped
    assert write_freeze(root) == 0 and not f_codes(root)
    doc = json.loads((root / G.FREEZE_FILE).read_text())
    assert doc["feature_table"]["sha256"] == sha(root / "Reports/feature_table.csv") and doc["frozen_utc"].endswith("Z")
    assert not G.check_status(root).hard
    assert G.main(["survival", "--root", str(root)]) == 0
    before = (root / G.FREEZE_FILE).read_text()
    assert G.main(["freeze", "--root", str(root)]) == 0                       # unchanged table: not stamped again
    assert (root / G.FREEZE_FILE).read_text() == before
    for over, code in (({"denominator": ""}, "F2"), ({"units": "unknown"}, "F2"), ({"discovery_status": "new"}, "F2"),
                       ({"cutoff": {"type": "prespecified", "value": "0.3", "source": ""}}, "F2"),
                       ({"specimen_timing": "after_origin"}, "F5")):
        assert write_freeze(root, **over) == 1 and f_codes(root) == {code}, over
    assert write_freeze(root, specimen_timing="after_origin", landmark="date of resection") == 0
    assert write_freeze(root, table="patient_id,spp1_fraction,os_event\nP1,0.2,1\n") == 1 and f_codes(root) == {"F6"}
    assert write_freeze(root) == 0
    (root / "Reports/feature_table.csv").write_text("patient_id,spp1_fraction\nP1,0.9\nP2,0.4\n")
    assert f_codes(root) == {"F3"} and any(x.startswith("F3") for x in G.check_status(root).hard)
    assert G.main(["freeze", "--root", str(root)]) == 0 and not f_codes(root)    # a new freeze of the new table
    q = json.loads((root / "bra/question.json").read_text())                  # no outcome column named anywhere
    q["outcome_columns"] = []
    (root / "bra/question.json").write_text(json.dumps(q))
    assert "F2" in f_codes(root)
    assert write_freeze(root, outcome_columns=["os_months"]) == 0 and G.outcome_columns(root) == ["os_months"]


def test_feature_freeze_written_after_an_outcome_reading_run(tmp_path):
    root = survival_project(tmp_path)
    assert write_freeze(root) == 0
    (root / "scripts/06_cox.py").write_text(SURV_SCRIPT)
    assert run_script(root, "scripts/06_cox.py").returncode == 0              # freeze first, then the outcome script
    assert not f_codes(root)
    up = lambda: subprocess.run([sys.executable, str(REG_TOOL), "--root", str(root), "upsert", "--id", "COX.hr",  # noqa: E731
                                 "--label", "x", "--value", "1.4", "--script", "scripts/06_cox.py",
                                 "--source-file", "Reports/cox.json"], capture_output=True, text=True)
    assert "bra_registry: refused" not in up().stderr
    rec = root / f"bra/runs/{G.load_receipts(root)[-1]['id']}.json"           # the same run, dated before the freeze
    doc = json.loads(rec.read_text())
    doc["start_utc"] = doc["end_utc"] = "2020-01-01T00:00:00Z"
    rec.write_text(json.dumps(doc))
    assert f_codes(root) == {"F4"}
    st = G.check_status(root)                                                 # status lets the script run again
    assert not st.hard and any(x.startswith("F4") for x in st.warn)
    r = up()                                                                  # but its result is not registered
    assert r.returncode != 0 and "F4" in r.stderr and "started before" in r.stderr
    assert not G.check_feature_freeze(root, ["scripts/05_other.py"]).hard     # F4 is limited to the named scripts
    write_registry(root, "scripts/06_cox.py")                                 # the report gate refuses it too
    rp = root / "Reports/analysis_report_test_2026-12-02.md"
    rp.write_text(report_body(status_table(f"| DE x | yes | {doc['id']} | DE.x |")))
    assert {x.split(":")[0] for x in G.check_report(root, rp).hard} == {"F4"}
    (root / G.REGISTRY).unlink()
    rp.unlink()
    assert run_script(root, "scripts/06_cox.py").returncode == 0              # run again on the frozen feature
    assert not f_codes(root) and "bra_registry: refused" not in up().stderr


def set_methods(root: Path, ids: list) -> None:
    doc = json.loads((root / "bra/design.json").read_text())
    doc["methods"] = ids
    (root / "bra/design.json").write_text(json.dumps(doc))
    assert G.main(["approve", "--root", str(root), "--by", "Author", "--quote", QUOTE]) == 0
    contrast(root, paired_rows())


def test_registry_refuses_blocked_planned_method_and_missing_inspection(tmp_path):
    root = receipt_project(tmp_path)
    (root / "scripts/03_de.py").write_text(OK_SCRIPT)
    assert run_script(root, "scripts/03_de.py").returncode == 0               # no design.methods: nothing to check
    assert "bra_registry: refused" not in upsert(root, "scripts/03_de.py").stderr
    set_methods(root, ["pseudobulk_deseq2_edger"])                            # needs raw_counts and >= 3 donors
    for r in (run_script(root, "scripts/03_de.py"), upsert(root, "scripts/03_de.py")):
        assert r.returncode != 0 and "bra/inspection.json is missing" in r.stderr and "design.methods" in r.stderr
    inspect(root, write_h5ad(root / "data/raw/m.h5ad", counts_layer=False, donor_col=None))   # normalized only
    for r in (run_script(root, "scripts/03_de.py"), upsert(root, "scripts/03_de.py")):
        assert r.returncode != 0 and "fails its input check" in r.stderr
        assert "M1" in r.stderr and "pseudobulk_deseq2_edger" in r.stderr and "raw_counts" in r.stderr
    n = len(G.load_receipts(root))
    set_methods(root, ["decoupler", "no_such_module_id"])                     # nothing the inspection must show
    r = run_script(root, "scripts/03_de.py")
    assert r.returncode != 0 and "M0" in r.stderr and len(G.load_receipts(root)) == n
    set_methods(root, ["pseudobulk_deseq2_edger"])
    inspect(root, write_h5ad(root / "data/raw/x.h5ad"))                       # counts and 4 donors: the check passes
    assert run_script(root, "scripts/03_de.py").returncode == 0
    assert "bra_registry: refused" not in upsert(root, "scripts/03_de.py").stderr


SURVIVAL_MODULES = ("km_logrank_survival", "cox_lifelines", "penalized_cox_glmnet", "random_survival_forest",
                    "time_dependent_roc", "landmark_analysis")


def test_suggester_returns_the_survival_modules(tmp_path, capsys):
    root = make_project(tmp_path)
    ask = dict(timepoint="pre-treatment", endpoint="overall survival", time_origin="diagnosis", treatment_arms="controlled")

    def suggest(qt: str) -> tuple[dict, dict]:
        write_question(root, approve=False, question_type=qt, **ask)
        capsys.readouterr()
        assert BS.main(["--root", str(root), "--json"]) == 0
        s = json.loads(capsys.readouterr().out)
        return {a["id"]: a for a in s["answers"]}, {e["id"]: e for e in s["extensions"]}

    ans, ext = suggest("outcome_association")
    assert set(SURVIVAL_MODULES) <= set(ans)
    manifest = PLUGIN.parent / 'PREVIEW.json'
    inventory = json.loads(manifest.read_text())['examples'] if manifest.exists() else {}
    for key in SURVIVAL_MODULES:
        upstream = key in inventory and not inventory[key]['bundled']
        assert ans[key]['first_choice'] is (not upstream)
        if upstream:
            assert ans[key]['status'] == 'reference'
            assert ans[key]['source'] == 'Upstream only ' + inventory[key]['source']['url']
    assert ans["cox_lifelines"]["source"] == "pack skill bio-clinical-biostatistics-survival-analysis"
    assert ans["random_survival_forest"]["source"] == "pack skill scikit-survival"
    assert "maxstat_cutpoint" not in ans and ext["maxstat_cutpoint"]["role"] == "extension"   # never an answer
    assert ext["maxstat_cutpoint"]["answers"].startswith("EXPLORATORY ONLY")
    ans, _ = suggest("response_prediction")
    assert "logistic_response_model" in ans
    ans, _ = suggest("signature_validation")
    assert {"gsva_ssgsea_scoring", "cox_lifelines", "time_dependent_roc"} <= set(ans)
    mods = G.load_catalog()
    for src in ("pseudobulk_deseq2_edger", "decoupler", "cnmf", "copykat_scevan"):       # omics steps lead to survival
        assert "cox_lifelines" in mods[src]["extends"], src
    example = (PLUGIN / "modules/maxstat_cutpoint/example.R").read_text()
    assert "# bra: exploratory cutoff" in example
    F = G.lint_file(PLUGIN / "modules/maxstat_cutpoint/example.R", None)
    assert not F.hard and any(x.startswith("S17") for x in F.warn)


def test_survival_stage_is_wired_into_the_skills():
    skill = (PLUGIN / "skills/internal/survival/SKILL.md").read_text()
    for needle in ("bra/feature_freeze.json", "bra_gate.py freeze", "denominator", "time origin", "# bra: exploratory cutoff",
                   "events per", "proportional hazards", "patient overlap", "logistic", "Small cohorts",
                   "bio-clinical-biostatistics-survival-analysis", "bio-machine-learning-survival-analysis",
                   "scikit-survival", *SURVIVAL_MODULES, "maxstat_cutpoint", "gsva_ssgsea_scoring"):
        assert needle in skill, needle
    assert len(skill.split()) < 1100, "the survival stage is process only and stays short"
    question = (PLUGIN / "skills/internal/question/SKILL.md").read_text()
    assert "skills/internal/survival/SKILL.md" in question and "outcome_columns" in question
    assert "outcome_columns" in G.QUESTION_TEMPLATE
    analyze = (PLUGIN / "skills/internal/analyze/SKILL.md").read_text()
    assert "S1-S18" in analyze and "skills/internal/survival/SKILL.md" in analyze and "design.methods" in analyze
    rigor = (PLUGIN / "skills/references/rigor-standards.md").read_text()
    for code in ("| S17 |", "| S18 |", "| F1-F6 |"):
        assert code in rigor, code
    handoff = (PLUGIN / "skills/references/handoff-to-cra.md").read_text()
    assert "Both plugins can fit survival" in handoff and "bra/feature_freeze.json" in handoff
    assert "frozen patient-level feature table" in handoff
    examples = (PLUGIN / "skills/internal/analyze/references/workflow-examples.md").read_text()
    assert "skills/internal/survival/SKILL.md" in examples and "Tool: survival_curve" not in examples


# ------------------------------------------------- headline review (plan section 7, Astra C and D4)
def headline_project(tmp: Path) -> tuple[Path, Path]:
    root = make_project(tmp, approve=True)
    (root / "scripts/01_qc.py").write_text(GOOD_PY)
    write_registry(root, "scripts/01_qc.py")
    rid = fake_receipt(root, "scripts/01_qc.py")
    rp = root / "Reports/analysis_report_test_2026-12-02.md"
    rp.write_text(report_body(status_table(f"| DE x | yes | {rid} | DE.x |")))
    return root, rp


def with_headline(rp: Path, *tables: str) -> None:
    text = report_body("X")                      # only to find the default section body
    default = headline()
    assert default in rp.read_text() and default in text
    rp.write_text(rp.read_text().replace(default, "\n\n".join(tables)))


def r10(root: Path, rp: Path) -> list:
    return [x for x in G.check_report(root, rp).hard if x.startswith("R10")]


def test_headline_table_present_and_complete(tmp_path):
    root, rp = headline_project(tmp_path)
    assert not G.check_report(root, rp).hard
    good = rp.read_text()
    with_headline(rp, "The x score went up.")                                   # prose, no table
    assert any("one table per headline finding" in x for x in r10(root, rp))
    for drop in ("Strongest_alternative_explanation", "Positive_control", "Negative_control", "Claim_ceiling",
                 "Method_evidence", "Next_decision", "Denominator"):
        rp.write_text(good)
        with_headline(rp, headline(), headline(**{drop: None}))
        hard = r10(root, rp)
        assert hard and all("headline table 2" in x for x in hard), (drop, hard)
    rp.write_text(good)
    with_headline(rp, headline().replace("| Claim ceiling | association |", "| Claim ceiling | |"))
    assert any("'claim ceiling' is empty" in x for x in r10(root, rp))
    for key, bad in (("Negative_control", "none"), ("Positive_control", "TBD"), ("Denominator", "all cells"),
                     ("Effect_(95%_CI)", "higher in responders"), ("Effect_(95%_CI)", "log2 fold change 1.2"),
                     ("Method_evidence", "DESeq2"), ("Next_decision", "publish"), ("Next_decision", "advance to")):
        rp.write_text(good)
        with_headline(rp, headline(**{key: bad}))
        assert r10(root, rp), (key, bad)
    rp.write_text(good)                           # every allowed decision, a descriptive finding, a ### heading
    with_headline(rp, "### H1\n" + headline(Next_decision="stop"),
                  "### H2\n" + headline(Next_decision="advance to multiplex immunofluorescence on the paired blocks",
                                        Claim_ceiling="**mechanism needs experiment**"),
                  headline(**{"Effect_(95%_CI)": "descriptive: three clusters share the marker set",
                              "Claim_ceiling": "`putative state`"}))
    assert not G.check_report(root, rp).hard, G.check_report(root, rp).hard


def test_headline_claim_ceiling_is_from_the_list(tmp_path):
    root, rp = headline_project(tmp_path)
    good = rp.read_text()
    for ceiling in ("mechanism", "practice-changing", "causal", "validated"):
        rp.write_text(good)
        with_headline(rp, headline(Claim_ceiling=ceiling))
        assert any("must be one of" in x for x in r10(root, rp)), ceiling
    for ceiling in G.CLAIM_CEILINGS[:3]:
        rp.write_text(good)
        with_headline(rp, headline(Claim_ceiling=ceiling))
        assert not r10(root, rp), ceiling
    rp.write_text(good)                           # the top ceiling needs an external cohort in the design
    with_headline(rp, headline(Claim_ceiling="validated in independent cohort"))
    assert any("external validation" in x for x in r10(root, rp))


def test_headline_method_evidence_matches_the_catalog_and_wording_warns(tmp_path):
    root, rp = headline_project(tmp_path)
    good = rp.read_text()
    with_headline(rp, headline(Method_evidence="pseudobulk_deseq2_edger: preprint"))
    assert any("'peer_reviewed' in the methods catalog" in x for x in r10(root, rp))
    rp.write_text(good)
    assert not G.check_report(root, rp).warn or not any(x.startswith("R11") for x in G.check_report(root, rp).warn)
    with_headline(rp, headline(Finding="SPP1 macrophages drive resistance through SPP1-CD44 signalling"))
    F = G.check_report(root, rp)
    assert not F.hard and any(x.startswith("R11") and "drive" in x for x in F.warn)
    rp.write_text(good.replace("## 13. Limitations\ntext", "## 13. Limitations\nThis is practice-changing."))
    F = G.check_report(root, rp)
    assert not F.hard and any(x.startswith("R11") and "practice-changing" in x for x in F.warn)


def test_report_template_headline_example_passes_the_gate(tmp_path):
    template = (PLUGIN / "skills/references/report-template.md").read_text()
    for needle in ("## 12. Headline review", *G.CLAIM_CEILINGS, "`stop`, `report as exploratory`",
                   "putative state", "not pathway activation", "motivates an experiment", "never the default"):
        assert needle in template, needle
    body = G._section_deep(template, "Headline review")
    example = "\n".join(ln for ln in body.splitlines() if ln.startswith("|"))
    root, rp = headline_project(tmp_path)
    with_headline(rp, example)
    assert not r10(root, rp), r10(root, rp)
    skill = (PLUGIN / "skills/internal/report/SKILL.md").read_text()
    for needle in ("Headline review", "claim ceiling", "strongest alternative explanation", "positive control",
                   "negative control", "attacks each headline table", "R10"):
        assert needle in skill, needle
    assert "Limitations or Sensitivity sections" not in skill       # the old, separate red-team record is gone
    assert len(skill.split()) < 520, "the report stage stays short"
    assert "| R10 |" in (PLUGIN / "skills/references/rigor-standards.md").read_text()


# ------------------------------------------------- Kang 2018 fixture (plan section 8, Astra D8)
KANG = Path(__file__).resolve().parent / "fixtures" / "kang2018"


def kang_project(tmp: Path) -> Path:
    """A project built from the public-metadata fixture: intake, question and design copied in, both approved."""
    root = tmp / "kang"
    assert G.main(["init", "--root", str(root), "--name", "Kang 2018 fixture", "--modality", "scrna",
                   "--question", "Which genes change in each blood cell type after IFN-beta?"]) == 0
    for name in ("intake.json", "question.json", "design.json"):
        (root / "bra" / name).write_text((KANG / name).read_text())
    return root


def test_kang_fixture_files_and_table():
    for name in ("SOURCE.md", "build_fixture.py", "contrast_table.csv", "intake.json", "question.json",
                 "design.json", "broken/contrast_table.csv"):
        assert (KANG / name).is_file(), name
    assert not list(KANG.rglob("*.gz")) and not list(KANG.rglob("*.mtx*")), "no downloaded data in the repository"
    source = (KANG / "SOURCE.md").read_text()
    intake = json.loads((KANG / "intake.json").read_text())
    digest = intake["datasets"][0]["raw_files"][0]["sha256"]
    assert digest in source and digest in (KANG / "build_fixture.py").read_text()
    assert "GSE96583" in source and "2026-12-02" in source and "Terms" in source
    import csv
    rows = list(csv.DictReader((KANG / "contrast_table.csv").open()))
    types = [c for c in rows[0] if c not in G.CONTRAST_FIXED]
    assert len(rows) == 16 and len({r["patient"] for r in rows}) == 8 and len(types) == 8
    assert {r["group"] for r in rows} == {"ctrl", "stim"}
    assert all(sum(r["patient"] == p for r in rows) == 2 for p in {r["patient"] for r in rows})
    assert sum(int(r[t]) for r in rows for t in types) == 24673          # singlets with a cell-type label
    assert [s["sample_id"] for s in intake["samples"]] == [r["sample"] for r in rows]
    broken = list(csv.DictReader((KANG / "broken/contrast_table.csv").open()))
    assert len(broken) == 15 and all(r["site"] == {"ctrl": "site_A", "stim": "site_B"}[r["group"]] for r in broken)


def test_kang_fixture_valid_set_passes_question_design_and_contrast(tmp_path):
    root = kang_project(tmp_path)
    F = G.check_intake(root)
    assert not F.hard and all(x.startswith("I4") for x in F.warn)       # the raw download is not in the repository
    assert not G.check_question(root).hard
    assert G.main(["approve", "--root", str(root), "--stage", "question", "--by", "Author",
                   "--quote", QUESTION_QUOTE]) == 0
    assert not G.check_design(root).hard, G.check_design(root).hard
    assert G.main(["approve", "--root", str(root), "--by", "Author", "--quote", QUOTE]) == 0
    assert G.main(["status", "--root", str(root)]) == 0
    (root / "Reports/contrast_table.csv").write_text((KANG / "contrast_table.csv").read_text())
    assert G.main(["contrast", "--root", str(root), "Reports/contrast_table.csv"]) == 0
    rec = json.loads((root / "bra/contrast.json").read_text())
    assert not rec["hard"] and not G.check_contrast(root).hard
    # the real study ran one 10x lane per condition: recorded as an accepted exception, shown as a warning
    assert any(x.startswith("C3") and "batch" in x for x in rec["warn"])
    assert all(v["ctrl"]["patients"] == 8 and v["stim"]["patients"] == 8 and v["complete_pairs"] == 8
               for v in rec["targets"].values())
    assert rec["targets"]["cd4_t_cells"]["ctrl"]["cells"] == 5161


def test_kang_fixture_broken_copy_fails_with_pair_lost_and_confounding(tmp_path):
    root = kang_project(tmp_path)
    assert G.main(["approve", "--root", str(root), "--stage", "question", "--by", "Author",
                   "--quote", QUESTION_QUOTE]) == 0
    assert G.main(["approve", "--root", str(root), "--by", "Author", "--quote", QUOTE]) == 0
    (root / "Reports/contrast_table.csv").write_text((KANG / "broken/contrast_table.csv").read_text())
    assert G.main(["contrast", "--root", str(root), "Reports/contrast_table.csv"]) == 1
    hard = json.loads((root / "bra/contrast.json").read_text())["hard"]
    assert {x.split(":")[0] for x in hard} == {"C2", "C3"}, hard
    assert any("pair '1039' lost its stim member" in x for x in hard)
    assert any(x.startswith("C3") and "site perfectly separates the groups" in x for x in hard)
    assert not any(x.startswith("C3") and x.split(": ", 1)[1].startswith("batch") for x in hard)
    assert any(x.startswith("C0") or x.startswith("C2") for x in G.check_contrast(root).hard)
    # without the recorded exception, the true lane = condition overlap stops the valid table too
    d = json.loads((root / "bra/design.json").read_text())
    d["contrast_exceptions"] = []
    (root / "bra/design.json").write_text(json.dumps(d))
    (root / "Reports/contrast_table.csv").write_text((KANG / "contrast_table.csv").read_text())
    assert G.main(["contrast", "--root", str(root), "Reports/contrast_table.csv"]) == 1
    hard = json.loads((root / "bra/contrast.json").read_text())["hard"]
    assert {x.split(":")[0] for x in hard} == {"C3"} and "batch perfectly separates" in hard[0]


def test_portable_contrast_identity():
    rows = [dict(patient=str(i), sample=f"{i}_{j}", pair_id=str(i), study="a", group=str(j), T=20)
            for i in range(4) for j in range(2)]
    d = {"paired": True, "min_patients_per_group": 3}
    f, out = G.contrast_findings(rows + [dict(r, study="b") for r in rows], ["T"], d)
    assert not f.hard and out["targets"]["T"]["complete_pairs"] == 8
    for change in [dict(patient="other"), dict(pair_id=""), dict(study="")]:
        assert G.contrast_findings([dict(rows[0], **change)] + rows[1:], ["T"], d)[0].hard
    conf = [dict(r, study=r["group"], pair_id="") for r in rows]
    assert any("C3" in x for x in G.contrast_findings(conf, ["T"], {"paired": False})[0].hard)
    assert G.contrast_findings(rows + [dict(r, pair_id="extra") for r in rows[:2]], ["T"], d)[0].hard


def test_ineligible_modality_and_incomplete_evidence():
    result = BS.suggest({"question_type": "spatial_niche"}, list(G.load_catalog().values()), "bulk RNA-seq")
    assert result["answers"] and all(not x["first_choice"] and x["confidence"] == "unknown"
                                     for x in result["answers"])
    f = G.Findings()
    G.check_tools({"tools": [dict(GOOD_TOOL, benchmarks=[{"source": "x", "independent": True}])]}, f)
    assert f.hard


def test_confidence_requires_reason_and_controls(tmp_path):
    for v in (None, "high - this is convincing", "certain - reviewed manually", "unknown"):
        f = G.Findings()
        G.check_headline(f, tmp_path, "## Headline review\n" + headline(Confidence=v))
        assert any("confidence" in x for x in f.hard)
    f = G.Findings()
    G.check_headline(f, tmp_path, "## Headline review\n" + headline(Confidence="unknown - raw counts missing"))
    assert not f.hard


def test_portable_cli(tmp_path):
    def cli(*args):
        return subprocess.run([sys.executable, str(TOOLS / "bra.py"), *args], cwd=tmp_path,
                              capture_output=True, text=True)
    info = json.loads(cli("describe").stdout)
    assert len(info["stages"]) == 8
    for stage in info["stages"]:
        assert json.loads(cli("stage", stage).stdout)["instructions"]
    assert cli("method", "../other").returncode
    assert cli("gate", "status", "--root", str(tmp_path)).returncode
    assert cli("gate", "approve").returncode
    assert json.loads(cli("method", "numbat").stdout)["module"]["id"] == "numbat"
    assert json.loads(cli("doctor").stdout)["host_guard"] == "unverified"


def test_curated_sources_and_drift(tmp_path, monkeypatch):
    import bra
    import csv
    with (bra.REF / "skill-index.tsv").open(encoding="utf8") as f:
        names = [r["name"] for r in csv.DictReader(f, delimiter="\t")]
    assert sorted(names) == sorted(bra.pins())
    assert all(re.fullmatch("[a-f0-9]{64}", v) for v in bra.pins().values())
    monkeypatch.setenv("BRA_KDENSE_ROOT", str(tmp_path))
    row = {"name": "scanpy", "pack": "K-Dense", "category": "-"}
    assert bra.resolve(row)["source"] == "missing"
    file = tmp_path / "skills/scanpy/SKILL.md"
    file.parent.mkdir(parents=True)
    file.write_text("modified")
    assert bra.resolve(row)["source"] == "review"
    assert bra.resolve(row)["confidence"] == "unknown"
    cards = json.loads(subprocess.check_output([sys.executable, str(TOOLS / "bra.py"), "curate"]))
    assert {"QUICHE", "VALIS", "Proseg"} <= {r["method"] for r in cards}
    assert all(r["skills"] and r["reference"] and r["check"] and r["inputs"] and r["limit"]
               and r["confidence"] == "unknown" for r in cards)


def test_next_respects_approvals(tmp_path):
    root = make_project(tmp_path)
    def action():
        return json.loads(subprocess.check_output([sys.executable, str(TOOLS / "bra.py"), "next",
                                                   "--root", str(root)]))["action"]
    assert action() == "author-design"
    (root / "bra/approvals/question.json").unlink()
    assert action() == "author-question"


def test_stale_contrast_receipt(tmp_path):
    root = make_project(tmp_path, approve=True)
    assert contrast(root, paired_rows())[0] == 0
    record = root / G.CONTRAST_FILE
    obj = json.loads(record.read_text())
    obj.pop("contrast_schema")
    record.write_text(json.dumps(obj))
    assert G.check_contrast(root).hard


# Search-only checks: temporary text fixtures, no analysis packages or scientific execution.
def test_search_reports_index_gap(tmp_path, monkeypatch):
    import bra
    monkeypatch.delenv('BRA_KDENSE_ROOT', raising=False)
    rows = [dict(pack='K-Dense', name='scanpy', description='Single-cell QC',
                 category='-', path=str(tmp_path / 'missing.md'))]
    result = bra.search(rows, 'scprint2')
    assert result['schema'] == 2 and result['status'] == 'no_matches'
    assert result['matches'] == [] and result['gap'] == 'unresolved_coverage'
    assert 'No matching established skill found in the index' in result['message']
    assert 'installed pack contents' in result['next_action']
    assert set(result['packs_searched']) == {'bioSkills', 'K-Dense'}
    with pytest.raises(ValueError):
        bra.search(rows, '   ')


def test_search_distinguishes_access_and_candidates(tmp_path, monkeypatch):
    import bra
    monkeypatch.delenv('BRA_KDENSE_ROOT', raising=False)
    file = tmp_path / 'SKILL.md'
    rows = [dict(pack='K-Dense', name='scanpy', description='Single-cell QC',
                 category='-', path=str(file))]
    blocked = bra.search(rows, 'SCANPY')
    assert blocked['status'] == 'access_blocked' and blocked['gap'] == 'access'
    assert blocked['blocked_paths'] == [str(file)]
    assert blocked['matches'][0]['access_error'] == 'FileNotFoundError'
    file.write_text('Fixture instructions')
    found = bra.search(rows, ' scanpy ')
    assert found['status'] == 'matches_found' and found['gap'] is None
    assert found['matches'][0]['source'] == 'review'
    assert 'coverage has not yet been established' in found['message']
    rows.append(dict(rows[0], name='scanpy-extra', path=str(tmp_path / 'absent.md')))
    partial = bra.search(rows, 'scanpy')
    assert partial['status'] == 'partial_access' and len(partial['blocked_paths']) == 1
    original = Path.read_bytes
    def denied(path):
        if path == file:
            raise PermissionError('fixture access denied')
        return original(path)
    monkeypatch.setattr(Path, 'read_bytes', denied)
    result = bra.search(rows[:1], 'scanpy')
    assert result['status'] == 'access_blocked'
    assert result['matches'][0]['access_error'] == 'PermissionError'


def test_search_cli_gap_and_empty_query(tmp_path):
    def cli(term):
        return subprocess.run([sys.executable, str(TOOLS / 'bra.py'), 'search', term],
                              cwd=tmp_path, capture_output=True, text=True)
    result = cli('bra-no-such-skill-fixture-84923')
    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert payload['status'] == 'no_matches' and payload['matches'] == []
    empty = cli('   ')
    assert empty.returncode == 2 and 'must not be empty' in empty.stderr


# Phase-one planning only: JSON/text fixtures, no scientific jobs or benchmark runner.
def test_context_roundtrip_drift_and_conflict(tmp_path):
    from bra_context import context
    (tmp_path / 'bra').mkdir()
    q = tmp_path / 'bra/question.json'
    q.write_text(json.dumps({'comparison': 'A vs B'}))
    first = context(tmp_path, save=True)
    assert first['facts']['question.comparison']['value'] == 'A vs B'
    assert first['missing_records'] and not first['conflicts']
    patch = {'observations': {'question.comparison': {'value': 'A vs C', 'status': 'declared', 'source': 'author note'}}}
    second = context(tmp_path, patch, save=True)
    assert len(second['conflicts']) == 1
    assert json.loads(q.read_text()) == {'comparison': 'A vs B'}
    assert context(tmp_path)['observations'] == patch['observations']
    q.write_text(json.dumps({'comparison': 'A vs C'}))
    changed = context(tmp_path)
    assert changed['changed_sources'] == ['bra/question.json']
    assert not changed['conflicts']
    assert json.loads((tmp_path / 'bra/experiment.json').read_text())['facts']['question.comparison']['value'] == 'A vs B'
    patch['observations']['question.comparison']['value'] = 'A vs D'
    saved = context(tmp_path, patch, save=True)
    assert saved['observation_history'][0]['previous']['value'] == 'A vs C'


def test_context_preserves_identity_and_rejects_bad_update(tmp_path):
    from bra_context import context
    (tmp_path / 'bra').mkdir()
    samples = [{'study': 'one', 'patient_id': '1', 'sample_id': 'x'},
               {'study': 'two', 'patient_id': '1', 'sample_id': 'y'}]
    (tmp_path / 'bra/intake.json').write_text(json.dumps({'samples': samples}))
    assert context(tmp_path)['sample_hierarchy'] == samples
    assert not (tmp_path / 'bra/experiment.json').exists()
    with pytest.raises(ValueError):
        context(tmp_path, {'observations': {'tissue': {'value': 'lung'}}}, save=True)
    assert not (tmp_path / 'bra/experiment.json').exists()
    (tmp_path / 'bra/question.json').write_text('invalid json')
    with pytest.raises(ValueError):
        context(tmp_path, save=True)


def test_ranked_search_full_text_synonyms_and_boundaries(tmp_path, monkeypatch):
    import bra
    monkeypatch.delenv('BRA_KDENSE_ROOT', raising=False)
    def row(name, description, text):
        folder = tmp_path / name
        folder.mkdir()
        md = folder / 'SKILL.md'
        md.write_text(text)
        return dict(pack='K-Dense', name=name, description=description, category='-', path=str(md))
    rows = [row('pydeseq2', 'Count-model toolkit', 'Fit biological contrasts.'),
            row('hidden-workflow', 'An unrelated title', 'Calculate mitochondrial quality metrics.'),
            row('scprinter', 'ATAC footprints', 'scprinter')]
    result = bra.search(rows, 'differential gene expression')
    assert result['matches'][0]['name'] == 'pydeseq2'
    assert result['retrieval']['expanded_terms']
    assert result['gap'] is None
    partial = bra.search(rows, 'unknownXYZ differential gene expression')
    assert partial['status'] == 'partial_coverage' and partial['gap'] == 'unresolved_coverage'
    assert partial['matches'][0]['unmatched_terms'] == ['unknownxyz']
    full = bra.search(rows, 'mitochondrial quality')
    assert full['matches'][0]['name'] == 'hidden-workflow'
    assert any(r['field'] == 'SKILL.md' for r in full['matches'][0]['match_reasons'])
    assert bra.search(rows, 'scprint')['status'] == 'no_matches'
    assert bra.search(rows, 'scprinter')['matches'][0]['name'] == 'scprinter'


def test_ranked_search_deep_and_result_limit(tmp_path, monkeypatch):
    import bra
    monkeypatch.delenv('BRA_KDENSE_ROOT', raising=False)
    folder = tmp_path / 'references'
    folder.mkdir()
    (tmp_path / 'SKILL.md').write_text('A general method')
    (folder / 'advanced.md').write_text('zebrafish xenograft deconvolution')
    row = dict(pack='K-Dense', name='fixture', description='General method', category='-', path=str(tmp_path / 'SKILL.md'))
    assert bra.search([row], 'xenograft')['status'] == 'no_matches'
    assert bra.search([row], 'xenograft', deep=True)['total_matches'] == 1
    result = bra.search([row, dict(row, name='fixture2')], 'general', limit=1)
    assert result['total_matches'] == 2 and len(result['matches']) == 1
    with pytest.raises(ValueError):
        bra.search([row], 'general', limit=0)


def _planning_input(tmp_path, counts='integer', donors=2):
    (tmp_path / 'bra').mkdir(exist_ok=True)
    facts = {'count_provenance': {'value': counts, 'status': 'observed', 'how': 'fixture header'},
             'donor_key': {'value': 'patient', 'status': 'declared', 'how': 'fixture metadata'},
             'cells_per_donor': {'value': {'n_donors': donors}, 'status': 'observed', 'how': 'fixture metadata'}}
    inp = {'path': 'data/example.h5ad', 'format': 'h5ad', 'facts': facts}
    (tmp_path / 'bra/inspection.json').write_text(json.dumps({'inputs': [inp]}))
    (tmp_path / 'bra/question.json').write_text(json.dumps({'question_type': 'differential_expression'}))
    return inp


def test_eligibility_separates_bra_cutoff_from_published_requirements(tmp_path):
    from bra_eligibility import eligibility
    from bra_context import context
    _planning_input(tmp_path)
    module = G.load_catalog()['pseudobulk_deseq2_edger']
    context(tmp_path, {'observations': {'input.data/example.h5ad.cell_type_labels': {
        'value': 'cell_type', 'status': 'declared', 'source': 'metadata column'}}}, save=True)
    result = eligibility(tmp_path, module)
    cutoff = next(c for c in result['criteria'] if '>=3' in c['contract'])
    assert cutoff['basis'] == 'bra_policy' and cutoff['action'] == 'review'
    assert 'universal' in cutoff['standard'] and cutoff['sources']
    assert result['status'] == 'review_needed' and result['advisory_only']
    assert result['existing_execution_check']['status'] == 'blocked'
    assert not (tmp_path / 'bra/approvals').exists()


def test_eligibility_unknown_and_multiple_inputs_are_not_passes(tmp_path):
    from bra_eligibility import eligibility
    inp = _planning_input(tmp_path)
    path = tmp_path / 'bra/inspection.json'
    path.write_text(json.dumps({'inputs': [inp, dict(inp, path='other.h5ad')]}))
    module = G.load_catalog()['pseudobulk_deseq2_edger']
    result = eligibility(tmp_path, module)
    assert result['status'] == 'needs_information' and result['input'] is None
    assert 'Which recorded input' in result['questions'][0]
    selected = eligibility(tmp_path, module, 'other.h5ad')
    assert selected['input'] == 'other.h5ad'
    with pytest.raises(ValueError):
        eligibility(tmp_path, module, 'missing.h5ad')
    unknown = eligibility(tmp_path, dict(module, id='unreviewed', input_contract=['novel_assay']), 'other.h5ad')
    assert unknown['status'] == 'review_needed'
    assert unknown['criteria'][0]['basis'] == 'unreviewed_module_contract'
    assert unknown['criteria'][0]['sources'] == []


def test_eligibility_fractional_counts_require_provenance_not_blanket_rejection(tmp_path):
    from bra_eligibility import eligibility
    _planning_input(tmp_path, counts='non_integer')
    result = eligibility(tmp_path, G.load_catalog()['pseudobulk_deseq2_edger'])
    counts = next(c for c in result['criteria'] if c['contract'] == 'raw_counts')
    assert counts['action'] == 'clarify'
    assert 'import options' in counts['reason']
    assert result['status'] == 'needs_information'


def test_context_and_eligibility_cli_only_write_when_requested(tmp_path):
    def cli(*args):
        return subprocess.run([sys.executable, str(TOOLS / 'bra.py'), *args], capture_output=True, text=True)
    read = cli('context', '--root', str(tmp_path))
    assert read.returncode == 0 and not json.loads(read.stdout)['saved']
    assert not (tmp_path / 'bra').exists()
    write = cli('context', '--root', str(tmp_path), '--sync')
    assert write.returncode == 0 and (tmp_path / 'bra/experiment.json').is_file()
    check = cli('eligibility', 'pseudobulk_deseq2_edger', '--root', str(tmp_path))
    assert check.returncode == 0 and json.loads(check.stdout)['status'] == 'needs_information'
    assert cli('eligibility', '../unknown', '--root', str(tmp_path)).returncode == 2


def test_context_failed_refresh_preserves_saved_snapshot(tmp_path):
    from bra_context import context
    context(tmp_path, save=True)
    snapshot = tmp_path / 'bra/experiment.json'
    before = snapshot.read_bytes()
    (tmp_path / 'bra/intake.json').write_text('{broken')
    with pytest.raises(ValueError):
        context(tmp_path, save=True)
    assert snapshot.read_bytes() == before


def test_eligibility_method_cli_and_sourced_labels(tmp_path):
    from bra_context import context
    _planning_input(tmp_path, donors=4)
    context(tmp_path, {'observations': {'input.data/example.h5ad.cell_type_labels': {
        'value': 'cell_type', 'status': 'declared', 'source': 'sample metadata annotation column'}}}, save=True)
    r = subprocess.run([sys.executable, str(TOOLS / 'bra.py'), 'method', 'pseudobulk_deseq2_edger',
                        '--root', str(tmp_path)], capture_output=True, text=True)
    assert r.returncode == 0
    result = json.loads(r.stdout)['eligibility']
    assert result['status'] == 'eligible_for_review' and result['advisory_only']
    labels = next(c for c in result['criteria'] if c['contract'] == 'cell_type_labels')
    assert labels['state'] == 'declared' and 'not independently verified' in labels['reason']
    assert result['existing_execution_check']['not_checked'] == ['cell_type_labels']


def test_ranked_search_reports_deep_truncation(tmp_path, monkeypatch):
    import bra
    monkeypatch.delenv('BRA_KDENSE_ROOT', raising=False)
    (tmp_path / 'SKILL.md').write_text('General method')
    refs = tmp_path / 'references'
    refs.mkdir()
    (refs / 'large.md').write_text('x' * 200_001)
    row = dict(pack='K-Dense', name='fixture', description='General method', category='-', path=str(tmp_path / 'SKILL.md'))
    result = bra.search([row], 'general', deep=True)
    assert result['retrieval']['truncated_paths'] == [str(refs / 'large.md')]


def test_planning_standards_and_manifests_are_consistent():
    standards = json.loads((PLUGIN / 'skills/references/eligibility-standards.json').read_text())
    allowed = {'published_method_requirement', 'workflow_requirement', 'published_recommendation', 'bra_policy'}
    for key, criterion in standards['criteria'].items():
        mid, contract = key.split(':', 1)
        assert contract in G.load_catalog()[mid]['input_contract']
        assert criterion['basis'] in allowed
        assert criterion['sources'] and criterion['source_scope'] and criterion['bra_addition']
        assert criterion['stop_adding_checks_when']
    version = json.loads((PLUGIN / '.claude-plugin/plugin.json').read_text())['version']
    assert json.loads((PLUGIN / '.codex-plugin/plugin.json').read_text())['version'] == version
    marketplace = json.loads((PLUGIN.parent / '.claude-plugin/marketplace.json').read_text())
    assert marketplace['plugins'][0]['version'] == marketplace['metadata']['version'] == version


# Research operations tests are authored for a later authorized software-test run.
# They use text fixtures/mocks, never a scientific pipeline or real study data.
def _operations_project(tmp_path):
    (tmp_path / 'bra').mkdir()
    (tmp_path / 'bra/project.json').write_text(json.dumps({'name': 'fixture'}))
    (tmp_path / 'bra/design.json').write_text('{}')
    (tmp_path / 'bra/question.json').write_text('{}')
    return tmp_path


def _bound_operations_workflow(root):
    from bra_workflow import plan
    from bra_records import save, digest
    workflow = plan(root, 'bulk_de')
    workflow['nodes'] = workflow['nodes'][:1]
    (root / 'scripts').mkdir()
    (root / 'scripts/fixture.py').write_text('# placeholder; never execute in these tests\n')
    (root / 'data').mkdir()
    (root / 'data/input.txt').write_text('fixture data')
    (root / 'environment.lock').write_text('fixture-only environment')
    workflow['nodes'][0].update(script='scripts/fixture.py', inputs=['data/input.txt'],
                                outputs=['Reports/result.json'], environment_lock='environment.lock')
    save(root / 'bra/workflow.json', workflow)
    save(root / 'bra/design.json', {'automation': {'workflow_sha256': digest(workflow), 'max_wall_seconds': 30}})
    return workflow


def test_discovery_brief_and_workflow_boundaries(tmp_path):
    from bra_operations import brief
    from bra_records import save
    from bra_workflow import plan, status
    root = _operations_project(tmp_path)
    save(root / 'bra/question.json', {'question_type': 'cell_state_discovery'})
    (root / 'bra/evidence.json').write_text('unreadable prior labels')
    assert brief(root)['mode'] == 'blind'
    assert 'memory' not in brief(root, blind=True)
    spec = plan(root, 'single_cell_core')
    nodes = {n['id']: n for n in spec['nodes']}
    nodes['qc']['references'] = ['bra/evidence.json']
    nodes['annotation']['inputs'] = ['results/something_else']
    save(root / 'bra/workflow.json', spec)
    actions = [g['action'] for g in status(root)['gaps']]
    assert any('Defer reference' in a for a in actions)
    assert any('frozen.json' in a for a in actions)
    nodes['qc']['references'] = []
    nodes['discovery']['outputs'] = ['results/discovery/demo/frozen.json']
    nodes['annotation'].update(inputs=nodes['discovery']['outputs'], references=['pin.json'])
    save(root / 'bra/workflow.json', spec)
    assert not any('frozen.json' in g['action'] for g in status(root)['gaps'])


def test_edited_pin_and_comparator_do_not_inherit_matches(tmp_path):
    from bra_memory import graph
    from bra_taxonomy import DEFAULT, EDITION, lookup
    from bra_records import save
    root = _operations_project(tmp_path)
    assert graph(root, DEFAULT, 'pre-TB secretory')['gaps']
    pin = root / 'edited.json'
    save(pin, {'version': EDITION, 'lineages': {'L': {'states': {'new': {}}}}})
    assert lookup('new', pin, root=root)['status'] == 'unavailable'
    assert not graph(root, pin)['nodes']


def test_discovery_excluded_from_independent_suite(tmp_path):
    from bra_benchmark import run_stage
    from bra_records import save
    from bra_validation import plan
    from bra_discovery import freeze
    root, spec, _ = _independent_documents(tmp_path)
    assert set(plan(root)['required_case_fields']) == set(spec['cases'][0])
    freeze(root, 'demo', {'features_used': ['X'], 'studies': ['STUDY-HOLDOUT-0'],
                          'items': [{'id': 'P', 'kind': 'population', 'markers': {}}]}, source_ids=['local'])
    save(root / 'public.json', spec)
    with pytest.raises(ValueError, match='overlaps project discovery'):
        run_stage(root, 'demo', 'freeze', root / 'public.json')


def test_maintenance_alert_reaches_claim_and_taxonomy(tmp_path):
    from bra_maintenance import record, plan
    from bra_taxonomy import DEFAULT, EDITION, lookup
    from bra_taxonomy_review import SPP1
    from bra_evidence import merge, review
    root = _operations_project(tmp_path)
    merge(root, {'sources': [{'id': 'study', 'citation': 'fixture', 'pmid': '42'}],
                 'claims': [{'id': 'c', 'observation': 'fixture', 'support': ['study'],
                             'taxonomy_id': SPP1, 'taxonomy_version': EDITION}]})
    notice = {'source': 'notice', 'affected_pmid': '42', 'classification': 'uncertain',
              'observed_on': '2026-01-01', 'finding': 'fixture', 'affected_methods': ['annotation']}
    record(root, {'updates': [notice]})
    assert any(g['field'] == 'source_alert' for g in review(root)['claims'][0]['review_points'])
    assert lookup(SPP1, DEFAULT, root=root)['stopping_rule']['action'] == 'qualify_claim'
    alert = plan(root)['open_alerts'][0]
    record(root, {'updates': [dict(notice, classification='unchanged')]})
    assert plan(root)['open_alerts']
    record(root, {'updates': [dict(notice, classification='unchanged', resolves=alert['alert_id'])]})
    assert not plan(root)['open_alerts']


def test_context_only_genes_cannot_nominate_a_state():
    from bra_discovery import contrast
    state = {'genes': ['X', 'Y', 'Z'], 'marker_evidence': {'C': ['X']}}
    item = {'kind': 'population', 'markers': {'X': {}, 'Y': {}, 'Z': {}}}
    catalog = {'lineages': {'L': {'states': {'broad': state}}}}
    assert contrast(item, catalog, None, None, {})[0][0]['status'] == 'context_only'


def test_discovery_recipe_and_s6(tmp_path):
    from bra_workflow import plan
    root = _operations_project(tmp_path)
    nodes = {n['id']: n for n in plan(root, 'single_cell_core')['nodes']}
    assert nodes['annotation']['depends_on'] == ['discovery']
    code = "import bra_independent\nlineage = 'myeloid state'\n"
    assert 'S6' not in lint_codes(tmp_path, code)[1]
    for mixed in ('import cell_taxonomy', 'import bra_s6', 'import bra_malignancy', 'bra_discovery.reconcile(root, run)'):
        assert 'S6' in lint_codes(tmp_path, code + mixed)[1]


def test_discovery_freeze_before_mapping_and_preserve_local_ids(tmp_path):
    from bra_discovery import freeze, reconcile, status
    from bra_records import save
    root = _operations_project(tmp_path)
    catalog = root / 'catalog.json'
    state = {'genes': ['A', 'B', 'C'], 'specific_genes': ['A', 'C'], 'anti_genes': ['D']}
    save(catalog, {'version': 'fixture', 'lineages': {'L': {'states': {'s1': state, 's2': state}}},
                   'programmes': {'activity': {'genes': ['A', 'B', 'C']}}})
    with pytest.raises(ValueError):
        reconcile(root, 'first', catalog=catalog)
    markers = {'A': {'by_study': {'s': 1, 't': -1}}, 'B': {}, 'C': {}, 'D': {}}
    findings = {'features_used': ['A', 'B'], 'studies': ['s', 't'],
                'items': [{'id': 'P1', 'kind': 'population', 'markers': markers},
                          {'id': 'F1', 'kind': 'programme', 'markers': {'A': {}, 'B': {}, 'C': {}}}]}
    freeze(root, 'first', findings, source_ids=['x'], blinded=True)
    with pytest.raises(ValueError):
        freeze(root, 'first', findings, source_ids=['y'], blinded=True)
    result = reconcile(root, 'first', catalog=catalog)
    population, programme = result['records']
    assert population['local_id'] == 'P1' and population['assigned_reference'] is None
    assert population['status'] == 'multiple_candidates'
    assert population['project_markers']['A']['project_pattern'] == 'discordant'
    assert programme['reference_comparisons'][0]['id'] == 'activity'
    assert status(root)['runs'][0]['reviews'][0]['proposals'] == []


def test_discovery_extension_requires_separate_evidence(tmp_path):
    from bra_discovery import freeze, reconcile
    from bra_records import save
    root = _operations_project(tmp_path)
    catalog = root / 'catalog.json'
    save(catalog, {'version': 'fixture', 'symbol_aliases': {'oldA': 'A'},
                   'lineages': {'L': {'states': {'s': {'genes': ['X', 'Y', 'Z']}}}}})
    findings = {'features_used': ['A'], 'studies': ['train'],
                'items': [{'id': 'P', 'kind': 'population', 'markers': {'A': {}, 'B': {}, 'C': {}}}]}
    sha = freeze(root, 'first', findings, source_ids=['train:1'], blinded=True)
    assert not reconcile(root, 'first', catalog=catalog)['proposals']
    proof = {'local_id': 'P', 'frozen_sha256': sha, 'result_id': 'check', 'studies': ['held'],
             'origins': ['held:1'], 'assignment_features': ['D'], 'test_features': ['A', 'B', 'C'],
             'reference_assigned': False, 'artifact_review': 'clear', 'outcome': 'supports'}
    save(root / 'Reports/OMICS_RESULTS_REGISTRY.json', {'results': {'check': {'current': {'id': 'check'}}}})
    for field, value in [('origins', ['train:1']), ('studies', ['Train']), ('assignment_features', ['oldA']),
                         ('test_features', ['A']),
                         ('reference_assigned', True), ('result_id', 'missing'), ('outcome', 'contradicts')]:
        row = dict(proof, **{field: value})
        assert not reconcile(root, 'first', catalog=catalog, review=field, validation=[row])['proposals']
    result = reconcile(root, 'first', catalog=catalog, review='separate', validation=[proof])
    assert result['proposals'] == ['P']
    assert result['records'][0]['assigned_reference'] is None


def test_operations_workflow_plan_is_read_only_and_never_replaces_bindings(tmp_path):
    from bra_workflow import plan, status
    root = _operations_project(tmp_path)
    draft = plan(root, 'bulk_de')
    assert draft['maturity'] == 'unvalidated' and not (root / 'bra/workflow.json').exists()
    plan(root, 'bulk_de', True)
    assert status(root)['status'] == 'needs_bindings'
    with pytest.raises(ValueError):
        plan(root, 'bulk_de', True)


def test_operations_preview_cannot_execute_or_claim_resource_isolation(tmp_path, monkeypatch):
    from bra_automation import run, preview
    from bra_records import load, save
    root = _operations_project(tmp_path)
    _bound_operations_workflow(root)
    def forbidden(*args, **kwargs):
        raise AssertionError('Preview must never launch a process')
    monkeypatch.setattr(subprocess, 'Popen', forbidden)
    result = run(root)
    assert not result['execution'] and result['status'] == 'prepared_not_authorized'
    doc = load(root / 'bra/design.json')
    doc['automation']['max_cost'] = 1
    save(root / 'bra/design.json', doc)
    assert preview(root)['status'] == 'needs_preparation'


def test_operations_workflow_rejects_cycles_and_input_overwrite(tmp_path):
    from bra_workflow import validate, status
    from bra_records import save
    root = _operations_project(tmp_path)
    with pytest.raises(ValueError):
        validate({'schema': 1, 'nodes': [{'id': 'a', 'depends_on': ['a']}]})
    workflow = _bound_operations_workflow(root)
    workflow['nodes'][0]['outputs'] = ['data/input.txt']
    save(root / 'bra/workflow.json', workflow)
    assert any(g['field'] == 'outputs' for g in status(root)['gaps'])


def test_operations_fingerprint_changes_with_inputs_parameters_and_design(tmp_path):
    from bra_provenance import node_fingerprint
    from bra_records import save
    root = _operations_project(tmp_path)
    workflow = _bound_operations_workflow(root)
    first = node_fingerprint(root, workflow['nodes'][0], workflow)[0]
    (root / 'data/input.txt').write_text('different bytes')
    second = node_fingerprint(root, workflow['nodes'][0], workflow)[0]
    assert first != second
    workflow['nodes'][0]['argv'] = ['--comparison', 'B']
    third = node_fingerprint(root, workflow['nodes'][0], workflow)[0]
    assert third != second
    save(root / 'bra/question.json', {'question': 'different question'})
    assert node_fingerprint(root, workflow['nodes'][0], workflow)[0] != third


def test_operations_execution_requires_existing_approval(tmp_path, monkeypatch):
    from bra_automation import run
    root = _operations_project(tmp_path)
    _bound_operations_workflow(root)
    monkeypatch.setattr(G, 'check_status', lambda root: type('Findings', (), {'hard': ['unapproved design']})())
    def forbidden(*args, **kwargs):
        raise AssertionError('Unapproved workflow must not execute')
    monkeypatch.setattr(subprocess, 'Popen', forbidden)
    with pytest.raises(ValueError, match='Existing project gates'):
        run(root, execute=True)


def test_operations_recovery_refuses_unknown_running_attempt(tmp_path, monkeypatch):
    from bra_automation import run
    from bra_records import save
    root = _operations_project(tmp_path)
    _bound_operations_workflow(root)
    monkeypatch.setattr(G, 'check_status', lambda root: type('Findings', (), {'hard': []})())
    save(root / 'bra/automation-state.json', {'completed': {}, 'attempts': [{'status': 'running'}]})
    with pytest.raises(ValueError, match='no terminal record'):
        run(root, execute=True)


def test_operations_evidence_retains_contradictions_and_shared_cohorts(tmp_path):
    from bra_evidence import merge
    root = _operations_project(tmp_path)
    result = merge(root, {'sources': [
        {'id': 'a', 'citation': 'fixture study A', 'evidence_type': 'observational', 'cohort_ids': ['study:1']},
        {'id': 'b', 'citation': 'fixture study B', 'evidence_type': 'computational', 'cohort_ids': ['study:1']}],
        'claims': [{'id': 'c', 'observation': 'fixture observation', 'support': ['a', 'b'],
                    'contradictions': ['b'], 'ceiling': 'association'}]})
    claim = result['claims'][0]
    assert claim['contradictions'][0]['id'] == 'b'
    assert any(p['field'] == 'independence' for p in claim['review_points'])
    assert not result['automatic_claim_promotion'] and claim['confidence'] == 'unknown'
    with pytest.raises(ValueError):
        merge(root, {'claims': [{'id': 'c2', 'observation': 'unlinked', 'support': ['missing']}]})
    original = (root / 'bra/evidence.json').read_text()
    with pytest.raises(ValueError, match='Source context'):
        merge(root, {'sources': [{'id': 'a', 'context': 'human'}]})
    with pytest.raises(ValueError, match='uncertainties'):
        merge(root, {'claims': [{'id': 'c', 'uncertainties': 'unknown'}]})
    assert (root / 'bra/evidence.json').read_text() == original


def test_operations_robustness_is_targeted_and_optional(tmp_path):
    from bra_evidence import merge
    from bra_robustness import plan
    root = _operations_project(tmp_path)
    merge(root, {'claims': [{'id': 'c', 'observation': 'fixture', 'uncertainties': [
        {'kind': 'patient_influence', 'reason': 'possible outlier'},
        {'kind': 'annotation_uncertainty', 'reason': 'ambiguous labels', 'decision_changed': 'retain association or qualify it'}]}]})
    result = plan(root)
    checks = result['claims'][0]['checks']
    assert checks[0]['selected'] is False and checks[1]['selected'] is True
    assert all(c['basis'] == 'BRA_optional_sensitivity_suggestion' for c in checks)
    assert not result['execution'] and not (root / 'bra/robustness-plan.json').exists()


def test_operations_provenance_tracks_claim_impact_without_reading_data(tmp_path):
    from bra_records import save
    from bra_provenance import impact
    root = _operations_project(tmp_path)
    save(root / 'bra/runs/fixture.json', {'id': 'fixture', 'script': 'scripts/a.py', 'exit_status': 0,
        'inputs': [{'path': 'data/raw.txt', 'sha256': 'old'}], 'outputs': [{'path': 'Reports/a.json', 'sha256': 'result'}]})
    save(root / 'Reports/OMICS_RESULTS_REGISTRY.json', {'results': {'effect': {'current': {'source_file': 'Reports/a.json', 'script': 'scripts/a.py'}}}})
    save(root / 'bra/evidence.json', {'sources': [], 'claims': [{'id': 'headline', 'result_ids': ['effect']}]})
    result = impact(root, ['data/raw.txt'])
    assert result['claims_to_reconsider'] == ['claim:headline']
    assert not result['automatic_deletion']


# Synthetic protocol fixtures only. Never run a scientific workflow from these tests.
def _independent_documents(tmp_path):
    from bra_benchmark import PROTOCOL
    root = _operations_project(tmp_path)
    systems = {k: {'operator': 'runner', 'host': 'fixture', 'model': 'fixture',
                   'version': k, 'config_sha256': hashlib.sha256(k.encode()).hexdigest()}
               for k in ('reference', 'candidate')}
    spec = {'protocol': PROTOCOL, 'scope': 'synthetic', 'rubric': 'fixture codes', 'baseline': 'reference',
            'systems': systems, 'curator': 'curator', 'development_groups': ['development'],
            'thresholds': [0, 0.8, 1], 'cases': [], 'key_sha256': {}}
    predictions = []
    for split in ('calibration', 'holdout'):
        gold = {'split': split, 'reviewer': 'reviewer', 'nonce': '0' * 32, 'answers': []}
        for index, expected in enumerate(('A', 'ABSTAIN', 'B')):
            key = f'{split}-{index}'
            spec['cases'].append({'id': key, 'family': key, 'study': 'study-' + key,
                                  'source_sha256': hashlib.sha256(key.encode()).hexdigest(),
                                  'cohorts': ['origin-' + key], 'dimension': 'state', 'split': split})
            gold['answers'].append({'case_id': key, 'accepted': [expected], 'critical': ['X']})
            for system in systems:
                predictions.append({'case_id': key, 'system': system, 'answer': 'X' if not index else expected,
                                    'confidence': (0.2, 0.7, 0.9)[index]})
        path = root / (split + '.json')
        path.write_text(json.dumps(gold))
        spec['key_sha256'][split] = hashlib.sha256(path.read_bytes()).hexdigest()
    return root, spec, predictions


def test_release_runner_preview_and_failure(tmp_path, capsys, monkeypatch):
    import release_check as rc
    def forbidden(*args, **kwargs):
        pytest.fail('Preview must not launch commands')
    monkeypatch.setattr(rc.subprocess, 'run', forbidden)
    report = tmp_path / 'report.json'
    assert rc.main(['--report', str(report)]) == 0
    assert not json.loads(capsys.readouterr().out)['execution'] and not report.exists()
    monkeypatch.setattr(rc, 'run_child', lambda cmd: {'ok': True})
    monkeypatch.setattr(rc, 'routing', lambda: {'ok': True})
    monkeypatch.setattr(rc, 'discovery', lambda: {'ok': True})
    monkeypatch.setattr(rc, 'tests', lambda: {'ok': False})
    assert rc.main(['--execute', '--report', str(report)]) == 1
    assert not json.loads(report.read_text())['ok']
    with pytest.raises(SystemExit):
        rc.main(['--execute', '--report', str(report)])


def test_pan_lineage_factorial_controls(tmp_path):
    """Public mechanical controls. Every arm gets the same deliberately wrong family."""
    from bra_benchmark import PROTOCOL, run_stage
    from bra_readiness import SYSTEMS, TASKS, blueprint
    from bra_pan_lineage import COMPARTMENTS
    from bra_records import digest, save
    root = _operations_project(tmp_path)
    profile = blueprint()['manifest_extension']
    profile.update(max_interval_width=.2, excluded=dict(atlases=['atlas'], development=['dev'],
                                                        production=['project'], exposed=[]))
    spec = dict(protocol=PROTOCOL, scope='public synthetic control', rubric='mechanics only',
                systems={s: dict(version='fixture', operator='runner', model='dummy',
                                 host='local', config_sha256=digest(s)) for s in SYSTEMS},
                baseline='general', curator='fixture', thresholds=[0, .5, 1],
                development_groups=['dev'], cases=[], key_sha256={}, readiness=profile)
    predictions = []
    for split in ('calibration', 'holdout'):
        answers = []
        def add(task, dimension, code, site, cancer, expected, wrong=False):
            key = f'{split}-{len(answers)}'
            profile['case_tasks'][key] = task
            spec['cases'].append(dict(id=key, study=key, cohorts=[key], family=key, source_sha256=digest(key),
                                      dimension=dimension, split=split, lineage=code, tissue=site,
                                      primary_cancer=cancer, setting='metastatic'))
            answers.append(dict(case_id=key, accepted=[expected], critical=['ERROR']))
            for system in SYSTEMS:
                predictions.append(dict(case_id=key, system=system, answer='ERROR' if wrong else expected,
                                        confidence=.1 if wrong else .9))
        for task, dimension, *_ in TASKS:
            grid = task in ('tme_parent', 'tme_shared', 'tme_conflict')
            for code in COMPARTMENTS if grid else ['MAL']:
                for site in ('site1', 'site2') if grid else ['site1']:
                    for cancer in ('origin1', 'origin2') if grid else ['origin1']:
                        add(task, dimension, code, site, cancer, 'ABSTAIN' if task == 'tme_unknown' else 'OK',
                            task == 'tme_conflict' and (code, site, cancer) == ('MAL', 'site1', 'origin2'))
        gold = root / (split + '.json')
        save(gold, dict(split=split, reviewer='adjudicator', nonce=digest(split), answers=answers))
        spec['key_sha256'][split] = hashlib.sha256(gold.read_bytes()).hexdigest()
    save(root / 'spec.json', spec)
    frozen = run_stage(root, 'factorial', 'freeze', root / 'spec.json')
    assert frozen['readiness_coverage']['status'] == 'declared_only'
    save(root / 'predictions.json', dict(freeze_sha256=frozen['commitments']['freeze'], predictions=predictions))
    run_stage(root, 'factorial', 'seal', root / 'predictions.json')
    run_stage(root, 'factorial', 'calibrate', root / 'calibration.json')
    result = run_stage(root, 'factorial', 'evaluate', root / 'holdout.json')['report']['readiness']
    assert result['metastatic_tme']['status'] == 'critical_review'
    assert result['operator_metrics']['status'] == 'incomplete'
    assert all(v['critical_families'] == 1 for v in result['systems'].values())
    pan = result['pan_lineage']
    assert not any(pan['unassessed_metastatic_axes_by_compartment'].values())
    assert not pan['unassessed_compartments']
    assert pan['within_lineage']['MAL']['state']['systems']['full']['critical_families'] == 1
    assert pan['within_lineage']['MYL']['state']['systems']['full']['critical_families'] == 0
    assert result['critical_family_reduction_vs_general'] == 0


def test_pan_lineage_readiness():
    from bra_pan_lineage import assess, COMPARTMENTS
    from bra_readiness import SYSTEMS
    from bra_taxonomy import FILES
    assert set(COMPARTMENTS) == set(FILES) | {'MAL', 'OTH'}
    cases = []
    tasks = {}

    def add(key, lineage, tissue='liver', cancer='A', setting='metastatic',
            task='tme_conflict', split='holdout', family=None):
        cases.append(dict(id=key, lineage=lineage, tissue=tissue, primary_cancer=cancer,
                          setting=setting, dimension='state', split=split, family=family or key))
        tasks[key] = task

    spec = {'cases': cases, 'systems': SYSTEMS,
            'readiness': {'case_tasks': tasks, 'max_interval_width': .1}}
    add('a', 'MAL')
    add('repeat', 'Malignant cells', family='a')
    add('different', 'MYL', tissue='lung', cancer='B')
    add('primary', 'TCL', setting='primary')
    add('cal', 'DEN', split='calibration')
    add('unknown', 'unsupported')
    add('no_site', 'HOS', tissue='unknown')
    add('other_task', 'MAL', cancer='C', task='tme_partial')
    first = assess(spec)
    assert len(first['unassessed_axes']) == 3
    assert 'DEN' in first['unassessed_compartments'] and 'OTH' in first['unassessed_compartments']
    assert {c['id'] for c in first['incomplete_context']} == {'unknown', 'no_site'}
    add('lineage', 'Host parenchyma')
    add('organ', 'MAL', tissue='lung')
    add('cancer', 'MAL', cancer='B')
    add('bad_target', 'MYL', task='tme_plasticity')
    rows = [dict(c, system=s, correct=c['id'] != 'repeat', critical=c['id'] == 'repeat')
            for s in SYSTEMS for c in cases if c['split'] == 'holdout']
    result = assess(spec, rows)
    assert not result['unassessed_axes'] and not result['unassessed_metastatic_axes']
    assert not result['unassessed_metastatic_axes_by_compartment']['MAL']
    assert 'cancer' in result['unassessed_metastatic_axes_by_compartment']['HOS']
    assert result['within_lineage']['MAL']['state']['families'] == 4
    assert result['within_lineage']['MAL']['identity']['status'] == 'unassessed'
    assert 'critical' in result['within_lineage']['MAL']['state']['systems']['full']['flags']
    assert any(r['id'] == 'bad_target' for r in result['incomplete_context'])
    contrast = result['cross_comparisons']['lineage'][0]
    assert contrast['levels']['MAL']['families'] == 1
    assert contrast['pairs'][0]['success_difference_first_minus_second']['full'] == 1
    for case in cases:
        case['setting'] = 'primary'
    assert len(assess(spec)['unassessed_metastatic_axes']) == 3


def test_readiness_contract(tmp_path, monkeypatch, capsys):
    from bra_evidence import merge
    from bra_maintenance import record
    from bra_memory import graph, recall
    from bra_operations import brief
    from bra_taxonomy import DEFAULT, EDITION, lookup
    from bra_taxonomy_review import SPP1
    from bra_workflow import plan as workflow_plan, status as workflow_status
    from bra_benchmark import manifest, run_stage, seal
    from bra_readiness import SYSTEMS, regression_runner
    from bra_records import digest, save
    from bra_validation import plan
    from bra_discovery import freeze
    root, spec, rows = _independent_documents(tmp_path)
    monkeypatch.setattr(subprocess, 'run', lambda *a, **kw: pytest.fail('unexpected launch'))
    assert regression_runner([]) == 0
    preview = json.loads(capsys.readouterr().out)
    assert not preview['execution']
    assert all(callable(globals()[r['test']]) for r in preview['fixtures'])
    profile = plan(root)['readiness']
    assert not (root / 'bra/validation').exists()
    assert {p for t in profile['specification']['challenges'] for p in t['phases']} == set(range(1, 11))
    draft = profile['manifest_extension']
    assert digest(json.loads(json.dumps(profile['specification']))) == draft['spec_sha256']
    spec['systems'] = {k: dict(spec['systems']['candidate'], version=k, config_sha256=digest(k)) for k in SYSTEMS}
    spec.update(baseline='general', readiness=draft)
    draft.update(max_interval_width=.2, case_tasks={c['id']: 'tme_conflict' for c in spec['cases']})
    with pytest.raises(ValueError, match='origins'):
        manifest(spec)
    draft['excluded'].update(development=['dev'], atlases=['atlas'], production=['STUDY-HOLDOUT-0'])
    with pytest.raises(ValueError, match='excluded material'):
        manifest(spec)
    draft['excluded']['production'] = ['real-project']
    for case in spec['cases']:
        case.update(lineage='MAL', setting='metastatic', tissue='lung', primary_cancer='A')
    with pytest.raises(ValueError, match='challenge'):
        manifest(dict(spec, readiness=dict(draft, case_tasks={k: 'gap' for k in draft['case_tasks']})))
    monkeypatch.setenv('BRA_TAXONOMY_CACHE', 'off')
    workflow_plan(root, 'single_cell_core', True)
    assert brief(root)['mode'] == 'blind'
    annotation = workflow_status(root)['incremental']['nodes'][-1]
    assert 'discovery' in annotation['dependencies']
    freeze(root, 'local', {'studies': ['local-study'], 'features_used': ['X'],
                           'items': [{'id': 'P', 'kind': 'population', 'markers': {}}]},
           source_ids=['unrelated'], blinded=True)
    from bra_discovery import reconcile
    comparison = reconcile(root, 'local', catalog=DEFAULT)
    assert comparison['records'][0]['assigned_reference'] is None
    merge(root, {'sources': [{'id': 'ref', 'citation': 'synthetic'}],
                 'claims': [{'id': 'proposal', 'observation': 'unassigned', 'support': ['ref'],
                             'taxonomy_id': SPP1, 'taxonomy_version': EDITION,
                             'discovery_run': 'local', 'local_id': 'P'}]})
    record(root, {'updates': [{'source': 'ref', 'observed_on': '2026-01-01', 'finding': 'fixture',
                               'classification': 'uncertain', 'affected_methods': ['mapping']}]})
    assert 'proposal' in recall(root)['reconsider']
    assert any(e['relation'] == 'observed_in' for e in graph(root, DEFAULT, SPP1)['edges'])
    hit = lookup(SPP1, DEFAULT, root=root)
    assert hit['matches'][0]['confidence']['assignment'] == 'unassessed'
    assert hit['stopping_rule']['action'] == 'qualify_claim'
    path = root / 'manifest.json'
    save(path, spec)
    frozen = run_stage(root, 'dry', 'freeze', path)
    assert frozen['readiness_coverage']['represented'] == 1
    assert 'MAL' not in frozen['readiness_coverage']['pan_lineage']['unassessed_compartments']
    assert 'tme_units' in frozen['readiness_coverage']['missing_tme_tasks']
    log = dict(seconds=1, cost=0, interventions=1, extra_checks=0)
    predictions = [dict(row, system=s, operator_log=log) for s in SYSTEMS for row in rows
                   if row['system'] == 'candidate']
    with pytest.raises(ValueError, match='Operator logs'):
        seal({'predictions': [dict(predictions[0], operator_log=dict(log, seconds=-1))]}, spec)
    save(root / 'sealed.json', {'freeze_sha256': frozen['commitments']['freeze'], 'predictions': predictions})
    run_stage(root, 'dry', 'seal', root / 'sealed.json')
    run_stage(root, 'dry', 'calibrate', root / 'calibration.json')
    report = run_stage(root, 'dry', 'evaluate', root / 'holdout.json')['report']['readiness']
    assert report == run_stage(root, 'dry', 'status')['readiness']
    assert report['systems']['full']['critical_families'] == 1
    assert report['operator_metrics']['totals']['full']['seconds'] == 3
    assert report['metastatic_tme']['status'] == 'critical_review'
    assert 'MYL' in report['pan_lineage']['unassessed_compartments']
    assert len(report['phases']) == 10
    assert 'tme_design' in report['metastatic_tme']['missing']
    assert 'imprecise' in report['full_review_points'][0]['flags']
    assert not report['execution_authorized'] and not report['automatic_adoption']


def test_independent_evaluation_separates_studies_and_operators(tmp_path):
    from bra_benchmark import manifest, seal
    _, spec, predictions = _independent_documents(tmp_path)
    assert manifest(spec) == spec
    with pytest.raises(ValueError):
        manifest(dict(spec, curator='RUNNER'))
    with pytest.raises(ValueError):
        manifest(dict(spec, development_groups=['origin-calibration-0']))
    for field in ('family', 'study', 'cohorts', 'source_sha256'):
        changed = dict(spec['cases'][-1], **{field: spec['cases'][0][field]})
        with pytest.raises(ValueError):
            manifest(dict(spec, cases=spec['cases'][:-1] + [changed]))
    for rows in (predictions[:-1], predictions + predictions[:1],
                 [dict(predictions[0], confidence=True)] + predictions[1:]):
        with pytest.raises(ValueError):
            seal({'predictions': rows}, spec)


def test_independent_stage_order_hashes_and_no_promotion(tmp_path):
    from bra_benchmark import run_stage
    root, spec, rows = _independent_documents(tmp_path)
    def stage(action, source=None):
        return run_stage(root, 'suite', action, source)
    assert stage('status')['next'] == 'freeze'
    assert not (root / 'bra/validation').exists()
    path = root / 'spec.json'
    path.write_text(json.dumps(spec))
    record = stage('freeze', path)
    with pytest.raises(ValueError):
        stage('evaluate', root / 'holdout.json')
    path.write_text(json.dumps({'freeze_sha256': record['commitments']['freeze'], 'predictions': rows}))
    stage('seal', path)
    with pytest.raises(ValueError):
        stage('calibrate', root / 'holdout.json')
    stage('calibrate', root / 'calibration.json')
    result = stage('evaluate', root / 'holdout.json')
    assert result['next'] is None and result['automatic_adoption'] is False
    summary = result['report']['summaries'][0]
    assert summary['critical_error_families'] == 1 and summary['appropriate_abstention'] == 1
    assert summary['paired_vs_baseline']['tied'] == 3
    with pytest.raises(ValueError):
        stage('evaluate', root / 'holdout.json')
    path.write_text(json.dumps(spec))
    with pytest.raises(ValueError):
        run_stage(root, 'second', 'freeze', path)
    frozen = root / 'bra/validation/suite/freeze.json'
    frozen.write_text(frozen.read_text().replace('synthetic', 'changed'))
    with pytest.raises(ValueError):
        stage('status')


def test_calibration_ties_family_weights_and_sparse_fallback():
    from bra_calibration import fit, predict, reliability
    def row(family, score, outcome):
        return {'family': family, 'confidence': score, 'correct': outcome}
    rows = [row('a', 0.1, True)] * 4 + [row('b', 0.8, False)]
    curve = fit(rows)
    assert len(curve['blocks']) == 1
    assert predict(curve, 1) == pytest.approx(0.5)
    assert reliability(rows, 'confidence')['brier'] == pytest.approx((0.81 + 0.64) / 2)
    assert predict(fit(rows[:1]), 0.3) == 0.3
    assert predict(fit([row('a', 0.6, True), row('b', 0.6, False)]), 0.8) == 0.8


def test_operations_validation_does_not_count_repeats_as_independent_families():
    from bra_validation import summarize
    def row(case, passed):
        return {'case_id': case, 'family': 'one', 'dimension': 'routing', 'reviewer': 'fixture-reviewer',
                'host': 'fixture-host', 'model': 'fixture-model', 'version': 'fixture', 'pass': passed,
                'critical_error': False, 'answerable': True, 'appropriate_abstention': False}
    result = summarize({'judgments': [row('a', True), row('b', False)]})
    assert result['summaries'][0]['families'] == 1
    assert result['summaries'][0]['successful_families'] == 0
    assert result['unattended_readiness'] == 'not_established' and not result['execution']
    with pytest.raises(ValueError):
        summarize({'judgments': [row('a', True), row('a', True)]})


def test_scientific_memory_and_versioned_graph(tmp_path, monkeypatch):
    from bra_evidence import merge
    from bra_memory import recall, graph
    from bra_provenance import impact
    from bra_taxonomy import DEFAULT, EDITION, lookup
    from bra_taxonomy_review import SPP1
    root = _operations_project(tmp_path)
    monkeypatch.setenv('BRA_TAXONOMY_CACHE', 'off')
    entry = {'id': 'note', 'kind': 'annotation', 'source': 'paper', 'text': 'Keep broader name',
             'taxonomy_id': SPP1, 'taxonomy_version': EDITION, 'tissue': 'lung', 'status': 'rejected'}
    merge(root, {'sources': [{'id': 'paper', 'citation': 'Fixture', 'pmid': '42'}],
                 'claims': [{'id': 'c', 'observation': 'fixture', 'support': ['paper'],
                             'taxonomy_id': SPP1, 'taxonomy_version': EDITION}], 'memory': [entry]})
    revision = recall(root)['current'][0]['revision']
    merge(root, {'memory': [entry]})
    assert recall(root)['current'][0]['revision'] == revision
    assert lookup(SPP1, DEFAULT, root=root, tissue='lung')['stopping_rule']['action'] == 'preserve_source'
    assert 'project_memory' not in lookup(SPP1, DEFAULT, root=root)['matches'][0]
    assert 'project_memory' not in lookup(SPP1, DEFAULT, root=root, tissue='liver')['matches'][0]
    frozen = dict(entry, frozen=True, supersedes=revision)
    merge(root, {'memory': [frozen]})
    with pytest.raises(ValueError):
        merge(root, {'memory': [dict(entry, supersedes=recall(root)['current'][0]['revision'])]})
    result = graph(root, DEFAULT, SPP1, 'lung')
    assert any(e['from'] == 'memory:note' and e['to'] == 'state:' + SPP1 for e in result['edges'])
    assert impact(root, ['pmid:42'])['claims_to_reconsider'] == ['claim:c']
    assert impact(root, ['taxonomy:' + EDITION + ':' + SPP1])['claims_to_reconsider'] == ['claim:c']


def test_incremental_plan_tracks_file_edges_and_separate_branches(tmp_path):
    from bra_incremental import affected, dependencies, plan
    from bra_records import save
    root = _operations_project(tmp_path)
    workflow = {'nodes': [{'id': 'one', 'outputs': ['results/a']},
                          {'id': 'two', 'inputs': ['results/a'], 'outputs': ['results/b']},
                          {'id': 'other', 'outputs': ['results/c']},
                          {'id': 'three', 'depends_on': ['two']}]}
    assert affected(dependencies(workflow), ['one']) == {'one', 'two', 'three'}
    save(root / 'bra/automation-state.json', {'completed': {'two': {}, 'other': {}},
         'attempts': [{'node': 'one', 'status': 'success', 'seconds': 7}]})
    preview = plan(root, workflow)
    assert not preview['execution'] and not preview['byte_verification']
    assert preview['prior_seconds_for_flagged_steps'] == 7
    assert preview['nodes'][1]['unknown_inputs'] == ['results/a']


def test_literature_queue_retries_only_failed_topics_and_never_adopts(tmp_path):
    import datetime as dt
    from bra_literature import scan, TOPICS
    from bra_maintenance import plan
    root = _operations_project(tmp_path)
    today = dt.date(2026, 12, 15)
    calls = []

    def fake(endpoint, **options):
        calls.append(endpoint)
        if endpoint == 'esearch':
            assert options['term'] in TOPICS.values()
            if len(calls) == 1:
                raise TimeoutError()
            return {'esearchresult': {'count': '1', 'idlist': ['101']}}
        return {'result': {'101': {'uid': '101', 'title': 'Fixture'}}}

    first = scan(root, fake, today)
    assert first['scan_due'] and first['last_complete_scan'] is None
    assert first['awaiting_review'] == 1 and first['failures']
    before = len(calls)
    second = scan(root, fake, today)
    assert len(calls) == before + 2 and not second['scan_due']
    assert second['awaiting_review'] == 1 and not second['automatic_adoption']
    assert plan(root)['last_reviewed_on'] is None
    scan(root, fake, today)
    assert len(calls) == before + 2 and not (root / 'bra/evidence.json').exists()


def test_operations_maintenance_records_candidates_without_adoption(tmp_path):
    from bra_maintenance import record, plan
    root = _operations_project(tmp_path)
    update = {'source': 'fixture source', 'observed_on': '2026-12-15', 'finding': 'candidate change',
              'classification': 'candidate', 'affected_methods': ['fixture']}
    result = record(root, {'updates': [update, update]})
    assert result['recorded_updates'] == 1 and result['adopted_updates'] == 0
    assert plan(root)['last_reviewed_on'] is None


def test_experimental_methods_are_separate_and_never_first_choice():
    shipped = G.load_catalog()
    expected = {'fissure', 'fulcrum', 'meniscus', 'meridian', 'nomos', 'orrery', 'rheon', 'solstice'}
    seen = set()
    for task in G.QUESTION_TYPES:
        results = BS.suggest({'question_type': task}, list(shipped.values()))
        assert not any(shipped[e['id']].get('experimental') for e in results['answers'] + results['extensions'])
        for row in results['experimental']:
            seen.add(row['id'])
            assert not row['first_choice'] and row['role'] == 'benchmark'
            assert row['comparison']['baseline'] and row['comparison']['measure']
            assert row['experimental'] and task in shipped[row['id']]['question_types']
    assert expected <= seen
    for key in expected:
        module = shipped[key]
        assert module['status'] == 'full' and module['code_source']['licence'] == 'MIT'
        assert re.search(r'/blob/[0-9a-f]{40}/README.md$', module['code_source']['url'])
        assert not G.lint_file(PLUGIN / 'modules' / key / 'example.py', {}).hard
        assert not BS.entry(dict(module, evidence_level='peer_reviewed'), 'answer', 'check', '')['first_choice']


def test_experimental_cli_and_plan_validation(tmp_path):
    import build_catalog
    import shutil
    listing = json.loads(subprocess.check_output([sys.executable, str(TOOLS / 'bra.py'), 'experimental']))
    assert listing['mode'] == 'benchmark_only'
    assert all(m['experimental'] for m in listing['methods'])
    card = tmp_path / 'meridian'
    shutil.copytree(PLUGIN / 'modules' / 'meridian', card)
    path = card / 'module.json'
    entry = json.loads(path.read_text())
    for bad in ({'comparison': {}}, {'experimental': False}, {'experimental': 'yes'}):
        path.write_text(json.dumps(dict(entry, **bad)))
        assert build_catalog.validate_module(card, set())[1]


def test_experimental_trajectory_adapters():
    catalog = G.load_catalog()
    results = BS.suggest({'question_type': 'trajectory_fate'}, list(catalog.values()))
    assert {'slingshot', 'tradeseq'} <= {x['id'] for x in results['experimental']}
    for key in ('slingshot', 'tradeseq'):
        mod = catalog[key]
        assert mod['experimental'] and mod['status'] == 'full'
        assert mod['paper']['pmid'] and mod['package']['version_tested']
        assert (PLUGIN / 'modules' / key / 'example.R').is_file()
        assert not BS.entry(mod, 'answer', 'check', '')['first_choice']
    assert catalog['slingshot_paga']['kind'] == 'pointer'


def test_candidate_competition_abstains_and_keeps_conflicts():
    from bra_discovery import competing_evidence

    def row(key, genes):
        return dict(id=key, shared=list(genes), specific_overlap=[], reference_tiers={'Z': 'C'},
                    status='candidate_only', countermarker_overlap=['Q'])

    one = row('A.1', 'abc')
    two = row('B.2', 'abdZ')
    assert competing_evidence([])['leading_candidate'] is None
    assert competing_evidence([one, two])['reason'] == 'tied_groups'
    result = competing_evidence([two, one, row('A.2', 'abce')])
    assert result['leading_candidate'] == 'A'
    assert result['alternatives'][0]['distinct_support'] == ['c', 'e']
    assert result['alternatives'][0]['countermarkers_for_review'] == ['Q']


def test_partition_diagnostic_excludes_held_donor():
    pytest.importorskip('sklearn')
    pytest.importorskip('pandas')
    from bra_partition_review import evaluate

    items = [dict(id=k, kind='population', markers={}) for k in ['P1', 'P2']]
    r = evaluate(['P1', 'P1', 'P2'], ['a', 'b', 'b'], ['A', 'A', 'B'],
                 {'items': items}, {'lineages': {}}, None)
    majority = r['scores']['majority_diagnostic']
    assert majority['groups']['B']['coverage'] == 0
    assert majority['groups']['A']['recall'] == 1
    assert r['scores']['competition']['coverage'] == 0


def test_refinement_preserves_small_parents_and_programmes():
    pytest.importorskip('scanpy')
    import numpy as np
    from bra_independent import refine_populations

    programme = {'id': 'F1', 'kind': 'programme', 'markers': {}}
    findings = dict(items=[programme], method=dict(neighbors=3, n_pcs=2, top_genes=1))
    labels, result = refine_populations(np.eye(2), ['g', 'h'], ['s', 's'], ['d', 'd'],
                                        ['P1', 'P2'], findings)
    assert labels == ['P1', 'P2']
    assert result['refinement']['P1']['reason'] == 'small_parent'
    assert result['items'][-1] == programme
    assert 'refinement' not in findings


def test_stable_child_survives_unstable_siblings():
    pytest.importorskip('sklearn')
    from bra_independent import child_stability
    assert child_stability([list('aabbcc'), list('xxzyzy'), list('zzxxyy')]) == {
        'a': 1., 'b': 1/3, 'c': 1/3}


def test_transfer_control_groups_donors():
    pytest.importorskip('sklearn')
    import numpy as np
    from bra_partition_review import transfer_control
    result = transfer_control(np.tile(np.eye(2), (5, 1)), np.repeat(np.arange(5), 2),
                              ['A', 'B'] * 5)
    assert result['accuracy'] == 1


def test_partition_review_protects_frozen_order():
    from bra_partition_review import compare_frozen
    from bra_records import digest
    record = {'payload': {'cell_order': digest(['a', 'b'])}, 'sha256': 'altered'}
    with pytest.raises(ValueError, match='Cell order'):
        compare_frozen({'freeze': record}, ['b', 'a'], [], [], {}, None)
    with pytest.raises(ValueError, match='Changed discovery'):
        compare_frozen({'freeze': record}, ['a', 'b'], [], [], {}, None)


def test_cellhint_search_keeps_pack_gap():
    from bra import search
    for query in ('CellHint', 'cell hint', 'cell-type harmonisation'):
        result = search([], query)
        assert result['module_fallback'] == 'cellhint'
        assert result['status'] == 'no_matches'
    assert search([], 'pseudobulk')['module_fallback'] is None


def test_discover_matrix_to_cellhint_freeze(tmp_path):
    pytest.importorskip('scanpy')
    import numpy as np
    from bra_independent import discover_and_freeze
    from bra_cellhint import from_freeze
    from bra_discovery import frozen
    root = _operations_project(tmp_path)
    x = np.log1p(np.random.default_rng(42).poisson(1, size=(90, 50)).astype('float32'))
    ids = [f'c{i}' for i in range(90)]
    labels, _, sha = discover_and_freeze(
        root, 'matrix', x, [f'g{i}' for i in range(50)], ['study'] * 90, ['a', 'b'] * 45,
        source_ids=['study/group'], blinded=True, cell_ids=ids, n_features=30, n_pcs=5,
        neighbors=6, resolution=1., top_genes=5)
    assert frozen(root, 'matrix')['payload']['findings']['studies'] == ['study']
    assert from_freeze(root, 'matrix', labels, ids)['payload']['source_freeze'] == sha
    with pytest.raises(ValueError, match='cell order'):
        from_freeze(root, 'matrix', labels, ids[::-1])
    with pytest.raises(ValueError, match='Local labels'):
        from_freeze(root, 'matrix', ['changed'] * len(ids), ids)


def test_cellhint_real_optional_package():
    pytest.importorskip('cellhint')
    import numpy as np
    import pandas as pd
    from bra_cellhint import harmonize
    from bra_records import digest
    ids = [f'cell{i}' for i in range(60)]
    labels = ['P0', 'P1', 'P2'] * 20
    payload = dict(labels=labels, cell_order=digest(ids))
    record = dict(payload=payload, sha256=digest(payload))
    rng = np.random.default_rng(42)
    cells = {k: ids for k in ['a', 'b']}
    coords = {k: pd.DataFrame(np.tile(np.eye(3), (20, 1)) + rng.normal(0, .03, (60, 3)),
                              index=ids) for k in cells}
    records = dict.fromkeys(cells, record)
    result = harmonize(records, cells, coords)
    assert result['cells'].local_id.tolist() == labels * 2
    assert len(result['relations']) and result['status'] == 'comparison_only'
    coords['b'] = coords['b'].iloc[::-1]
    with pytest.raises(ValueError, match='Coordinate index'):
        harmonize(records, cells, coords)


def test_cellhint_preserves_conflicting_and_unmatched_links():
    pd = pytest.importorskip('pandas')
    from bra_cellhint import review_links
    table = pd.DataFrame({'A': ['P1', 'P2', 'P2'], 'B': ['P2', 'NONE', 'UNRESOLVED']})
    result = review_links(table, {'A': {'P1': 'TCL'}, 'B': {'P2': 'NKC'}})
    assert 'conflicting_candidates' in result[0]['flags']
    assert 'unmatched' in result[1]['flags']
    assert 'unresolved' in result[2]['flags']
    assert all(r['assigned_reference'] is None for r in result)


def test_transfer_calibration_holds_out_donors():
    pytest.importorskip('sklearn')
    import numpy as np
    from bra_transfer import control
    matrix = np.tile(np.eye(3), (10, 1))
    result = control(matrix, ['A', 'B', 'C'] * 10, np.repeat(np.arange(10), 3), np.eye(3), balanced=True)
    assert result['training_donors'] == 8 and result['calibration_donors'] == 2
    assert result['candidates'] == ['A', 'B', 'C']
    assert not result['calibration_informative']


def test_transfer_no_malignancy_assignment_or_unpaired_comparison():
    from bra_transfer import compare_controls, malignancy_audit
    a = dict(candidates=['OUT', 'TCL', 'BPL'], cell_order='a', gene_hash='xyz')
    b = dict(a, candidates=['FIB', 'NKC', 'BPL'])
    r = compare_controls(a, b)
    assert r['changed'] == 2 and r['assigned_reference'] is None
    with pytest.raises(ValueError):
        compare_controls(a, dict(b, cell_order='b'))
    result = malignancy_audit(['malignant', 'unknown', 'nonmalignant'], a['candidates'])
    assert result['malignant'] == {'withheld': 1, 'suggested': 0}
    assert result['unknown']['suggested'] == 1


def test_cellhint_is_not_atac_hint(tmp_path, monkeypatch):
    import bra
    monkeypatch.delenv('BRA_KDENSE_ROOT', raising=False)
    md = tmp_path / 'SKILL.md'
    md.write_text('Run HINT footprinting for each cell population.')
    row = dict(pack='K-Dense', name='atac', description='footprinting', category='-', path=str(md))
    for term in ('CellHint', 'cell hint', 'cell-hint'):
        result = bra.search([row], term)
        assert result['gap'] == 'unresolved_coverage'
        assert result['module_fallback'] == 'cellhint'
        assert not result['matches']
    assert bra.search([row], 'HINT footprinting')['matches']


def test_frozen_prediction_audit_distinguishes_missing_and_discordant():
    from bra_transfer import audit_predictions
    from bra_records import digest
    ids = ['a', 'b', 'c', 'd', 'e']
    payload = dict(cell_order=digest(ids), candidates=['MUR', 'NKC', 'OUT', 'TCL', 'BPL'],
                   raw=[.99] * 5, calibrated=[.97] * 5,
                   source_class_calibrated=[None, .91, .9, .5, .99])
    record = dict(payload=payload, sha256=digest(payload))
    truth = ['FIB', 'NKC', 'DEN', 'MAL', '?']
    families = ['d1', 'd1', 'd2', 'd2', 'd2']
    audit = audit_predictions(record, ids, truth, families)
    assert audit['known'] == 4 and audit['coverage'] == .75
    assert audit['groups']['DEN']['recall'] == 0
    assert audit['groups']['MUR']['recall'] is None
    assert audit['missing_comparators'] == ['MUR', 'TCL']
    assert audit['scores']['calibrated']['errors'] == 2
    assert audit['scores']['source_class_calibrated']['unsupported'] == 1
    assert audit['scores']['source_class_calibrated']['selected'] == 1
    assert audit_predictions(record, ids, ['?'] * 5, families)['macro_f1'] is None
    with pytest.raises(ValueError, match='order'):
        audit_predictions(record, ids[::-1], truth, families)
    payload['raw'][0] = 0
    with pytest.raises(ValueError, match='changed'):
        audit_predictions(record, ids, truth, families)


def test_pair_control_preserves_other_cells_and_missing_classes():
    pytest.importorskip('sklearn')
    import numpy as np
    from bra_transfer import pair_control
    train = np.tile(np.eye(3), (10, 1))
    inputs = (train, ['A', 'B', 'C'] * 10, np.repeat(np.arange(10), 3),
              np.eye(3), ['B', 'A', 'OUT'])
    result = pair_control(*inputs, [('A', 'B'), ('C', 'D')])
    assert result['candidates'] == ['A', 'B', 'OUT']
    assert result['confidence_status'] == 'unassessed'
    assert result['comparisons'][1]['status'] == 'missing_training_group'
    with pytest.raises(ValueError, match='disjoint'):
        pair_control(*inputs, [('A', 'B'), ('B', 'C')])
    with pytest.raises(ValueError, match='disjoint'):
        pair_control(*inputs, [('A', 'OUT')])


def test_pack_index_checkout_and_flat_equivalence(tmp_path, monkeypatch):
    import build_skill_index as index
    import bra
    bio, dense = tmp_path / 'bio', tmp_path / 'dense'
    monkeypatch.setattr(index, 'BIOSKILLS', bio)
    monkeypatch.setattr(index, 'KDENSE', dense)
    for path in [bio / 'single-cell/example', dense / 'skills/example']:
        path.mkdir(parents=True)
        (path / 'SKILL.md').write_text('---\ndescription: Example.\n---')
    checkout = index.build()
    assert str(tmp_path) not in checkout
    (bio / 'single-cell/example').rename(bio / 'bio-single-cell-example')
    (dense / 'skills/example').rename(dense / 'example')
    (dense / 'skills').rmdir()
    assert index.build() == checkout
    monkeypatch.chdir(dense)
    monkeypatch.delenv('BRA_KDENSE_ROOT', raising=False)
    monkeypatch.setenv('HOME', str(tmp_path))
    row = dict(name='example', pack='K-Dense', category='-', path='example/SKILL.md')
    assert not bra.resolve(row)['available']
    monkeypatch.setenv('BRA_KDENSE_ROOT', str(dense))
    assert bra.resolve(row)['available']


def test_doctor_reports_optional_scoring_gap_without_import(tmp_path, monkeypatch, capsys):
    import bra
    monkeypatch.delenv('BRA_TAXONOMY_SCORER', raising=False)
    bra.main(['doctor'])
    info = json.loads(capsys.readouterr().out)
    assert info['reference_scorer']['status'] in ('installed_unverified', 'dependency_missing')
    assert info['reference_scorer']['legacy_external']['status'] == 'not_configured'
    scorer = tmp_path / 'cell_taxonomy.py'
    monkeypatch.setenv('BRA_TAXONOMY_SCORER', str(scorer))
    bra.main(['doctor'])
    assert json.loads(capsys.readouterr().out)['reference_scorer']['legacy_external']['status'] == 'unavailable'
    scorer.write_text('raise RuntimeError("never import from doctor")')
    bra.main(['doctor'])
    found = json.loads(capsys.readouterr().out)['reference_scorer']
    found = found['legacy_external']
    assert found['status'] == 'present_unverified'
    assert found['sha256'] == hashlib.sha256(scorer.read_bytes()).hexdigest()


def test_malignancy_benchmark_denominators():
    from bra_records import digest
    from bra_malignancy import evaluate_binary
    ids = list('abcd')
    payload = dict(training_donors=['train'], cell_order=digest(ids),
                   candidates=['malignant', 'malignant', 'withheld', 'normal'])
    record = dict(payload=payload, sha256=digest(payload))
    report = evaluate_binary(record, ids, ['A', 'A', 'B', 'C'], ['malignant']*3 + ['unknown'])
    assert report['automatic_adoption'] is False
    rates = report['rates']
    assert rates['malignant']['donor_recovery'] == .5
    assert rates['malignant']['cell_recovery'] == 2/3 and rates['malignant']['withheld'] == 1
    assert rates['normal']['cell_recovery'] is None and rates['unknown']['cells'] == 1


@pytest.mark.parametrize('problem', ['overlap', 'order', 'tamper', 'duplicate', 'length', 'OUT', 'empty', 'reference'])
def test_malignancy_benchmark_bad_evidence(problem):
    from bra_records import digest
    from bra_malignancy import evaluate_binary
    ids = ['a', 'a' if problem == 'duplicate' else 'b']
    payload = dict(training_donors=['train'], cell_order=digest(ids),
                   candidates=['OUT' if problem == 'OUT' else 'normal', 'withheld'])
    record = dict(payload=payload, sha256=digest(payload))
    if problem == 'order':
        ids.reverse()
    if problem == 'tamper':
        payload['candidates'][1] = 'normal'
    refs = ['bad' if problem == 'reference' else 'normal', 'unknown']
    donors = {'overlap': ['train', 'X'], 'empty': ['', 'X'], 'length': ['X']}.get(problem, ['X', 'Y'])
    with pytest.raises(ValueError):
        evaluate_binary(record, ids, donors, refs)


def test_reference_card_has_no_example_or_first_choice(tmp_path):
    card = _full(reference_only=True)
    assert BC.status_of(card) == 'reference'
    assert not _module_errors(tmp_path/'ok', card, example=False)
    assert _module_errors(tmp_path/'extra', card, example=True)
    assert _module_errors(tmp_path/'pointer', dict(_pointer(), reference_only=True))
    entry = BS.entry(card, 'answer', 'test', '')
    assert not entry['first_choice'] and card['code_source']['url'] in entry['source']


def test_filtered_preview_integrity(tmp_path):
    from release_check import preview_integrity
    assert not preview_integrity(tmp_path)['filtered_archive']
    card = tmp_path / 'README.md'
    card.write_text('test')
    manifest = dict(commit='example', release_authorized=False, sha256={'README.md': sha(card)},
                    examples={'sample': {'bundled': False}})
    (tmp_path/'PREVIEW.json').write_text(json.dumps(manifest))
    assert preview_integrity(tmp_path)['ok']
    card.write_text('changed')
    assert not preview_integrity(tmp_path)['ok']
    card.write_text('test')
    folder = tmp_path / PLUGIN.name / 'modules' / 'sample'
    folder.mkdir(parents=True)
    (folder/'example.R').write_text('unexpected')
    assert not preview_integrity(tmp_path)['ok']


def test_s6_all_lineages_reference_only_after_freeze(tmp_path, monkeypatch):
    sc = pytest.importorskip('scanpy')
    import numpy as np
    from anndata import AnnData
    import bra_s6
    from bra_independent import discover_and_freeze
    from bra_discovery import reconcile, frozen
    from bra_taxonomy_index import DEFAULT
    catalog = json.loads(DEFAULT.read_text())
    symbols = {gene for group in catalog['lineages'].values() for s in group['states'].values()
               for field in ('genes', 'specific_genes', 'anti_genes') for gene in s.get(field, [])}
    symbols.update(g for parent in bra_s6.IDENTITY_CHECKS.values() for g in catalog['identity'][parent]['genes'])
    genes = sorted(symbols) + [f'control{i}' for i in range(300)]
    x = np.log1p(np.random.default_rng(42).poisson(1, (80, len(genes))).astype('float32'))
    ids = [f'c{i}' for i in range(80)]
    studies, donors = ['study'] * 80, ['a', 'b'] * 40
    root = _operations_project(tmp_path)
    with pytest.raises(ValueError, match='missing'):
        reconcile(root, 'unseen', score_inputs={})
    labels, _, pin = discover_and_freeze(root, 's6', x, genes, studies, donors,
        cell_ids=ids, source_ids=['test'], blinded=True, tissue='brain',
        n_features=60, n_pcs=6, neighbors=10, resolution=1., top_genes=6)
    args = dict(log_expression=x, genes=genes, labels=labels, study_ids=studies, donor_ids=donors,
                cell_ids=ids, frozen_sha256=pin)
    plain = reconcile(root, 's6')
    report, scores = reconcile(root, 's6', review='scores', score_inputs=args, return_scores=True)
    assert frozen(root, 's6')['sha256'] == pin
    assert report['records'] == plain['records']
    assert all(r['assigned_reference'] is None for r in report['records'])
    panels = report['s6']['panels']
    assert {p['lineage'] for k, p in panels.items() if k in scores} == set(catalog['lineages'])
    assert scores.index.tolist() == ids and np.isfinite(scores.values).all()
    assert len(report['s6']['identity_panels']) == 9
    for state, parent in bra_s6.IDENTITY_CHECKS.items():
        assert panels[state]['identity_panel'] == 'identity::' + parent
        assert state in scores and 'identity::' + parent in scores
    assert not report['s6']['automatic_assignment']
    key = next(k for k in panels if k in scores)
    from scipy.sparse import csc_matrix
    sparse_report, sparse_frame = reconcile(root, 's6', review='scores', return_scores=True,
                                             score_inputs={**args, 'log_expression': csc_matrix(x)})
    assert sparse_report == report and sparse_frame.equals(scores)
    direct = AnnData(csc_matrix(x))
    direct.var_names = genes
    sc.tl.score_genes(direct, panels[key]['genes'], **bra_s6.OPTIONS)
    np.testing.assert_allclose(scores[key], direct.obs['score'], atol=1e-6)
    for change in (dict(cell_ids=ids[::-1]), dict(labels=['other']*80), dict(genes=genes[::-1]),
                   dict(donor_ids=donors[::-1]), dict(frozen_sha256='other'), dict(log_expression=x+1)):
        with pytest.raises(ValueError):
            reconcile(root, 's6', score_inputs={**args, **change})
    monkeypatch.setattr(bra_s6, 'status', lambda: {'status': 'dependency_missing'})
    fallback = reconcile(root, 's6', review='missing', score_inputs=args)
    assert fallback['s6']['status'] == 'dependency_missing' and fallback['records'] == plain['records']


def test_s6_evidence_and_tissue_scope():
    from bra_s6 import panels
    state = dict(genes=list('ABCDEFG'), specific_genes=['A'], anti_genes=list('GHIJ'),
                 marker_evidence={'C': ['B'], 'X': ['C'], 'D': ['D']})
    key = 'MYL.test@lng'
    reference = {'lineages': {'Myeloid': {'states': {key: state}}}}
    def panel(site, genes):
        return dict(panels(reference, 'MYL', site, set(genes)))[key]
    assert not list(panels(reference, 'MAL', 'lung', set('ABC')))
    assert panel('liver', 'ABCDEFGHIJ')['gap'] == 'site_other_site'
    assert panel('', 'ABCDEFGHIJ')['gap'] == 'site_unknown'
    assert panel('lung', 'ABCDE')['gap'] == 'insufficient_genes'
    p = panel('lung', 'ABCDEFGHIJ')
    assert p['gap'] is None and p['genes'] == list('ABEF')
    assert p['withheld'] == list('CDG') and p['countermarkers'] == list('HIJ')


def test_genomic_evidence_remains_separate(tmp_path):
    from bra_discovery import freeze, reconcile, frozen
    from bra_records import digest
    from bra_malignancy import genomic_review
    root = _operations_project(tmp_path)
    ids = ['a', 'b', 'c', 'd', 'e']
    donors = ['D1'] * 5
    labels = ['P0'] * 5
    findings = dict(studies=['S'], features_used=['A'], cell_order=digest(ids), donor_order=digest(donors),
                    population_sha256=hashlib.sha256('\n'.join(labels).encode()).hexdigest(),
                    items=[dict(id='P0', kind='population', markers={})])
    pin = freeze(root, 'joint', findings, source_ids=['S'], blinded=True)
    def source(values):
        rows = [dict(cell=i, donor='D1', evidence=v, qc_pass=i != 'c') for i, v in values.items()]
        return dict(rows=rows, sha256=digest(rows), assay='paired_scDNA', origin='test')
    one = source({'a': 'tumor_clone', 'b': 'host_control', 'c': 'tumor_clone', 'd': 'precursor'})
    two = source({'b': 'tumor_clone'})
    args = dict(cell_ids=ids, donor_ids=donors, labels=labels, sources=[one, two], rna_calls=['normal']*5)
    plain = reconcile(root, 'joint')
    reviewed = reconcile(root, 'joint', review='paired', genomic_inputs=args)
    assert reviewed['records'] == plain['records'] and frozen(root, 'joint')['sha256'] == pin
    summary = reviewed['genomics']
    assert not summary['automatic_assignment']
    assert summary['populations']['P0'] == dict(tumor_clone=1, conflict=1, unresolved=2, precursor=1, rna_discordance=1)
    for change in (dict(cell_ids=ids[::-1]), dict(donor_ids=['D2']*5), dict(labels=['P1']*5)):
        with pytest.raises(ValueError, match='binding'):
            reconcile(root, 'joint', genomic_inputs={**args, **change})
    for bad in [dict(one, assay='RNA_CNV'), dict(one, sha256='wrong'), source({'z': 'host_control'}),
                source({'b': 'negative_variant'})]:
        with pytest.raises(ValueError):
            genomic_review(ids, donors, labels, [bad])
    with pytest.raises(ValueError):
        genomic_review(ids, ['D2']*5, labels, [one])


def test_identity_support_never_replaces_activity():
    from bra_s6 import identity_panels
    key = 'MYL.MDM.ifn1_antiviral'
    state = dict(identity='MYL.MDM')
    anchor = dict(genes=list('ABCDE'), anti_genes=['D'], stage1_candidate=True)
    reference = dict(lineages={'Myeloid': {'states': {key: state}}}, identity={'MYL.MDM': anchor})
    meta = {key: dict(lineage='Myeloid', withheld=['E'], genes=['ISG15'])}
    panel = identity_panels(reference, meta, set('ABCDEFGHI'))['identity::MYL.MDM']
    assert panel['genes'] == list('ABC') and panel['withheld'] == list('DE')
    assert meta[key]['genes'] == ['ISG15']
    state['identity'] = 'other'
    assert not identity_panels(reference, meta, set('ABCDE'))
    assert meta[key]['identity_gap'] == 'missing_or_changed_parent'


def test_profile_concordance_checks_donor_alignment_and_ties():
    pd = pytest.importorskip('pandas')
    pytest.importorskip('scipy')
    from bra_malignancy import profile_concordance
    x = pd.DataFrame({'a': [1, 2, 3, 4], 'b': [4, 3, 2, 1]})
    good = profile_concordance(x, x.iloc[::-1, ::-1])
    assert good['strict_first'] == 2 and not good['automatic_assignment']
    assert profile_concordance(x, x.assign(b=x.a))['ties'] == 2
    assert profile_concordance(x, x.rename(columns={'a': 'b', 'b': 'a'}))['strict_first'] == 0
    with pytest.raises(ValueError):
        profile_concordance(x, x.rename(columns={'a': 'c'}))
    with pytest.raises(ValueError):
        profile_concordance(x, x.assign(a=1))


def test_dc_comparison_is_scoped_and_advisory():
    pd = pytest.importorskip('pandas')
    pytest.importorskip('sklearn')
    import bra_s6 as s
    frame = pd.DataFrame(0., index=[0, 1], columns=list(s.DC_WEIGHTS))
    frame.loc[0, 'identity::DEN.PDC'] = 1.
    assert s.dc_comparison(frame, 'new', 'lung')['gap'] == 'changed_reference'
    assert s.dc_comparison(frame, s.DC_REFERENCE, 'brain')['gap'] == 'outside_evaluated_tissues'
    assert s.dc_comparison(frame.iloc[:, 1:], s.DC_REFERENCE, 'colon')['gap'] == 'missing_identity_panels'
    assert s.DC_COLUMN not in frame
    info = s.dc_comparison(frame, s.DC_REFERENCE, 'colon')
    assert not info['automatic_assignment'] and frame[info['column']][0] > frame[info['column']][1]


def test_lineage_audit_protects_rare_lineage_and_exact_threshold():
    from bra_lineage_audit import audit
    def lineage(name, n, agree):
        return dict(name=name, assigned=n, checks=[dict(
            source='blinded census', kind='independent_adjudication',
            checked=n, agree=agree, unrepresented=0)])
    data = dict(total=10000, threshold='0.99', unresolved=0,
                lineages=[lineage('common', 9900, 9900), lineage('rare', 100, 99)])
    result = audit(data)
    assert result['overall']['lower'] > .99 and not result['numerical_gate']
    data['lineages'][1] = lineage('rare', 100, 100)
    assert audit(data)['numerical_gate']
    data['lineages'][1]['checks'] *= 2
    with pytest.raises(ValueError):
        audit(data)


def test_lineage_audit_missing_labels_and_overlap():
    from bra_lineage_audit import audit
    checks = [dict(source=k, kind=k, checked=98, agree=95, unrepresented=3)
              for k in ('source', 'shared', 'orthogonal')]
    data = dict(total=100, threshold=.99, unresolved=2,
                lineages=[dict(name='mural', assigned=98, checks=checks)])
    result = audit(data)
    assert result['minimum_resolutions'] == 2 and result['overall']['upper'] == .98
    assert result['overall']['verified_agree'] == 0
    assert result['lineages']['mural']['diagnostics'][0]['comparable_agreement'] == 1
    assert not result['numerical_gate']
    for wrong in (1, True, -1, 2.0):
        with pytest.raises(ValueError):
            audit(dict(data, unresolved=wrong))
    for bad in (dict(agree=96), dict(checked=99), dict(kind='unknown')):
        checks[0] = dict(checks[1], **bad)
        with pytest.raises(ValueError):
            audit(data)


def test_exact_lineage_moves(tmp_path):
    from bra_lineage_audit import verify_moves
    a, b = tmp_path / 'approved', tmp_path / 'observed'
    header = 'study\tsample_id\tcell\tbefore\tafter\n'
    x = 's\tA\tbarcode\tM\tL\n'
    y = 's\tB\tbarcode\tF\tL\n'
    a.write_text(header + x + y)
    b.write_text(header + y + x)
    assert verify_moves(a, b)['verified_moves'] == 2
    for bad in (x, x+x, x+y+x, x+y.replace('F', 'M'), x+y.replace('B', 'C'),
                x+y.replace('F', 'L'), x+y.replace('barcode', ''), x+y.rstrip()+'\textra\n'):
        b.write_text(header + bad)
        with pytest.raises(ValueError):
            verify_moves(a, b)


def test_grouped_lineage_diagnostic(tmp_path):
    from bra_lineage_audit import grouped_diagnostic
    file = tmp_path / 'groups.tsv'
    header = 'study\tdonor_key\tlineage\tassay_name\tchecked\tagreed\n'
    one = 'a\td\tL\tRNA\t99\t99\n'
    two = 'b\td\tL\tRNA\t1\t0\n'
    file.write_text(header + one + two)
    r = grouped_diagnostic(file)['lineages']['L']
    assert r['pooled'] == .99 and r['equal_study_then_donor'] == .5
    assert r['pooled_omitting_study'] == {'a': 0., 'b': 1.}
    file.write_text(header + one + one.replace('RNA', 'other'))
    assert grouped_diagnostic(file)['lineages']['L']['study_donor_keys'] == 1
    for bad in ('', one + one, one.replace('99', '-1'), two.replace('1', '0'), one.replace('d', '')):
        file.write_text(header + bad)
        with pytest.raises(ValueError):
            grouped_diagnostic(file)


def test_linked_packs_index_resolve_and_licence(tmp_path, monkeypatch):
    """Linked packs (packs.json) resolve from their clone root, drift shows as review, and a
    proprietary pack contributes no description text to the public index."""
    import bra
    import csv
    import json as _json
    cfg = _json.loads((bra.REF / "packs.json").read_text())
    ids = {p["id"] for p in cfg["packs"] if not p.get("legacy")}
    no_text = {p["id"] for p in cfg["packs"] if not p.get("index_descriptions", True)}
    with (bra.REF / "skill-index.tsv").open(encoding="utf8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    names = [r["name"] for r in rows]
    assert len(names) == len(set(names))
    assert ids <= {r["pack"] for r in rows}
    assert all(r["description"] == "" for r in rows if r["pack"] in no_text)
    prefixes = tuple(p["prefix"] for p in cfg["packs"] if not p.get("legacy"))
    assert all(r["name"].startswith(prefixes) for r in rows if r["pack"] in ids)
    row = next(r for r in rows if r["pack"] == "DeepMind")
    monkeypatch.setenv("BRA_DEEPMIND_ROOT", str(tmp_path))
    bra.linked_roots.cache_clear()
    try:
        assert bra.resolve(row)["source"] == "missing"
        file = tmp_path / row["path"]
        file.parent.mkdir(parents=True)
        file.write_text("modified")
        got = bra.resolve(row)
        assert got["source"] == "review" and got["path"] == str(file.resolve())
    finally:
        bra.linked_roots.cache_clear()


def test_skill_groups_cover_index_and_cli(capsys):
    """Every indexed skill sits in exactly one group > subgroup; generated files are current; CLI lists them."""
    import subprocess
    import bra
    import csv
    out = subprocess.run([sys.executable, str(PLUGIN / "tools/build_skill_groups.py"), "--check"],
                         capture_output=True, text=True)
    assert out.returncode == 0, out.stdout + out.stderr
    with (bra.REF / "skill-index.tsv").open(encoding="utf8") as f:
        names = {r["name"] for r in csv.DictReader(f, delimiter="\t")}
    assert set(bra.skill_groups()) == names
    tree = bra.list_groups("", [])
    assert all(s["skills"] > 0 for g in tree["groups"] for s in g["subgroups"])
    assert sum(g["skills"] for g in tree["groups"]) == len(names)
    assert bra.list_groups("nope", []) is None
    assert bra.list_groups("data.nope", []) is None


def test_agent_attribution_trailers():
    """Every BRA commit since the rule started names its agent and model (CLAUDE.md, Agent attribution)."""
    import subprocess
    sys.path.insert(0, str(PLUGIN / "tools"))
    from check_agent_trailers import problems
    assert problems("Fix\n\nAgent: Codex CLI\nModel: gpt-x") == []
    assert problems("Fix\n\nAgent: human\nModel: unrecorded (typed by hand)") == []
    assert len(problems("Fix\n\nCo-Authored-By: a <b>")) == 2
    assert problems("Fix\n\nAgent: Claude Code\nModel: unrecorded") == ["'Model: unrecorded' needs a reason"]
    assert problems("Fix\n\nAgent: x\nModel: y\n\n# comment from git") == []
    if (PLUGIN.parent / ".git").exists():
        out = subprocess.run([sys.executable, str(PLUGIN / "tools/check_agent_trailers.py")],
                             capture_output=True, text=True)
        assert out.returncode == 0, out.stdout


def test_kang_duplicate_samples_cannot_change_the_denominator(tmp_path):
    root = kang_project(tmp_path)
    table = root / "Reports/contrast_table.csv"
    original = (KANG / "contrast_table.csv").read_text().splitlines()
    for line in original[1:]:
        table.write_text("\n".join([*original, line]) + "\n")
        assert G.main(["contrast", "--root", str(root), "Reports/contrast_table.csv"]) == 1
        rec = json.loads((root / G.CONTRAST_FILE).read_text())
        assert any("duplicate sample" in msg for msg in rec["hard"])
        assert "targets" not in rec
        assert G.check_contrast(root).hard


def test_kang_sample_namespace_and_conflicting_ids():
    rows, targets = G._contrast_rows(KANG / "contrast_table.csv", G.Findings())
    design = json.loads((KANG / "design.json").read_text())
    # Artificial second study tests namespacing only. These are not independent observations.
    pooled = [dict(r, study=study) for study in ("A", "B") for r in rows]
    f, summary = G.contrast_findings(pooled, targets, design)
    assert not f.hard
    assert summary["targets"]["cd4_t_cells"]["ctrl"]["cells"] == 2 * 5161
    for index in range(1, len(rows)):
        changed = list(rows)
        changed[index] = dict(rows[index], sample=rows[0]["sample"])
        f, summary = G.contrast_findings(changed, targets, design)
        assert any("duplicate sample" in msg for msg in f.hard)
        assert not summary


def test_guard_with_broken_gate_blocks_only_inside_projects(tmp_path):
    """A broken bra_gate.py (e.g. merge conflict markers) must not lock tools outside BRA projects (2026-12-17)."""
    import shutil
    plugin = tmp_path / "plugin"
    (plugin / "hooks").mkdir(parents=True)
    (plugin / "tools").mkdir()
    shutil.copy(GUARD, plugin / "hooks" / "bra_guard.py")
    (plugin / "tools" / "bra_gate.py").write_text("<<<<<<< HEAD\nbroken\n")
    outside = tmp_path / "elsewhere"
    outside.mkdir()
    project = tmp_path / "proj"
    (project / "bra").mkdir(parents=True)
    (project / "bra" / "project.json").write_text("{}")
    def guard(event, payload):
        return subprocess.run([sys.executable, "-S", str(plugin / "hooks" / "bra_guard.py"), event],
                              input=json.dumps(payload), capture_output=True, text=True)
    assert guard("bash", {"cwd": str(outside), "tool_input": {"command": "echo hi"}}).returncode == 0
    assert guard("write", {"cwd": str(outside), "tool_input": {"file_path": str(outside / "a.txt")}}).returncode == 0
    assert guard("bash", {"cwd": str(project), "tool_input": {"command": "echo hi"}}).returncode == 2
    assert guard("bash", {"cwd": str(outside),
                          "tool_input": {"command": f"python3 {project}/scripts/a.py"}}).returncode == 2
    assert guard("write", {"cwd": str(outside),
                           "tool_input": {"file_path": str(project / "bra" / "x.json")}}).returncode == 2
