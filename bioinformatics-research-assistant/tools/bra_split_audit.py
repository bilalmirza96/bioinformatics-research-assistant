"""Check declared study and patient splits, preprocessing and hypothesis coverage.

Run python3 tools/bra.py split-audit --root PROJECT. Supply PROJECT/bra/split-audit.json.
Use either or both sections below. Omit the three split keys together to audit
families alone. All IDs are nonempty trimmed strings. Arrays of IDs are unique.

{
  "patients": {"P1":"study1","P2":"study2"},
  "steps": ["scale"],
  "folds": [{"id":"1","unit":"study","train":["P1"],"test":["P2"],
             "fit":{"scale":["P1"]}}],
  "families": [{"id":"primary","method":"BH","planned":["H1","H2"],
                "applied":"BH","included":["H1","H2"]}]
}

patients maps stable pseudonymous patient IDs to study IDs. Resolve aliases
across studies first. Fold unit is patient or study. A patient can participate
in different CV folds. Use optional top-level external_patients or
external_studies arrays to reserve permanent test subjects across all folds.
Include every learned step in steps (an empty list declares none). Each fit
maps those steps to actual nonempty patient ID lists used to fit the step.
Use one family per planned adjustment, with a unique family ID, planned method,
actual applied method, planned hypothesis IDs and IDs included in adjustment.
Exit 0 means declarations agree, 1 indicates inconsistencies, 2 indicates absent
or invalid input. This cannot verify identity crosswalks, unreported operations,
the appropriateness of an adjustment or corrected values. No files are changed.
"""
import argparse
import json
from pathlib import Path


def unique_object(items):
    obj = dict(items)
    if len(obj) != len(items):
        raise ValueError("duplicate JSON key")
    return obj


def fields(value, required, optional=()):
    if not isinstance(value, dict) or not set(required) <= value.keys() <= set(required) | set(optional):
        raise ValueError("expected object with fields " + ", ".join(required))


def label(value):
    if not isinstance(value, str) or not value or value.strip() != value:
        raise ValueError("IDs and methods must be nonempty trimmed strings")
    return value


def ids(values, empty=False):
    if not isinstance(values, list) or (not empty and not values):
        raise ValueError("expected an array of identifiers")
    result = {label(v) for v in values}
    if len(result) != len(values):
        raise ValueError("duplicate identifier in an array")
    return result


def records(items, keys):
    if not isinstance(items, list) or not items:
        raise ValueError("expected a nonempty array of records")
    seen = set()
    for row in items:
        fields(row, keys)
        name = label(row["id"])
        if name in seen:
            raise ValueError("repeated fold or family ID")
        seen.add(name)
        yield name, row


def audit(doc):
    split = {"patients", "steps", "folds", "external_patients", "external_studies"}
    fields(doc, (), split | {"families"})
    if not doc:
        raise ValueError("no audit sections supplied")
    problems = []
    checked = []
    if split.intersection(doc):
        fields(doc, ("patients", "steps", "folds"), ("external_patients", "external_studies", "families"))
        patients = doc["patients"]
        if not isinstance(patients, dict) or not patients:
            raise ValueError("expected patient to study mapping")
        studies = {label(person): label(study) for person, study in patients.items()}
        steps = ids(doc["steps"], empty=True)
        external = ids(doc.get("external_patients", []), empty=True)
        reserved = ids(doc.get("external_studies", []), empty=True)
        if external - studies.keys() or reserved - set(studies.values()):
            raise ValueError("unmapped external patient or study")
        external.update(p for p, s in studies.items() if s in reserved)
        for name, fold in records(doc["folds"], ("id", "unit", "train", "test", "fit")):
            train, test = ids(fold["train"]), ids(fold["test"])
            if (train | test) - studies.keys():
                raise ValueError("unmapped patient in fold")
            if fold["unit"] not in ("patient", "study"):
                raise ValueError("unit must be patient or study")
            if train & test:
                problems.append(f"{name}: patient overlap between train and test")
            if external & train:
                problems.append(f"{name}: external holdout in training")
            if fold["unit"] == "study" and set(map(studies.get, train)) & set(map(studies.get, test)):
                problems.append(f"{name}: study overlap between train and test")
            fit = fold["fit"]
            if not isinstance(fit, dict):
                raise ValueError("fit must be an object")
            if set(fit) != steps:
                problems.append(f"{name}: fit records differ from declared steps")
            for step, used in fit.items():
                if ids(used) - train:
                    problems.append(f"{name}: {label(step)} fitted outside training")
        checked.append("splits_and_preprocessing")
    if "families" in doc:
        for name, family in records(doc["families"], ("id", "method", "planned", "applied", "included")):
            if label(family["method"]) != label(family["applied"]):
                problems.append(f"{name}: adjustment differs from plan")
            planned, used = ids(family["planned"]), ids(family["included"], empty=True)
            if planned != used:
                problems.append(f"{name}: {len(planned - used)} omitted and {len(used - planned)} unplanned hypotheses")
        checked.append("families")
    return {"checked": checked, "findings": problems, "scope": "declaration consistency only"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        path = args.root.expanduser() / "bra/split-audit.json"
        report = audit(json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object))
    except (OSError, ValueError, RecursionError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    print(json.dumps(report, indent=2))
    return int(bool(report["findings"]))


if __name__ == "__main__":
    raise SystemExit(main())
