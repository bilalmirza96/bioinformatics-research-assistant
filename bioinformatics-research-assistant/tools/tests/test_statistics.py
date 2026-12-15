"""Independent contrast and provenance regression tests on synthetic metadata."""
import json
import os
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bra_gate as gate


def records(*studies):
    return [dict(sample=f"{g}{i}", patient=f"{g}{i}", study=str(j), group=g, T=30)
            for j, groups in enumerate(studies) for g in groups for i in range(3)]


def assess(rows, **design):
    return gate.contrast_findings(rows, ["T"], design)


def test_independence_and_study_namespaces():
    rows = records("AB", "AB")
    f, data = assess(rows)
    assert not f.hard and any("6 patient IDs recur" in x for x in f.warn)
    assert data["study_support"]["T"]["patients_in_mixed_studies"] == {"A": 6, "B": 6}
    rows[0]["patient"] = "B0"
    assert any("multiple arms" in x for x in assess(rows)[0].hard)


def test_disconnected_and_indirect_support():
    f, data = assess(records("AB", "CD"))
    assert any("disconnected" in msg for msg in f.hard)
    assert data["study_support"]["T"]["components"] == [["A", "B"], ["C", "D"]]
    f, data = assess(records("AB", "BC", "CD"))
    assert not f.hard and any("partial study" in msg for msg in f.warn)
    assert data["study_support"]["T"]["components"] == [["A", "B", "C", "D"]]


def test_filtering_can_erase_study_support():
    rows = records("A", "B", "AB")
    f, data = assess(rows)
    assert not f.hard and any("only one study" in msg for msg in f.warn)
    for r in rows[-3:]:
        r["T"] = 0
    f, data = assess(rows)
    assert any("disconnected" in msg for msg in f.hard)
    assert data["study_support"]["T"]["mixed_studies"] == []


def test_paired_study_support_counts_only_complete_pairs():
    rows = records("AB", "AB")
    for r in rows:
        r["patient"] = r["pair_id"] = r["patient"][1:]
    rows[0]["T"] = 0
    f, data = assess(rows, paired=True)
    assert not f.hard
    assert data["study_support"]["T"]["patients"]["0"] == {"A": 2, "B": 2}


def test_study_exceptions_and_empty_studies():
    f, _ = assess(records("A", "B"), comparison={"variable": "study"},
                  contrast_exceptions=[{"factor": "study", "reason": "not permitted"}])
    assert any(x.startswith("C3") for x in f.hard)
    assert assess([dict(r, study="") for r in records("AB")])[0].hard
    assert assess(records("A"))[0].hard
    assert assess(records("AB"), comparison={"groups": ["A", "A"]})[0].hard
    assert assess(records("ABC"), comparison={"groups": ["A", "B"]})[0].warn


@pytest.mark.parametrize("fields,values", [("T,T", "1,2"), ("T", "1,2"), ("T,U", "1"),
                                            ("T", ""), ("T", "inf"), ("T", "1.00000000000000001")])
def test_malformed_table(tmp_path, fields, values):
    table = tmp_path / "samples.csv"
    table.write_text(f"sample,patient,group,{fields}\nx,p,A,{values}\n")
    findings = gate.Findings()
    gate._contrast_rows(table, findings)
    assert findings.hard


def test_receipt_order_and_preserved_mtime(tmp_path):
    directory = tmp_path / gate.RUNS_DIR
    directory.mkdir(parents=True)
    script = tmp_path / "run.py"
    script.write_text("pass")
    out = tmp_path / "value"
    out.write_text("1")
    stat = out.stat()
    for suffix in ("", "-9", "-10"):
        rid = "run-20261214T000000Z" + suffix
        rec = dict(id=rid, script=script.name, end_utc="2026-12-14T00:00:00Z", exit_status=0,
                   script_sha256=gate.sha256(script), outputs=[dict(path=out.name, size=1,
                   mtime_ns=stat.st_mtime_ns, sha256=gate.sha256(out))])
        (directory / (rid + ".json")).write_text(json.dumps(rec))
    assert gate.check_receipt(tmp_path, script.name)[0]["id"].endswith("-10")
    out.write_text("2")
    os.utime(out, ns=(stat.st_atime_ns, stat.st_mtime_ns))
    assert "changed after" in gate.check_receipt(tmp_path, script.name)[1]


def test_sample_ids_checked_before_exclusions_and_reserved_label(tmp_path):
    rows = records("AB")
    excluded = rows + [dict(rows[0], group="unexpected")]
    assert assess(excluded, comparison={"groups": ["A", "B"]})[0].hard
    rows[0]["group"] = "complete_pairs"
    assert any("reserved" in msg for msg in assess(rows)[0].hard)
    table = tmp_path / "wide.csv"
    table.write_text(f"sample,patient,group,T\nx,p,A,{2**63}\n")
    findings = gate.Findings()
    gate._contrast_rows(table, findings)
    assert findings.hard


@pytest.mark.parametrize("raw", ['{"x": 1}', 'null', '["typo"]', '[null]', '{', ''])
def test_method_gate_invalid_input_veto(tmp_path, raw):
    (tmp_path / "bra").mkdir()
    (tmp_path / "bra/unavailable_inputs.json").write_text(raw)
    findings, results = gate.check_methods(tmp_path, ["numbat"])
    assert not results and any(x.startswith("M1") for x in findings.hard)


def test_method_gate_explicit_veto_overrides_unchecked_and_observed(tmp_path):
    (tmp_path / "bra").mkdir()
    facts = {"count_provenance": dict(status="observed", value="integer", how="test")}
    (tmp_path / gate.INSPECTION_FILE).write_text(json.dumps({"inputs": [{"path": "x", "facts": facts}]}))
    method = gate.load_catalog()["numbat"]
    assert not gate.check_methods(tmp_path, ["numbat"])[0].hard
    for token in method["input_contract"]:
        (tmp_path / "bra/unavailable_inputs.json").write_text(json.dumps([token]))
        findings, results = gate.check_methods(tmp_path, ["numbat"])
        assert any("unavailable_inputs.json" in x for x in findings.hard)
        assert results[0]["status"] == "blocked"
        assert token in [item["contract"] for item in results[0]["missing"]]
