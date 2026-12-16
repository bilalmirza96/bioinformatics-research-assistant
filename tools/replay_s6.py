"""Offline public study controls. Run from the data directory using the validation environment."""

import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
import scipy.sparse as sp
import h5py
import replay_crc as source
from bra_independent import discover_and_freeze


def prepare_brain(root):
    import replay_glioma as g

    expr = pd.read_csv(g.verified(Path.cwd(), g.SOURCE), sep=" ", index_col=0)
    expr = expr.loc[~expr.index.duplicated(keep=False)]
    donors = (
        g.metadata(g.verified(Path.cwd(), g.META))
        .loc[expr.columns, "patient id"]
        .tolist()
    )
    bind(
        root,
        "brain",
        g.matrix(expr),
        expr.index.tolist(),
        expr.columns.tolist(),
        donors,
        "brain",
    )


def prepare(root, study):
    if study == "brain":
        return prepare_brain(root)
    import anndata

    source.np, source.pd, source.sp, source.h5py = np, pd, sp, h5py
    for row in source.PINS.splitlines():
        expected, name = row.split()
        if name.startswith("wu/" if study == "wu" else "GSE178341"):
            with open(name, "rb") as f:
                if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                    raise ValueError(name)
    x, genes, ids, donors = source.wu() if study == "wu" else source.read(source.choose)
    genes = anndata.utils.make_index_unique(pd.Index(genes)).tolist()
    x = source.normalize(x)
    ids = list(ids)
    bind(root, study, x, genes, ids, donors, "breast" if study == "wu" else "colon")


def bind(root, study, x, genes, ids, donors, tissue):
    root.mkdir()
    (root / "bra").mkdir()
    (root / "bra/project.json").write_text("{}")
    labels, _, pin = discover_and_freeze(
        root,
        study,
        x,
        genes,
        [study] * len(ids),
        donors,
        cell_ids=ids,
        source_ids=[study],
        blinded=False,
        tissue=tissue,
        n_features=2000,
        n_pcs=30,
        neighbors=15,
        resolution=1,
        top_genes=30,
    )
    sp.save_npz(root / "x.npz", x)
    (root / "binding.json").write_text(
        json.dumps(
            dict(
                genes=genes,
                cell_ids=ids,
                donor_ids=donors,
                labels=labels,
                frozen_sha256=pin,
            )
        )
    )
    print(study, pin, len(set(labels)), flush=True)


def compare(root, study):
    from bra_discovery import reconcile

    binding = json.loads((root / "binding.json").read_text())
    binding.update(
        log_expression=sp.load_npz(root / "x.npz"),
        study_ids=[study] * len(binding["labels"]),
    )
    report, scores = reconcile(root, study, score_inputs=binding, return_scores=True)
    if scores is None or scores.empty:
        raise RuntimeError("No eligible S6 scoring environment")
    scores.to_csv(root / "scores.csv")
    return scores, report["s6"], binding


def within(study, frame, truth, donors):
    """Secondary descriptive name matches. Within each parent, hold out no additional donors."""
    from sklearn.metrics import roc_auc_score

    if study == "wu":
        names = pd.read_csv("wu/metadata.csv", index_col=0).loc[
            frame.index, "celltype_subset"
        ]
        targets = {
            "BPL.BNA.naive_follicular": "B cells Naive",
            "BPL.BMEM.classical_memory": "B cells Memory",
            "BPL.PLC.proliferating_plasmablast": "Plasmablasts",
            "DEN.CD1.cross_presenting": "Myeloid_c3_cDC1_CLEC9A",
            "DEN.CD2.classical_mhc2": "Myeloid_c11_cDC2_CD1C",
            "DEN.MRG.immunoregulatory_migratory": "Myeloid_c0_DC_LAMP3",
            "DEN.PDC.type1_ifn_producing": "Myeloid_c4_DCs_pDC_IRF7",
            "MYL.MON.nonclassical_patrolling": "Myeloid_c7_Monocyte_3_FCGR3A",
            "TCL.CD4.follicular_helper": "T_cells_c3_CD4+_Tfh_CXCL13",
            "TCL.TRG.activated_resident": "T_cells_c2_CD4+_T-regs_FOXP3",
        }
    elif study == "brain":
        import replay_glioma as g

        names = g.metadata(g.verified(Path.cwd(), g.META)).loc[frame.index, "cell type"]
        targets = {
            "HOS.AST.cns_glial_support@cns": "Astocyte",
            "HOS.OLI.cns_myelinating@cns": "Oligodendrocyte",
            "HOS.OPC.cns_myelin_progenitor@cns": "OPC",
            "HOS.NRN.cns_synaptic_neuron@cns": "Neuron",
        }
    else:
        return {}
    result = {}
    for key, name in targets.items():
        mask = truth == key.split(".")[0]
        raw = names.to_numpy() == name
        estimates = []
        if key in frame:
            for donor in sorted(set(donors[mask])):
                selected = mask & (donors == donor)
                target = raw[selected]
                if target.any() and not target.all():
                    estimates.append(
                        float(roc_auc_score(target, frame.loc[selected, key]))
                    )
        interval = (
            np.quantile(
                np.random.default_rng(42)
                .choice(estimates, size=(2000, len(estimates)))
                .mean(axis=1),
                [0.025, 0.975],
            ).tolist()
            if len(estimates) > 1
            else None
        )
        result[key] = dict(
            comparator=name,
            positive_cells=int((raw & mask).sum()),
            donors=len(estimates),
            auroc=float(np.mean(estimates)) if estimates else None,
            donor_bootstrap_95=interval,
        )
    return result


def assess(study, frame, report, binding):
    from sklearn.metrics import roc_auc_score
    from collections import Counter

    source.pd, source.np = pd, np
    ids = binding["cell_ids"]
    donors = np.asarray(binding["donor_ids"])
    if frame.index.tolist() != ids:
        raise ValueError("Cell order changed")
    if study == "brain":
        import replay_glioma as g

        meta = g.metadata(g.verified(Path.cwd(), g.META)).loc[ids]
        truth = (
            meta["cell type"]
            .map(
                {
                    "Astocyte": "HOS",
                    "Neuron": "HOS",
                    "Oligodendrocyte": "HOS",
                    "OPC": "HOS",
                    "Immune cell": "immune",
                    "Vascular": "vascular",
                }
            )
            .fillna("OUT")
            .to_numpy()
        )
    else:
        truth = np.array(source.source_labels(study, ids, donors))
    rng = np.random.default_rng(42)
    eligible = [
        k
        for k, r in report["panels"].items()
        if r["kind"] == "state"
        and k in frame
        and (
            (study == "brain" and r["site"] == "matched" and k.startswith("HOS."))
            or (study != "brain" and not k.startswith("HOS."))
        )
    ]
    values = frame[eligible].to_numpy()
    codes = np.array([k.split(".")[0] for k in eligible])
    rows = []
    for donor in sorted(set(donors)):
        mask = (donors == donor) & (truth != "OUT")
        y = truth[mask, None] == codes
        use = y.any(axis=0) & ~y.all(axis=0)
        if not use.any():
            continue
        v = values[mask][:, use]
        y = y[:, use]
        row = np.full((2, len(eligible)), np.nan)
        for j, target in enumerate([y, rng.permutation(y)]):
            row[j, use] = roc_auc_score(target, v, average=None)
        rows.append(row)
    a = np.stack(rows)
    output = {}
    for code in sorted(set(codes)):
        block = a[:, :, codes == code]
        if not np.isfinite(block).any():
            continue
        block = block[np.isfinite(block[:, 0, 0])]
        estimates = block.mean(axis=2)
        boot = (
            np.random.default_rng(42)
            .choice(estimates[:, 0], size=(2000, len(block)))
            .mean(axis=1)
        )
        output[code] = dict(
            donors=len(block),
            cells=int((truth == code).sum()),
            panels=block.shape[-1],
            auroc=float(estimates[:, 0].mean()),
            permuted=float(estimates[:, 1].mean()),
            donor_bootstrap_95=np.quantile(boot, [0.025, 0.975]).tolist()
            if len(block) > 1
            else None,
            state_vs_parent=dict(
                zip(
                    np.array(eligible)[codes == code],
                    block[:, 0, :].mean(axis=0).tolist(),
                )
            ),
        )
    return dict(
        study=study,
        cells=len(truth),
        excluded=int((truth == "OUT").sum()),
        populations=len(set(binding["labels"])),
        freeze=report["frozen_sha256"],
        catalog=report["catalog_sha256"],
        score_hash=report["scores_sha256"],
        panel_status=Counter(p["gap"] or "scored" for p in report["panels"].values()),
        counter_panels=sum(k.endswith("::counter") for k in frame),
        parent_comparison=output,
        within_parent=within(study, frame, truth, donors),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", choices=["wu", "pelka", "brain"], required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run with input assertions enabled")
    prepare(args.out, args.study)
    result = assess(args.study, *compare(args.out, args.study))
    (args.out / "summary.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
