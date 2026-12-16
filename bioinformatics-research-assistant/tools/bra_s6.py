"""Post-freeze reference comparison only. Scanpy owns the gene-set scoring method."""

from collections import Counter
import hashlib
from importlib.metadata import version, PackageNotFoundError

from bra_records import digest
from bra_discovery import frozen, strings, symbol_map
from bra_independent import expression_binding
from bra_taxonomy_review import ORGANS, scope

OPTIONS = dict(
    ctrl_as_ref=False, ctrl_size=50, n_bins=25, random_state=42, use_raw=False
)


def status():
    info = dict(
        adapter="BRA S6 v3",
        method="scanpy.tl.score_genes",
        scope="Post-freeze human RNA comparison only",
        automatic_assignment=False,
    )
    try:
        info.update(version=version("scanpy"), status="installed_unverified")
    except PackageNotFoundError:
        info.update(
            status="dependency_missing",
            remedy="Use the validation Python environment with Scanpy.",
        )
    return info


def panels(reference, lineage, tissue, available):
    site = (tissue or "").strip().casefold()
    site = ORGANS.get(site, site)
    for name, block in reference["lineages"].items():
        for key, state in block["states"].items():
            code = key.split(".")[0]
            if lineage and lineage.casefold() not in (name.casefold(), code.casefold()):
                continue
            if code in ("MAL", "OUT"):
                continue
            fit = scope(key, site, reference)
            ranks = state.get("marker_evidence", {})
            exclude = set(ranks.get("D", [])) | set(ranks.get("X", []))
            anti = set(state.get("anti_genes", []))
            positive = set(state.get("genes", [])) | set(
                state.get("specific_genes", [])
            )
            conflict = anti & positive
            eligible = positive - exclude - conflict
            used = eligible & available
            core = used - set(ranks.get("C", []))
            specific = set(state.get("specific_genes", []))
            reason = None
            if fit not in ("matched", "unrestricted"):
                reason = "site_" + fit
            elif len(core) < 3:
                reason = "insufficient_genes"
            elif specific and not specific & core:
                reason = "missing_specific"
            yield (
                key,
                dict(
                    lineage=name,
                    kind=state.get("assign", "state"),
                    site=fit,
                    genes=sorted(used),
                    missing=sorted(eligible - available),
                    withheld=sorted(exclude | conflict),
                    contextual=sorted(used - core),
                    unreviewed=sorted(used - set().union(*ranks.values())),
                    countermarkers=sorted((anti - conflict - exclude) & available),
                    missing_countermarkers=sorted(anti - available),
                    gap=reason,
                ),
            )


# Activity is shared across lineages. Preserve each old score and test identity separately.
IDENTITY_CHECKS = {
    "DEN.CD1.cross_presenting": "DEN.CD1",
    "DEN.PDC.type1_ifn_producing": "DEN.PDC",
    "DEN.MRG.immunoregulatory_migratory": "DEN.MRG",
    "MYL.MON.classical_recruiting": "MYL.MON",
    "MYL.RTM.perivascular_interstitial": "MYL.RTM",
    "MYL.MDM.ifn1_antiviral": "MYL.MDM",
    "FIB.ACT.ifn_response": "FIB.ACT",
    "DEN.CD2.ifn_activated": "DEN.CD2",
    "END.CAP.lipid_transport": "END.CAP",
}


def identity_panels(reference, meta, available):
    result = {}
    for key, parent in IDENTITY_CHECKS.items():
        if key not in meta:
            continue
        state = reference["lineages"][meta[key]["lineage"]]["states"][key]
        anchor = reference.get("identity", {}).get(parent, {})
        panel = meta[key]
        panel["interpretation"] = (
            "Activity only. Review identity separately before naming a state."
        )
        if state.get("identity") != parent or not anchor.get("stage1_candidate"):
            panel["identity_gap"] = "missing_or_changed_parent"
            continue
        name = "identity::" + parent
        panel["identity_panel"] = name
        ranks = anchor.get("marker_evidence", {})
        blocked = set(anchor.get("anti_genes", [])) | set(panel["withheld"])
        for tier in ("C", "D", "X"):
            blocked.update(ranks.get(tier, []))
        original = set(anchor.get("genes", []))
        markers = original - blocked
        result[name] = dict(
            parent=parent,
            genes=sorted(markers & available),
            missing=sorted(markers - available),
            withheld=sorted(original & blocked),
            countermarkers=[],
            gap=None,
            kind="identity_context",
        )
    return result


# Frozen scikit-learn fit. Reproduce with tools/replay_dc.py in the repository.
DC_WEIGHTS = {
    "identity::DEN.CD2": 4.746368479449837,
    "identity::DEN.CD1": 1.3081162798986445,
    "identity::DEN.PDC": 2.907014955507141,
    "identity::DEN.MRG": 1.6685185520999932,
    "identity::MYL.MON": -1.6097213487070132,
    "identity::MYL.RTM": -2.1530963474186717,
    "identity::MYL.MDM": 0.41743333641934055,
}
DC_INTERCEPT = 1.127810175672682
DC_REFERENCE = "fff86748feee48aa0394f33583110ec752da7dd9736787c1c5cc1b57dc4e30c1"
DC_COLUMN = "contrast::DEN_vs_monocyte_macrophage"


def dc_comparison(frame, catalog_hash, tissue):
    """Frozen ranking only within a plausible DC vs mono/macrophage comparison."""
    info = dict(
        method="sklearn LogisticRegression",
        evidence="software_only",
        training=["Kim lung", "Zilionis lung"],
        automatic_assignment=False,
        interpretation="Higher favors DC among these alternatives only. Uncalibrated.",
    )
    missing = sorted(set(DC_WEIGHTS) - set(frame.columns))
    if missing:
        return dict(info, gap="missing_identity_panels", missing=missing)
    if catalog_hash != DC_REFERENCE:
        return dict(info, gap="changed_reference")
    if (tissue or "").strip().casefold() not in ("lung", "lng", "colon", "col"):
        return dict(info, gap="outside_evaluated_tissues")
    import numpy as np
    from sklearn.linear_model import LogisticRegression

    model = LogisticRegression(class_weight="balanced", random_state=42, max_iter=1000)
    model.classes_ = np.asarray([False, True])
    model.n_features_in_ = len(DC_WEIGHTS)
    model.coef_ = np.array([list(DC_WEIGHTS.values())])
    model.intercept_ = np.array([DC_INTERCEPT])
    frame[DC_COLUMN] = model.decision_function(frame[list(DC_WEIGHTS)].to_numpy())
    return dict(info, column=DC_COLUMN, gap=None)


def score(
    root,
    run,
    *,
    log_expression,
    genes,
    cell_ids,
    labels,
    study_ids,
    donor_ids,
    frozen_sha256,
    catalog=None,
):
    """Return row-aligned scores plus aggregate evidence. Never return an assignment."""
    entry = frozen(root, run)
    data = entry["payload"]
    findings = data["findings"]
    ids, genes, labels, studies, donors = map(
        list, (cell_ids, genes, labels, study_ids, donor_ids)
    )
    n = len(ids)
    if (
        not all(strings(seq) for seq in (ids, genes, labels, studies, donors))
        or any(len(v) != n for v in (labels, studies, donors))
        or len(set(ids)) != n
        or len(set(genes)) != len(genes)
        or log_expression.shape != (n, len(genes))
    ):
        raise ValueError(
            "Align unique cell IDs, genes, study, donor and local population vectors"
        )
    if (
        entry["sha256"] != frozen_sha256
        or findings.get("cell_order") != digest(ids)
        or findings.get("population_sha256")
        != hashlib.sha256("\n".join(labels).encode()).hexdigest()
        or set(labels)
        != {i["id"] for i in findings["items"] if i["kind"] == "population"}
    ):
        raise ValueError(
            "Expected the original frozen discovery, cell order and local IDs"
        )
    if findings.get("expression_sha256") != expression_binding(
        log_expression, genes, studies, donors
    ):
        raise ValueError(
            "Missing or changed frozen expression, gene order or donor binding"
        )
    from bra_taxonomy import catalog_path
    from bra_taxonomy_index import index, edition_conflict

    reference = index(catalog_path(catalog))[0]
    if edition_conflict(reference):
        raise ValueError("Modified catalog under the bundled version")
    import numpy as np
    import pandas as pd
    from scipy import sparse
    import scanpy as sc
    from anndata import AnnData

    aliases = symbol_map(reference)
    mapped = [aliases.get(g, g) for g in genes]
    ambiguous = {k for k, v in Counter(mapped).items() if v > 1}
    keep = [i for i, g in enumerate(mapped) if g not in ambiguous]
    x = sparse.csc_matrix(log_expression)[:, keep]
    if not np.isfinite(x.data).all() or (x.data < 0).any():
        raise ValueError("Use nonnegative finite log-normalized expression")
    x.sum_duplicates()
    x.sort_indices()
    x.eliminate_zeros()
    names = [mapped[i] for i in keep]
    detected = {gene for gene, count in zip(names, np.diff(x.indptr)) if count}
    a = AnnData(X=x)
    a.var_names = names
    meta = dict(panels(reference, data["lineage"], data["tissue"], set(names)))
    identities = identity_panels(reference, meta, set(names))
    scores = {}
    previous = np.random.get_state()
    try:
        for key, panel in {**meta, **identities}.items():
            panel["undetected"] = sorted(set(panel["genes"]) - detected)
            if panel["gap"]:
                continue
            for suffix, markers in [
                ("", panel["genes"]),
                ("::counter", panel["countermarkers"]),
            ]:
                if suffix and key in identities:
                    continue
                gap = "counter_gap" if suffix else "gap"
                if len(markers) < 3:
                    panel[gap] = "insufficient_genes"
                    continue
                if len(detected.intersection(markers)) < 3:
                    panel[gap] = "insufficient_detected_genes"
                    continue
                if len(names) < OPTIONS["n_bins"] or len(names) == len(markers):
                    panel[gap] = "insufficient_controls"
                    continue
                try:
                    sc.tl.score_genes(a, markers, score_name="s6", **OPTIONS)
                except RuntimeError as exc:
                    if "No control genes" not in str(exc):
                        raise
                    panel[gap] = "insufficient_controls"
                    continue
                values = a.obs.pop("s6").to_numpy(copy=True)
                if not np.isfinite(values).all():
                    raise ValueError("Nonfinite Scanpy result")
                scores[key + suffix] = values
    finally:
        np.random.set_state(previous)
    frame = pd.DataFrame(scores, index=ids)
    contrast = dc_comparison(frame, digest(reference), data["tissue"])
    summary = {}
    if scores:
        means = frame.groupby([labels, studies, donors]).mean()
        for local, part in means.groupby(level=0):
            summary[local] = dict(
                donors=len(part), scores=part.groupby(level=1).mean().mean().to_dict()
            )
    report = dict(
        method=status(),
        settings=OPTIONS,
        source="K-Dense scanpy / bio-single-cell-markers-annotation",
        frozen_sha256=entry["sha256"],
        catalog_sha256=digest(reference),
        catalog_version=reference["version"],
        blind_declared=data["blind_declared"],
        ambiguous_symbols=sorted(ambiguous),
        panels=meta,
        identity_panels=identities,
        dc_comparison=contrast,
        populations=summary,
        cell_order=digest(ids),
        columns=list(frame.columns),
        scores_sha256=hashlib.sha256(frame.to_numpy(dtype="<f8").tobytes()).hexdigest(),
        status="descriptive_only" if scores else "no_eligible_panels",
        automatic_assignment=False,
    )
    if not meta:
        report["gap"] = (
            "No reference panels for the frozen lineage. Cancer status is outside S6."
        )
    return frame, report
