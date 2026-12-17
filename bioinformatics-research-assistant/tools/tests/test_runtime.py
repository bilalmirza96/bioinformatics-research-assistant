import json
import os
from pathlib import Path
import sys
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bra_runtime as rt


def test_plan(tmp_path, monkeypatch):
    monkeypatch.setattr(rt, "memory", lambda: 100)
    assert rt.plan(tmp_path, 2, 3, 2, 8, 0)["matrix_bytes"] == 96
    assert len(rt.plan(tmp_path, 3, 3, 2, 8, 10**24)["issues"]) == 2
    monkeypatch.setattr(rt, "memory", lambda: None)
    assert rt.plan(tmp_path, 1, 1, 1, 1, 0)["issues"]
    with pytest.raises(ValueError):
        rt.plan(tmp_path, 0, 1, 1, 1, 0)


def test_snapshot(tmp_path, monkeypatch):
    monkeypatch.setattr(rt.importlib.metadata, "distributions", lambda: [])
    req = tmp_path / "requirements.txt"
    req.write_text("pkg")
    baseline = tmp_path / "baseline.json"
    baseline.write_text(json.dumps(rt.snapshot(tmp_path)))
    assert not rt.snapshot(tmp_path, baseline)["issues"]
    req.unlink()
    assert rt.snapshot(tmp_path, baseline)["changed"] == ["files/requirements.txt"]


@pytest.fixture
def run(tmp_path):
    names = ["scripts/a.py", "bra/runs/a.log", "bra/design.json", "data/raw", "results/out"]
    for name in names:
        p = tmp_path / name
        p.parent.mkdir(exist_ok=True, parents=True)
        p.write_text("abc")
    h = rt.digest(p)
    context = {}
    for name in (*rt.gate.APPROVED_FILES, *rt.gate.QUESTION_APPROVED_FILES, rt.gate.APPROVAL, rt.gate.QUESTION_APPROVAL):
        (tmp_path / name).parent.mkdir(exist_ok=True)
        (tmp_path / name).write_text("abc")
        context[name] = h
    intake = tmp_path / "bra/intake.json"
    intake.write_text(json.dumps({"datasets": [{"raw_files": [{"path": names[3], "sha256": h}]}]}))
    context["bra/intake.json"] = rt.digest(intake)
    r = dict(id="a", script=names[0], script_sha256=h, log=names[1], log_sha256=h,
             context_sha256=context, inputs=[dict(path=names[3], sha256=h, matches_intake=True)],
             outputs=[dict(path=names[4], sha256=h)], status="success", exit_status=0, end_utc="2026-01-01T00:00:01Z")
    (tmp_path / "bra/runs/a.json").write_text(json.dumps(r))
    return tmp_path, r


@pytest.mark.parametrize("name", ["scripts/a.py", "bra/runs/a.log", "bra/design.json", "data/raw", "results/out"])
def test_drift(run, name):
    root, r = run
    assert not rt.audit(root, r["script"])["issues"]
    p = root / name
    st = p.stat()
    p.write_text("xyz")
    os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns))
    assert rt.audit(root, r["script"])["issues"]


@pytest.mark.parametrize("status", ["failed", "running"])
def test_no_fallback(run, status):
    root, r = run
    r.update(status=status, exit_status=None, id="b", end_utc="2026-01-01T00:00:02Z")
    (root / "bra/runs/b.json").write_text(json.dumps(r))
    assert rt.audit(root, r["script"])["issues"]


def test_refuse_symlink_and_corrupt_receipt(run):
    root, r = run
    out = root / "results/out"
    out.unlink()
    out.symlink_to(root / "scripts/a.py")
    assert rt.audit(root, r["script"])["issues"]
    (root / "bra/runs/b.json").write_text("{")
    assert rt.main(["audit", "--root", str(root), "--script", r["script"]]) == 1


def test_audit_context_and_time(run):
    root, r = run
    (root / "bra/contrast.json").write_text("{}")
    assert rt.audit(root, r["script"])["issues"]
    (root / "bra/contrast.json").unlink()
    del r["context_sha256"]["bra/design.json"]
    (root / "bra/runs/a.json").write_text(json.dumps(r))
    assert rt.audit(root, r["script"])["issues"]
    r.update(id="b", end_utc="0", status="failed")
    (root / "bra/runs/b.json").write_text(json.dumps(r))
    assert rt.main(["audit", "--root", str(root), "--script", r["script"]]) == 1


def test_audit_input_coverage(run):
    root, r = run
    r["inputs"].append(r["inputs"][0])
    (root / "bra/runs/a.json").write_text(json.dumps(r))
    assert "input list differs from intake" in rt.audit(root, r["script"])["issues"]
