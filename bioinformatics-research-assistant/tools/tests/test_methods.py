import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bra_gate as G
import bra_methods as M
import bra_suggest as S


def test_audit_totals_and_noncertification(capsys):
    assert M.main(["--strict"]) == 1
    report = json.loads(capsys.readouterr().out)
    assert sum(report["coverage"].values()) == len(G.load_catalog())
    assert all(not m["selection_authorized"] for m in report["modules"])
    assert report["tasks"]["review_unchecked_inputs"] == report["coverage"]["none"] + report["coverage"]["partial"]


def test_assay_mismatch_and_unknown():
    for label in ("nonspatial", "no spatial", "spatial absent", "bulk", "", "spatial not available", "spatial not measured"):
        result = S.suggest({"question_type": "spatial_niche"}, list(G.load_catalog().values()), label)
        assert all(not a["first_choice"] for a in result["answers"])
    assert not S.has_assay("RNA without ATAC", S.NEEDS_DATA["multiomic_regulation"][1])
    assert S.has_assay("RNA; scATAC-seq", S.NEEDS_DATA["multiomic_regulation"][1])


def test_assess_reads_unavailable_and_rejects_unknown_token(tmp_path, capsys):
    bra = tmp_path / "bra"
    bra.mkdir()
    (bra / "question.json").write_text(json.dumps({"question_type":"clonal_cnv"}))
    negative = bra / "unavailable_inputs.json"
    negative.write_text('["aligned_bam_or_allele_counts"]')
    assert S.main(["--root", str(tmp_path), "--json"]) == 0
    result = json.loads(capsys.readouterr().out)
    row = next(m for m in result["answers"] if m["id"] == "numbat")
    assert not row["first_choice"] and row["audit"]["unavailable"]
    negative.write_text('["typo"]')
    assert M.main(["--root", str(tmp_path)]) == 2


def test_input_absence_declaration_and_stale_source(tmp_path):
    method = G.load_catalog()["numbat"]
    facts = {k: dict(status="unknown", value=None, how="missing") for k in G.INSPECTION_FACTS}
    for value, status in [("integer","declared"), ("continuous","observed"), ("integer","observed")]:
        facts["count_provenance"] = dict(status=status, value=value, how="test")
        result = S.suggest({"question_type":"clonal_cnv"}, [method], "scRNA",
                           ctx={"inputs":[{"path":"x", "facts":facts}]})["answers"][0]
        assert result["first_choice"] == (value == "integer" and status == "observed")
        assert "aligned_bam_or_allele_counts" in result["audit"]["unchecked"]
        assert not result["selection_authorized"]
    (tmp_path / "bra").mkdir()
    (tmp_path / G.INSPECTION_FILE).write_text(json.dumps({"inputs":[
        dict(path="x", facts=facts, files_read=[{"path":"x"}])]}))
    ctx = M.context(tmp_path, [method])
    assert ctx["issues"] and not ctx["inputs"]
    assert M.assess(method, ctx)["blocks"]


def test_evidence_status_and_bad_catalog(tmp_path):
    paper = dict(doi="10.1111/example", finding="Example")
    assert M.benchmark_status(dict(paper=paper,benchmark=paper)) == "same_as_method_paper"
    assert M.benchmark_status(dict(benchmark=dict(doi="10.1111/example"))) == "incomplete"
    assert M.benchmark_status(dict(benchmark=dict(doi="bad"))) == "invalid_identifier"
    file = tmp_path / "catalog.json"
    file.write_text('[{"id":"x"},{"id":"x"}]')
    assert M.main(["--catalog", str(file)]) == 2


def test_goal_cannot_override_assay_or_missing_inspection(tmp_path):
    bra = tmp_path / "bra"
    bra.mkdir()
    (bra / "project.json").write_text('{"modality":"Visium"}')
    (bra / "intake.json").write_text('{"data_type":"bulk RNA-seq"}')
    assert S.data_type(tmp_path, intake_only=True) == "bulk RNA-seq"
    method = G.load_catalog()["numbat"]
    answer = S.suggest({"question_type":"clonal_cnv"}, [method], "scRNA",
                       ctx=M.context(tmp_path, [method]))["answers"][0]
    assert not answer["first_choice"]
