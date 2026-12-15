"""Challenge evaluator behavior, including abstention and parser failures."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
from evaluation import challenge as suite


def test_public_regression():
    cases, key = suite.public()
    assert len(key) == len(cases)
    results = suite.score(suite.predict(cases), key)
    assert not results["failures"]
    assert all(group["total"] for group in results["counts"].values())


def test_no_credit_for_crashes_unrelated_blocks_or_blanket_rejection():
    rows = {"a": {"error": "ValueError"}, "b": {"hard": ["S3"]}, "c": {"hard": ["S3"]}}
    key = {"a": "block", "b": "S5", "c": "allow"}
    assert suite.score(rows, key)["failures"] == list(rows)
    with pytest.raises(ValueError):
        suite.score(rows, {"a": "block"})
    with pytest.raises(ValueError):
        suite.predict([{"id": "a"}, {"id": "a"}])


def test_external_cli(tmp_path):
    def run(*args):
        return subprocess.run([sys.executable, str(TOOLS / "evaluation/challenge.py"), *args],
                              cwd=tmp_path, capture_output=True, text=True)

    cases, predictions, key = [tmp_path / name for name in ("cases", "predictions", "key")]
    cases.write_text(json.dumps([{"id": "masked", "kind": "lint",
                                  "text": "raise RuntimeError('never run')"}]))
    raw = run("--cases", cases)
    assert raw.returncode == 0 and "never run" not in raw.stdout
    assert "counts" not in json.loads(raw.stdout)
    predictions.write_text(raw.stdout)
    truth = {"cases_sha256": "wrong", "answers": {"masked": "allow"}}
    key.write_text(json.dumps(truth))
    assert run("--score", predictions, "--key", key).returncode == 2
    truth["cases_sha256"] = json.loads(raw.stdout)["cases_sha256"]
    key.write_text(json.dumps(truth))
    assert run("--score", predictions, "--key", key).returncode == 0
    truth["answers"]["masked"] = "block"
    key.write_text(json.dumps(truth))
    failed = run("--score", predictions, "--key", key)
    assert failed.returncode == 1 and json.loads(failed.stdout)["failures"] == ["masked"]


def test_duplicate_key(tmp_path):
    path = tmp_path / "key"
    path.write_text('{"answers":{"a":"block","a":"allow"}}')
    with pytest.raises(ValueError, match="Repeated"):
        suite.load_json(path)
