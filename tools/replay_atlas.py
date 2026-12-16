"""Aggregate Human Protein Atlas tissue comparisons, no per-patient claims."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def verified(folder, name, pin):
    path = folder / name
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != pin:
            raise ValueError(name)
    return path


def read(folder):
    m = pd.read_csv(
        verified(
            folder,
            "clusters.zip",
            "914e2827c370d3127157a96df25f5ece44ffe7d060ae92b131b1aa33cd9adece",
        ),
        sep="\t",
    )
    m.index = m.Tissue + "|" + m.Cluster
    if not m.index.is_unique:
        raise ValueError("Duplicate atlas cluster")
    path = verified(
        folder,
        "cluster.zip",
        "b6a7dc71fb39d10011a6a87092802edc66b541f1e5812f6aa61a1f8ed5e18ac6",
    )
    frames = []
    for df in pd.read_csv(
        path,
        sep="\t",
        chunksize=len(m) * 300,
        dtype={"nCPM": "float32"},
        keep_default_na=False,
    ):
        df["id"] = df.Tissue + "|" + df.Cluster
        if not df["Cell type"].equals(
            m["Cell type"].reindex(df.id).reset_index(drop=True).set_axis(df.index)
        ):
            raise ValueError("Cluster mismatch")
        frames.append(
            df.pivot(index=["Gene", "Gene name"], columns="id", values="nCPM")
        )
    mat = pd.concat(frames)
    g = mat.groupby(level=[0, 1])
    complete = g.count().eq(1).all(axis=1)
    mat = g.first().loc[complete]
    print(
        "Complete profiles",
        len(mat),
        "excluded",
        int((~complete).sum()),
        file=sys.stderr,
    )
    if mat.isna().any().any() or not mat.index.is_unique:
        raise ValueError("Incomplete atlas")
    mat.index = mat.index.get_level_values(1)
    mat = mat.loc[~mat.index.duplicated(keep=False) & (mat.index != ""), m.index]
    return m, np.log1p(mat.T)


DETAILS = """DEN.CD1.cross_presenting|conventional dendritic cells 1|cdc1s
DEN.CD2.classical_mhc2|conventional dendritic cells 2|cdc2s
DEN.PDC.type1_ifn_producing|plasmacytoid dendritic cells
DEN.MRG.immunoregulatory_migratory|migratory dendritic cells (lamp3+)
MYL.MON.classical_recruiting|classical monocytes
MYL.MON.nonclassical_patrolling|non-classical monocytes
MYL.RTM.alveolar_surfactant@lng|alveolar macrophages
MYL.KUP.hepatic_scavenger@liv|kupffer cells
MYL.MGL.cns_homeostatic@cns|microglia
MYL.RTM.perivascular_interstitial|perivascular macrophages
MYL.NEU.mature_canonical|neutrophils|segmented neutrophils
BPL.BNA.naive_follicular|naive (follicular) b-cells|naive b-cells
BPL.BMEM.classical_memory|memory b-cells
BPL.BGC.germinal_centre|gc b-cells
BPL.PLC.systemic_humoral|plasma cells
TCL.CD8.naive_quiescent|cd8+ naive t-cells|naive cd8+ t-cells
TCL.CD4.naive_quiescent|naive cd4+ t-cells|cd4+ naive t-cells
TCL.CD8.effector_memory|cd8+ effector memory t-cells
TCL.CD8.cytotoxic_effector|cytotoxic cd8+ t-cells
TCL.INN.mait_type17|mait t-cells
MUR.PER.vascular_stabilization|pericytes
MUR.VSM.contractile_arteriolar|vascular smooth muscle cells
END.CAP.homeostatic_exchange|capillary endothelial cells
END.ART.vasoregulatory|arterial endothelial cells
END.LYM.lymphatic_drainage|lymphatic endothelial cells
END.VEN.leukocyte_recruiting|venous endothelial cells
HOS.AT1.alveolar_gas_barrier@lng|at1
HOS.AT2.alveolar_surfactant_secretory@lng|at2
HOS.AST.cns_glial_support@cns|astrocytes
HOS.OLI.cns_myelinating@cns|oligodendrocytes
HOS.OPC.cns_myelin_progenitor@cns|oligodendrocyte progenitor cells
HOS.HEP.hepatic_parenchyma@liv|hepatocytes
HOS.CHO.biliary_epithelial@liv|cholangiocytes"""


def assess(m, x):
    import bra_s6
    import scanpy as sc
    from bra_taxonomy import catalog_path
    from bra_taxonomy_index import index
    from scipy import sparse
    from sklearn.metrics import roc_auc_score

    ref = index(catalog_path(None))[0]
    keys = {k for b in ref["lineages"].values() for k in b["states"]}
    lookup = {
        d: k
        for k, *labels in (l.split("|") for l in DETAILS.splitlines())
        for d in labels
    }
    if not set(lookup.values()) <= keys:
        raise ValueError(set(lookup.values()) - keys)
    if not x.index.equals(m.index) or not np.isfinite(x.values).all():
        raise ValueError("Atlas alignment")
    a = sc.AnnData(sparse.csc_matrix(x.values))
    a.var_names = x.columns
    a.obs_names = m.index
    data = {}
    tested = set()
    auc = []
    for tissue, g in m.groupby("Tissue"):
        site = {
            "brain neurons": "brain",
            "brain non-neurons": "brain",
            "adrenal gland": "adrenal",
        }.get(tissue, tissue)
        panels = dict(bra_s6.panels(ref, None, site, set(x.columns)))
        good = g[
            g["Included in aggregation"].eq("yes")
            & g["Annotation reliability"].isin(["high", "medium high"])
        ]
        mapped = good["Cell type detail"].str.casefold().map(lookup).dropna()
        valid = []
        gaps = {}
        for k in mapped.unique():
            p = panels[k]
            if p["gap"] or len(p["genes"]) < 3 or (x[p["genes"]].max() > 0).sum() < 3:
                gaps[k] = p["gap"] or "low coverage"
                continue
            valid.append(k)
            if k not in a.obs:
                sc.tl.score_genes(a, p["genes"], score_name=k, **bra_s6.OPTIONS)
        contrasts = {}
        for k in valid:
            siblings = mapped[
                mapped.isin(valid) & mapped.str.startswith(k.split(".")[0] + ".")
            ]
            y = siblings.eq(k)
            if not (~y).any():
                gaps[k] = "no matched sibling"
                continue
            value = float(roc_auc_score(y, a.obs.loc[y.index, k]))
            contrasts[k] = dict(
                positive=int(y.sum()), negative=int((~y).sum()), auc=value
            )
            tested.add(k)
            auc.append(value)
        data[tissue] = dict(
            total=len(g),
            retained=len(good),
            mapped=len(mapped),
            gap=None
            if contrasts
            else (
                "no eligible sibling contrast"
                if len(mapped)
                else "no exact detail match after filtering"
            ),
            contrasts=contrasts,
            gaps=gaps,
        )
    return dict(
        clusters=len(m),
        genes=x.shape[1],
        tissues=data,
        eligible_tissues=sum(bool(v["contrasts"]) for v in data.values()),
        contrasts=len(auc),
        macro_auc=float(np.mean(auc)),
        tested=sorted(tested),
        untested=sorted(keys - tested),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    print(
        json.dumps(assess(*read(parser.parse_args().folder)), indent=2, allow_nan=False)
    )
