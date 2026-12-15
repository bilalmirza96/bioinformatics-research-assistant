"""Experimental only. Adapted from the upstream API on 2026-12-15.
BRA module (own; code from https://github.com/openevidence/solstice/blob/fd97a119b1c1dcd0601f578950f2c1a2f095c8d5/README.md)
Upstream MIT license. Paper DOI unverified. solstice-spatial 0.3.0.
Copyright (c) 2026 Alexander Tarashansky, OpenEvidence.
"""

def run(adata):
    from solstice import SOLSTICE
    obj = adata.copy()
    SOLSTICE(device="cpu", seed=42).fit_anndata(obj, run_svgs=False)
    return obj.obs[["solstice_domain", "solstice_niche_score"]]
