import json
from pathlib import Path
import subprocess
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bra_audit
import bra_review
import bra_watch
import verify_evidence
from test_bra import make_project


def test_audit_triage(tmp_path):
    root = make_project(tmp_path)
    data = bra_audit.audit(root)
    assert data["state"] == "blocked"
    assert any("author-design" in x for x in data["blockers"])
    assert any("post-QC" in x for x in data["blockers"])
    assert not (root / "bra/reviews").exists()
    (root / "other").write_text("old")
    review = ["--root", str(root), "--id", "test"]
    runner = [sys.executable, str(Path(bra_review.__file__))]
    opened = json.loads(subprocess.check_output(runner + ["open", *review, "--actor", "A",
                                                           "--reviewer", "B", "--file", "other"]))
    subprocess.check_call(runner + ["sign", *review, "--actor", "B", "--head", opened["head"],
                                    "--note", "Inspected other"])
    data = bra_audit.audit(root)
    assert any("design.json" in x for x in data["pending"])
    (root / "other").unlink()
    data = bra_audit.audit(root)
    assert data["reviews"]["test"]["state"] == "stale"
    assert not any("test:" in x for x in data["pending"])


def test_audit_lints_requested_scripts(tmp_path):
    root = make_project(tmp_path)
    (root / "scripts").mkdir(exist_ok=True)
    (root / "scripts/auc.py").write_text("from sklearn.metrics import roc_auc_score\nprint(roc_auc_score([0, 1], [0.2, 0.9]))\n")
    data = bra_audit.audit(root, ["scripts/auc.py"])
    assert any(x.startswith("lint scripts/auc.py: S4") for x in data["blockers"])


def test_crosscheck_notes_are_advisory(tmp_path):
    root = make_project(tmp_path)
    (root / "Reports").mkdir(exist_ok=True)
    entries = {"de": {"status": "DISAGREE", "reasons": ["spearman low"]}, "auc": {"status": "PASS", "reasons": []},
               "cox": {"status": "NOT_RUN", "reasons": ["no R"]}}
    (root / "Reports/crosscheck.json").write_text(json.dumps(entries))
    notes = bra_audit.crosscheck_notes(root, {"de", "auc", "cox", "survival"})
    assert notes["pending"] == ["survival: no second-implementation record (bra.py crosscheck record, or not-run --reason)"]
    assert any(w.startswith("de: second implementation DISAGREE") and "low" in w for w in notes["warnings"])
    assert any(w.startswith("cox: second implementation NOT_RUN: no R") for w in notes["warnings"])
    assert not any(w.startswith("auc") for w in notes["warnings"])


def test_watch():
    refs = {"10.1234/x": [["abc", "paper"]]}
    row = {"DOI": "10.1234/X", "type": "journal-article", "title": ["Batch correction methods"]}
    def check(old=None):
        return bra_watch.scan(refs, lambda doi: (row, ""), old)
    old = check()
    assert old["10.1234/x"]["state"] == "baseline"
    assert check(old)["10.1234/x"]["state"] == "unchanged"
    refs["10.1234/x"] = [["abc", "benchmark"]]
    assert check(old)["10.1234/x"]["state"] == "changed"
    row["title"] = ["Retraction: test"]
    assert check(old)["10.1234/x"]["state"] == "inspect_notice"
    row["DOI"] = "10.1234/y"
    assert check(old)["10.1234/x"]["state"] == "unknown"


def test_datacite(monkeypatch):
    monkeypatch.setattr(verify_evidence, "fetch", lambda *a, **kw:
                        (200, b'{"data":{"attributes":{"doi":"10.1234/x"}}}'))
    assert verify_evidence.datacite("10.1234/x")[0]["DOI"] == "10.1234/x"


@pytest.mark.parametrize("tool", ["runtime", "methods", "audit", "review", "watch", "challenge", "split-audit",
                                  "red-team", "crosscheck"])
def test_commands_available(tool, tmp_path):
    subprocess.check_call([sys.executable, str(Path(bra_audit.__file__).with_name("bra.py")),
                           tool, "--help"], cwd=tmp_path)


def test_optional_validation_integration(tmp_path):
    root = make_project(tmp_path)
    doc = {"families": [{"id": "a", "planned": ["h"], "method": "BH", "included": [], "applied": "BH"}]}
    (root / "bra/split-audit.json").write_text(json.dumps(doc))
    result = bra_audit.audit(root)
    assert "families" in result["checked"]
    assert any("omitted" in b for b in result["blockers"])


def test_source_check(tmp_path):
    import bra_claims
    path = tmp_path / "x.json"
    path.write_text('{"a/b":[1.001], "true":true}')
    assert bra_claims.match(path, "/a~1b/0", "1.0010") == "matched"
    assert bra_claims.match(path, "/a~1b/0", "1.00") == "mismatch"
    assert bra_claims.match(path, "/a~1b/1", 1) == "missing"
    assert bra_claims.match(path, "true", 1) == "mismatch"
    assert bra_claims.match(path, None, 1) == "manual"
    path.write_text('{"a":1,"a":2}')
    assert bra_claims.match(path, "a", 1) == "invalid"


def test_keyed_upsert_and_batch(tmp_path):
    from test_bra import receipt_project, run_script, OK_SCRIPT
    import bra_registry as registry
    root = receipt_project(tmp_path)
    script = "scripts/a.py"
    (root / script).write_text(OK_SCRIPT)
    assert run_script(root, script).returncode == 0
    args = ["--script", script, "--source-file", "Reports/de.json", "--source-key", "cd8", "--value"]
    registry.preflight("upsert", args + ["1.2"], root)
    with pytest.raises(SystemExit, match="source value mismatch"):
        registry.preflight("upsert", args + ["1.3"], root)
    record = dict(script=script, source_file="Reports/de.json", source_key="cd8", value="1.2")
    (root / "batch.json").write_text(json.dumps([record, dict(record, value="2")]))
    with pytest.raises(SystemExit, match="source value mismatch"):
        registry.preflight("upsert-batch", ["--from", "batch.json"], root)


def test_cra_backend(tmp_path, monkeypatch):
    import os
    from test_bra import receipt_project, run_script, OK_SCRIPT, REG_TOOL, G
    backend = os.getenv("BRA_TEST_CRA_ROOT")
    if not backend:
        pytest.skip("set BRA_TEST_CRA_ROOT to a reviewed CRA checkout")
    monkeypatch.setenv("CRA_PLUGIN_ROOT", str(Path(backend).resolve()))
    root = receipt_project(tmp_path)
    script = "scripts/a.py"
    (root / script).write_text(OK_SCRIPT)
    assert run_script(root, script).returncode == 0
    cmd = [sys.executable, str(REG_TOOL), "--root", str(root)]
    subprocess.check_call(cmd + ["init"], cwd=root)
    args = ["upsert", "--id", "test.a", "--script", script, "--source-file", "Reports/de.json",
            "--source-key", "cd8", "--value"]
    subprocess.check_call(cmd + args + ["1.2"], cwd=root)
    assert subprocess.run(cmd + args + ["1.3"], cwd=root).returncode != 0
    assert float(G.load(root, G.REGISTRY)["results"]["test.a"]["current"]["value"]) == 1.2
    assert bra_review.snapshot(root, [script], ["test.a"])["claims"]["test.a"]["script"] == script
    entry = dict(id="test.b", value=1.2, script=script, source_file="Reports/de.json", source_key="cd8")
    batch = root / "entries.json"
    batch.write_text(json.dumps({"entries": [entry, dict(entry, id="test.c", unknown=True)]}))
    batch_cmd = cmd + ["upsert-batch", "--from=entries.json"]
    assert subprocess.run(batch_cmd, cwd=root).returncode != 0
    assert "test.b" not in G.load(root, G.REGISTRY)["results"]
    batch.write_text(json.dumps({"entries": [entry]}))
    subprocess.check_call(batch_cmd, cwd=root)
    assert G.load(root, G.REGISTRY)["results"]["test.b"]["current"]["value"] == 1.2


def test_no_abbreviations_or_duplicate_keys(tmp_path):
    import bra_registry as registry
    import bra_claims
    for flag in ("--val=5", "--s", "--scr", "--source-f", "--r", "--fr"):
        with pytest.raises(SystemExit):
            registry._dispatch(tmp_path, "upsert", [flag])
    src = tmp_path / "bad.json"
    src.write_text('[{"value":1,"value":2}]')
    with pytest.raises(SystemExit, match="duplicate JSON key"):
        registry._results_in("upsert-batch", ["--from", str(src)], tmp_path)
    src.write_text('{"a":1,"/a":2,"b":true}')
    assert bra_claims.match(src, "/a", "1_") == "mismatch"
    assert bra_claims.match(src, "/a", 1) == "matched"
    assert bra_claims.match(src, "/~1a", 2) == "matched"
    assert bra_claims.match(src, "b", "true") == "matched"
    assert bra_claims.match(src, [], 1) == "invalid"
