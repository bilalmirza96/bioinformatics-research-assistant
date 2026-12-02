"""Tests for the BRA gates, lint, guard, registry wrapper and skill text. Run: python3 -m pytest -q tools/tests"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

PLUGIN = Path(__file__).resolve().parents[2]
TOOLS = PLUGIN / "tools"
sys.path.insert(0, str(TOOLS))
import bra_gate as G  # noqa: E402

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
    design = dict(G.DESIGN_TEMPLATE, question="post vs pre", paired=paired,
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
REPORT = "\n".join(f"## {i}. {s}\ntext\n" for i, s in enumerate(G.REPORT_SECTIONS, 1))


def write_registry(root: Path, script: str) -> None:
    reg = {"results": {"DE.x": {"label": "x", "current": {"value": "1.2", "ci": [0.1, 2], "p": "0.01", "q": "0.04",
                                                           "script": script, "status": "current"}, "history": []},
                       "DE.x.q": {"label": "x q", "current": {"value": "0.04", "script": script, "status": "current"}, "history": []}}}
    (root / G.REGISTRY).write_text(json.dumps(reg))


def test_report_gate(tmp_path):
    root = make_project(tmp_path, approve=True)
    (root / "scripts/01_qc.py").write_text(GOOD_PY)
    write_registry(root, "scripts/01_qc.py")
    body = REPORT.replace("## 5. Skills used\ntext", "## 5. Skills used\n| Stage | Script | Skill | Tool |\n|---|---|---|---|\n| 1 | s | bio-x | scanpy |")
    body = body.replace("## 13. Reproducibility\ntext", "## 13. Reproducibility\nseed 42; scanpy version 1.12.4")
    body = body.replace("## 6. Pack gaps\ntext", "## 6. Pack gaps\nNo pack gaps.")
    rp = root / "Reports/analysis_report_test_2026-11-28.md"
    rp.write_text(body)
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
    body = REPORT.replace("## 5. Skills used\ntext", "## 5. Skills used\n| Stage | Script | Skill | Tool |\n|---|---|---|---|\n"
                          "| 1 QC | s | bio-x | scanpy |\n| 2 Velocity | s | none (gap) | custom |")
    body = body.replace("## 13. Reproducibility\ntext", "## 13. Reproducibility\nseed 42; scanpy version 1.12.4")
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
    for stage in ("project-init", "intake", "design", "analyze", "report", "resume-project"):
        assert f"skills/internal/{stage}/SKILL.md" in text
        assert (PLUGIN / f"skills/internal/{stage}/SKILL.md").is_file()


def test_no_analysis_skills_of_our_own():
    # Author directive 2026-11-28: methods come only from bioSkills and K-Dense. BRA's skills are the router and
    # the six process stages; any other SKILL.md would be a home-grown analysis skill.
    found = sorted(p.parent.name for p in (PLUGIN / "skills").rglob("SKILL.md"))
    assert found == sorted(["bioinformatics-research-assistant", "project-init", "intake", "design", "analyze",
                            "report", "resume-project"]), found
    router = (PLUGIN / "skills/bioinformatics-research-assistant/SKILL.md").read_text()
    assert "BRA writes no analysis skills of its own" in router


def test_engine_uses_only_the_two_packs():
    text = (PLUGIN / "skills/internal/analyze/biomedagent-engine.md").read_text()
    assert "<plugin>/skills/references/skill-index.tsv" in text
    assert "references/tool-catalog.md" not in text
    assert "Skill: [skill name from skill-index.tsv" in text


def test_skill_index_rows():
    rows = (PLUGIN / "skills/references/skill-index.tsv").read_text().splitlines()
    assert rows[0] == "pack\tcategory\tname\tpath\tdescription"
    assert {r.split("\t")[0] for r in rows[1:]} == {"bioSkills", "K-Dense"}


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
