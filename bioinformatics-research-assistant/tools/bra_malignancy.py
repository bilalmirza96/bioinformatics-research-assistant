"""Audit explicit malignant calls separately from withheld lineage assignments."""

from collections import Counter, defaultdict
from statistics import mean
from bra_records import digest


def evaluate_binary(record, cell_ids, donors, comparison):
    """Report both donor- and cell-weighted results, including abstentions."""
    data = record["payload"]
    ids, donors, comparison = map(list, (cell_ids, donors, comparison))
    if digest(data) != record["sha256"] or data["cell_order"] != digest(ids):
        raise ValueError("Frozen evidence or cell order changed")
    predicted = data["candidates"]
    if (
        not ids
        or len(set(ids)) != len(ids)
        or any(len(x) != len(ids) for x in (predicted, donors, comparison))
    ):
        raise ValueError("Align unique cell IDs, predictions, donors and comparators")
    if any(not isinstance(v, str) or not v.strip() for v in ids + donors):
        raise ValueError("Missing cell or donor ID")
    if set(data["training_donors"]) & set(donors):
        raise ValueError("Training and test donors overlap")
    classes = {"malignant", "normal"}
    if set(predicted) - classes - {"withheld"} or set(comparison) - classes - {
        "unknown"
    }:
        raise ValueError(
            "Use explicit binary predictions. OUT is not a malignancy call."
        )
    counts = defaultdict(Counter)
    for donor, ref, call in zip(donors, comparison, predicted):
        counts[donor, ref][call] += 1
    rows = []
    rates = {}
    for ref in ("malignant", "normal", "unknown"):
        group = []
        for (donor, label), c in sorted(counts.items()):
            if label != ref:
                continue
            n = sum(c.values())
            row = dict(
                donor=donor,
                comparator=ref,
                cells=n,
                malignant=c["malignant"],
                normal=c["normal"],
                withheld=c["withheld"],
            )
            rows.append(row)
            group.append(row)
        n = sum(r["cells"] for r in group)
        rates[ref] = dict(
            cells=n, donors=len(group), withheld=sum(r["withheld"] for r in group)
        )
        if ref != "unknown":
            rates[ref].update(
                cell_recovery=sum(r[ref] for r in group) / n if n else None,
                donor_recovery=mean(r[ref] / r["cells"] for r in group) if n else None,
            )
    return dict(
        source=record["sha256"], by_donor=rows, rates=rates, automatic_adoption=False
    )
