"""Exercise the real CLI in synthetic project directories without a CRA backend."""
import json
import pytest
from test_bra import G, OK_SCRIPT, receipt_project, run_script, upsert
import bra_registry as registry

SCRIPT = "scripts/03_de.py"


def project(tmp_path, code=OK_SCRIPT):
    root = receipt_project(tmp_path)
    (root / SCRIPT).write_text(code)
    return root


def test_bind_run_context(tmp_path):
    root = project(tmp_path)
    assert run_script(root, SCRIPT).returncode == 0
    rec = G.load_receipts(root)[-1]
    assert rec["context_sha256"][G.APPROVAL] == G.sha256(root / G.APPROVAL)
    assert rec["log_sha256"] == G.sha256(root / rec["log"])
    assert "was not written" in upsert(root, SCRIPT, "other.json").stderr
    with (root / G.APPROVAL).open("a") as f:
        f.write(" ")
    assert "changed run context" in upsert(root, SCRIPT).stderr


def test_midrun_drift(tmp_path):
    root = project(tmp_path, OK_SCRIPT + "open('bra/design.json', 'a').write(' ')\n")
    assert run_script(root, SCRIPT).returncode == 125
    assert G.load_receipts(root)[-1]["status"] == "failed"


def test_concurrent_and_offline(tmp_path):
    root = project(tmp_path)
    with registry._project_lock(root):
        assert "cannot lock project" in run_script(root, SCRIPT).stderr
    (root / "data/raw/counts.h5").unlink()
    assert "missing or changed raw input" in run_script(root, SCRIPT).stderr
    assert not G.load_receipts(root)


def test_launch_failure(tmp_path, monkeypatch):
    root = project(tmp_path)
    monkeypatch.setenv("BRA_PYTHON", str(root / "missing"))
    assert registry.cmd_run(root, [SCRIPT]) == 126
    assert G.load_receipts(root)[-1]["exit_status"] == 126


def test_bad_registration_payload(tmp_path):
    root = project(tmp_path)
    (root / "bad.json").write_text(json.dumps({"key": "value"}))
    for cmd, args, error in [
        ("upsert-batch", ["--from=bad.json"], "nonempty JSON list"),
        ("upsert", ["--script", SCRIPT, "--script=x"], "duplicate"),
        ("render", ["--registry=x"], "do not pass"),
    ]:
        with pytest.raises(SystemExit, match=error):
            registry.main(["--root", str(root), cmd, *args])


def test_missing_input_and_changed_log_block_registration(tmp_path):
    root = project(tmp_path)
    assert run_script(root, SCRIPT).returncode == 0
    rec = G.load_receipts(root)[-1]
    (root / rec["log"]).write_text("changed")
    (root / "data/raw/counts.h5").unlink()
    error = upsert(root, SCRIPT).stderr
    assert "missing raw input" in error and "run log missing or changed" in error


def test_corrupt_receipt_never_falls_back_to_previous_success(tmp_path):
    root = project(tmp_path)
    assert run_script(root, SCRIPT).returncode == 0
    damaged = root / G.RUNS_DIR / "newer.json"
    for text in ("{", "{}", '{"id":"newer","script":"scripts/03_de.py","exit_status":0,"end_utc":"?"}'):
        damaged.write_text(text)
        assert "damaged receipt" in upsert(root, SCRIPT).stderr
