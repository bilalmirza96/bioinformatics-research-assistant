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


def genomic_review(cell_ids, donors, labels, sources, rna_calls=None):
    """Join independently curated same-cell observations. Missing DNA never implies host."""
    ids, donors, labels = map(list, (cell_ids, donors, labels))
    if (
        not ids
        or len(ids) != len(set(ids))
        or len(ids) != len(donors)
        or len(ids) != len(labels)
        or any(not isinstance(v, str) or not v.strip() for v in ids + donors + labels)
    ):
        raise ValueError(
            "Expected unique study-qualified cell IDs and aligned donor and population IDs"
        )
    calls = list(rna_calls) if rna_calls is not None else ["withheld"] * len(ids)
    if len(calls) != len(ids) or set(calls) - {"malignant", "normal", "withheld"}:
        raise ValueError(
            "RNA candidates must explicitly distinguish withheld predictions"
        )
    owner = dict(zip(ids, donors))
    observations = defaultdict(set)
    pins = {}
    for source in sources:
        method = source["assay"]
        if method not in ("paired_scDNA", "paired_targeted_genotype"):
            raise ValueError(
                "RNA inference and bulk evidence cannot establish same-cell genomic support"
            )
        rows = source["rows"]
        pin = digest(rows)
        if source["sha256"] != pin or pin in pins or not rows:
            raise ValueError("Changed, duplicated or empty evidence")
        origin = source["origin"]
        if not isinstance(origin, str) or not origin.strip():
            raise ValueError("Record the original assay and comparator definition")
        pins[pin] = dict(assay=method, origin=origin)
        seen = set()
        for row in rows:
            cell = row["cell"]
            if cell in seen or cell not in owner or row["donor"] != owner[cell]:
                raise ValueError("Duplicate, unmatched or cross-donor evidence")
            seen.add(cell)
            state = row["evidence"]
            if state not in (
                "tumor_clone",
                "host_control",
                "precursor",
                "multihit_clone",
                "unresolved",
            ):
                raise ValueError(
                    "Expected curated evidence, never infer host from a missing variant"
                )
            if row.get("qc_pass") is True and state != "unresolved":
                observations[cell].add(state)
    result = []
    by_population = defaultdict(Counter)
    for cell, population, call in zip(ids, labels, calls):
        values = observations[cell]
        state = "conflict" if len(values) > 1 else next(iter(values), "unresolved")
        discordant = (state, call) in {
            ("tumor_clone", "normal"),
            ("host_control", "malignant"),
        }
        result.append(dict(evidence=state, rna_discordance=discordant))
        by_population[population][state] += 1
        if discordant:
            by_population[population]["rna_discordance"] += 1
    return result, dict(
        sources=pins,
        populations=dict(by_population),
        cell_order=digest(ids),
        observations_sha256=digest(result),
        rna_sha256=digest(calls),
        automatic_assignment=False,
        limits="Curated genomic support only. Review assay QC, specificity and discordance. No diagnosis.",
    )


def bound_genomics(entry, *, cell_ids, donor_ids, labels, sources, rna_calls=None):
    """Bind the evidence to the original neutral populations without reading any expression scores."""
    import hashlib

    if digest(entry["payload"]) != entry["sha256"]:
        raise ValueError("Modified discovery binding")
    f = entry["payload"]["findings"]
    ids, donors, labels = map(list, (cell_ids, donor_ids, labels))
    if (
        f.get("cell_order") != digest(ids)
        or f.get("donor_order") != digest(donors)
        or f.get("population_sha256")
        != hashlib.sha256("\n".join(labels).encode()).hexdigest()
    ):
        raise ValueError(
            "Genomic review needs the original frozen cell, donor and population binding"
        )
    return genomic_review(ids, donors, labels, sources, rna_calls)[1]


def profile_concordance(single, bulk):
    """Compare DNA profiles on one shared set of bins. Never infer cell status."""
    import numpy as np
    import pandas as pd
    from scipy.stats import spearmanr

    for frame in (single, bulk):
        if not frame.index.is_unique or not frame.columns.is_unique or frame.empty:
            raise ValueError("Expected unique genomic intervals and donor columns")
        if any(not isinstance(k, str) or not k.strip() for k in frame.columns):
            raise ValueError("Missing patient IDs")
    if set(single.columns) != set(bulk.columns) or len(single.columns) < 2:
        raise ValueError("Match donors and include unrelated controls")
    n = len(single.columns)
    pairs = pd.concat([single, bulk[single.columns]], axis=1, join="inner").dropna()
    if (
        len(pairs) < 3
        or not np.isfinite(pairs.values).all()
        or (pairs.nunique() < 2).any()
    ):
        raise ValueError("Insufficient variable shared DNA profiles")
    matrix = spearmanr(pairs.values, axis=0).statistic[:n, n:]
    same = matrix.diagonal().copy()
    np.fill_diagonal(matrix, -np.inf)
    best = matrix.max(axis=1)
    return dict(
        scope="patient_profile_only",
        automatic_assignment=False,
        patients=n,
        shared_bins=len(pairs),
        strict_first=int((same > best).sum()),
        ties=int((same == best).sum()),
        median_paired_rho=float(np.median(same)),
        median_best_unrelated_rho=float(np.median(best)),
        median_paired_margin=float(np.median(same - best)),
    )
