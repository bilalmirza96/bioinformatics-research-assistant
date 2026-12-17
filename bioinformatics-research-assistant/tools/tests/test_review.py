import json
import os
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bra_review as r


@pytest.fixture
def review(tmp_path, capsys):
    (tmp_path / "report").write_text("old")
    head = None

    def call(action, actor="reader", *args, ok=True, pin=None):
        nonlocal head
        argv = [action, "--root", str(tmp_path), "--id", "test", "--actor", actor, *args]
        if action == "open":
            argv += ["--file", "report", "--reviewer", "Reader"]
        elif action != "status" or pin:
            argv += ["--head", pin or head or ""]
        if action in {"fix", "verify", "find", "sign"}:
            argv += ["--note", "Checked report"]
        code = r.main(argv)
        result = json.loads(capsys.readouterr().out)
        assert code == int(not ok), result
        if ok:
            head = result["head"]
        return result

    return call


def test_review_lifecycle(review, tmp_path):
    review("open", "READER", ok=False)
    h = review("open", "owner")["head"]
    review("status", ok=False)
    review("sign", "owner", ok=False)
    review("find", "reader", "--issue", "q")
    review("find", "reader", "--issue", "z", pin=h, ok=False)
    review("sign", ok=False)
    review("verify", "reader", "--issue", "q", ok=False)
    review("fix", "owner", "--issue", "q", ok=False)
    (tmp_path / "report").write_text("new")
    review("fix", "owner", "--issue", "q")
    (tmp_path / "report").write_text("old")
    review("fix", "owner", "--issue", "q", ok=False)
    (tmp_path / "report").write_text("new")
    review("find", "reader", "--issue", "later")
    review("fix", "owner", "--issue", "later", ok=False)
    review("verify", "owner", "--issue", "q", ok=False)
    review("verify", "reader", "--issue", "q")
    review("find", "reader", "--issue", "z")
    (tmp_path / "report").write_text("redone")
    review("fix", "owner", "--issue", "z")
    review("fix", "owner", "--issue", "later")
    review("verify", "reader", "--issue", "later")
    review("verify", "reader", "--issue", "z")
    review("sign", ok=False)
    review("verify", "reader", "--issue", "q")
    signed = review("sign")
    review("status", pin=signed["head"])
    (tmp_path / "report").write_text("drift")
    assert review("status", ok=False)["state"] == "stale"


def test_history(review, tmp_path):
    review("open", "owner", "--file", "../outside", ok=False)
    review("open", "owner")
    review("sign")
    event = tmp_path / "bra/reviews/test/000000.json"
    event.write_text(event.read_text().replace("owner", "other"))
    review("status", ok=False)


def test_claim(review, tmp_path):
    for folder in ("Reports", "scripts", "bra/runs"):
        (tmp_path / folder).mkdir(parents=True)
    script = tmp_path / "scripts/a.py"
    script.write_text("pass")
    source = tmp_path / "Reports/a.json"
    source.write_text("5")
    cur = dict(value=5, script="scripts/a.py", source_file="Reports/a.json")
    registry = tmp_path / r.gate.REGISTRY
    registry.write_text(json.dumps(dict(results={"x": dict(current=cur)})))
    receipt = dict(id="x", end_utc="2026-12-15T00:00:00Z", script=cur["script"], script_sha256=r.gate.sha256(script),
                   exit_status=0, outputs=[dict(path=cur["source_file"], sha256=r.gate.sha256(source))])
    review("open", "owner", "--claim", "x", ok=False)
    run = tmp_path / "bra/runs/x.json"
    run.write_text(json.dumps(receipt))
    review("open", "owner", "--claim", "x")
    review("sign")
    review("status")
    bad = run.with_name("truncated.json")
    bad.write_text("{")
    review("status", ok=False)
    bad.unlink()
    st = source.stat()
    source.write_text("7")
    os.utime(source, ns=(st.st_atime_ns, st.st_mtime_ns))
    review("status", ok=False)
    source.write_text("5")
    registry.write_text(registry.read_text().replace("5", "8"))
    assert review("status", ok=False)["state"] == "stale"
