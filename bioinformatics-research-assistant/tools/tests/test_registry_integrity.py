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


def test_concurrent_and_offline(tmp_path, monkeypatch):
    root = project(tmp_path)
    with registry._project_lock(root):
        # A run never waits for the registry lock (lead author, 2026-12-17: runs go in parallel).
        assert run_script(root, SCRIPT).returncode == 0
        # A registry call waits for it, then gives up after BRA_LOCK_WAIT seconds.
        monkeypatch.setenv("BRA_LOCK_WAIT", "0.5")
        with pytest.raises(SystemExit, match="cannot lock project"):
            registry.main(["--root", str(root), "render"])
    for p in (root / G.RUNS_DIR).glob("*"):
        if p.is_file():
            p.unlink()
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


def test_parallel_runs_record_each_other(tmp_path):
    import os, subprocess, sys
    root = project(tmp_path)
    slow = "scripts/04_slow.py"
    (root / slow).write_text(OK_SCRIPT + "import time\ntime.sleep(3)\n")
    (root / SCRIPT).write_text(OK_SCRIPT + "import time\ntime.sleep(3)\n")
    tool = registry.__file__
    procs = [subprocess.Popen([sys.executable, tool, "--root", str(root), "run", s],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=root,
                              env={**os.environ, "BRA_PYTHON": sys.executable}) for s in (SCRIPT, slow)]
    assert [p.wait() for p in procs] == [0, 0]
    recs = {r["script"]: r for r in G.load_receipts(root)}
    assert recs[SCRIPT]["status"] == recs[slow]["status"] == "success"
    assert recs[slow]["id"] in recs[SCRIPT]["concurrent_runs"]
    assert recs[SCRIPT]["id"] in recs[slow]["concurrent_runs"]
    assert "outputs_note" in recs[SCRIPT]


def test_unit_suffixed_receipt_copy_is_read_not_damaged(tmp_path):
    # Same-second runs per lineage share a run id; projects keep them as <id>_<Unit>.json (2026-12-17).
    root = project(tmp_path)
    assert run_script(root, SCRIPT).returncode == 0
    runs = root / G.RUNS_DIR
    rec = G.load_receipts(root)[-1]
    _copy_receipt(runs, rec, "Nerve", argv=list(rec.get("argv") or []) + ["--lineage", "Nerve"])
    assert "damaged receipt" not in upsert(root, SCRIPT).stderr
    assert G.receipt_name_ok(f"{rec['id']}_Nerve", rec["id"])
    assert not G.receipt_name_ok(f"{rec['id']}_", rec["id"])
    assert not G.receipt_name_ok(f"{rec['id']}-x", rec["id"])
    assert not G.receipt_name_ok("other_Nerve", rec["id"])
    (runs / f"{rec['id']}_Mural.json").write_text("{")
    assert "damaged receipt" in upsert(root, SCRIPT).stderr


def _copy_receipt(runs, rec, suffix, **change):
    import json as _json
    r = dict(rec)
    r.update(change)
    (runs / f"{rec['id']}_{suffix}.json").write_text(_json.dumps(r))


def test_suffix_must_name_a_unit_in_the_receipt_command(tmp_path):
    root = project(tmp_path)
    assert run_script(root, SCRIPT).returncode == 0
    runs = root / G.RUNS_DIR
    rec = G.load_receipts(root)[-1]
    _copy_receipt(runs, rec, "Nerve", argv=list(rec.get("argv") or []) + ["--lineage", "Nerve"])
    assert "damaged receipt" not in upsert(root, SCRIPT).stderr
    _copy_receipt(runs, rec, "Mural")  # Mural is not in its command
    assert "damaged receipt" in upsert(root, SCRIPT).stderr


def test_identical_copy_counts_once(tmp_path):
    root = project(tmp_path)
    assert run_script(root, SCRIPT).returncode == 0
    runs = root / G.RUNS_DIR
    rec = G.load_receipts(root)[-1]
    _copy_receipt(runs, rec, "Fibroblast", argv=list(rec.get("argv") or []) + ["Fibroblast"])
    (runs / f"{rec['id']}.json").write_text((runs / f"{rec['id']}_Fibroblast.json").read_text())
    assert len([r for r in G.load_receipts(root, strict=True) if r["id"] == rec["id"]]) == 1


def test_conflicting_same_id_receipts_are_ambiguous_in_both_orders(tmp_path):
    root = project(tmp_path)
    assert run_script(root, SCRIPT).returncode == 0
    runs = root / G.RUNS_DIR
    rec = G.load_receipts(root)[-1]
    argv = list(rec.get("argv") or [])
    for first, second in (("Aa", "Zz"), ("Zz", "Aa")):
        for f in runs.glob(f"{rec['id']}_*.json"):
            f.unlink()
        _copy_receipt(runs, rec, first, argv=argv + [first], status="success")
        _copy_receipt(runs, rec, second, argv=argv + [second], exit_status=1, status="failed")
        assert "Ambiguous receipts" in upsert(root, SCRIPT).stderr


def test_same_id_receipts_with_different_end_times_pick_the_later(tmp_path):
    root = project(tmp_path)
    assert run_script(root, SCRIPT).returncode == 0
    runs = root / G.RUNS_DIR
    rec = G.load_receipts(root)[-1]
    argv = list(rec.get("argv") or [])
    for f in runs.glob(f"{rec['id']}*.json"):
        f.unlink()
    for name, end in (("Zz", "2000-01-01T00:00:00Z"), ("Aa", "2099-01-01T00:00:00Z")):
        _copy_receipt(runs, rec, name, argv=argv + [name], end_utc=end)
    mine = [r for r in G.load_receipts(root, strict=True) if r["id"] == rec["id"]]
    assert mine[-1]["end_utc"].startswith("2099")
