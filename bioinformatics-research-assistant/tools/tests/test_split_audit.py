import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bra_split_audit as validation


@pytest.fixture
def doc():
    return dict(patients={"p":"A", "q":"B", "r":"A"}, steps=["scale"], folds=[
        dict(id="1", unit="study", train=["p"], test=["q"], fit={"scale":["p"]}),
        dict(id="2", unit="study", train=["q"], test=["p"], fit={"scale":["q"]})],
        families=[dict(id="F", method="BH", planned=["a","b"], applied="BH", included=["b","a"])])


def test_valid_cv_and_optional_sections(doc):
    assert not validation.audit(doc)["findings"]
    assert validation.audit({"families":doc.pop("families")})["checked"] == ["families"]
    assert validation.audit(doc)["checked"] == ["splits_and_preprocessing"]
    doc["folds"][0].update(unit="patient", test=["r"])
    assert not validation.audit(doc)["findings"]


@pytest.mark.parametrize("change,expected", [
    ({"test":["p"]}, "patient overlap"), ({"test":["r"]}, "study overlap"),
    ({"fit":{"scale":["q"]}}, "outside training"), ({"fit":{}}, "declared steps")])
def test_leakage(doc, change, expected):
    doc["folds"][0].update(change)
    assert any(expected in x for x in validation.audit(doc)["findings"])


@pytest.mark.parametrize("field,value", [("external_patients","q"), ("external_studies","B")])
def test_external(doc, field, value):
    doc[field] = [value]
    assert validation.audit(doc)["findings"] == ["2: external holdout in training"]


def test_adjustment(doc):
    doc["families"][0].update(included=["a","c"], applied="Holm")
    issues = validation.audit(doc)["findings"]
    assert len(issues) == 2 and "1 omitted and 1 unplanned" in issues[-1]


def test_invalid(doc):
    for item in [{}, {"folds":[]}, {"families":[]}, dict(doc, steps=["x","x"]),
                 dict(doc, patients={"p":"A"}), dict(doc, folds=doc["folds"] * 2)]:
        with pytest.raises(ValueError):
            validation.audit(item)


def test_cli(tmp_path, doc, capsys):
    args = ["--root", str(tmp_path)]
    assert validation.main(args) == 2
    path = tmp_path / "bra/split-audit.json"
    path.parent.mkdir()
    path.write_text('{"families":[],"families":[]}')
    assert validation.main(args) == 2
    path.write_text(json.dumps(doc))
    assert validation.main(args) == 0
    doc["families"][0]["included"] = []
    path.write_text(json.dumps(doc))
    assert validation.main(args) == 1
