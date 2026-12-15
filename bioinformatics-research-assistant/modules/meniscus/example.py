"""Experimental only. Adapted from the upstream API on 2026-12-15.
BRA module (own; code from https://github.com/openevidence/meniscus/blob/215b587938b4ee003d09259b867755980ca37649/README.md)
Upstream MIT license. Paper DOI unverified. meniscus-sc 0.3.0.
Copyright (c) 2026 Alexander Tarashansky, OpenEvidence.
"""

def run(adata, batch_key):
    from meniscus import Meniscus
    obj = Meniscus(device="cpu", seed=42).fit_transform(adata.copy(), batch_key=batch_key)
    return obj.obsm["X_meniscus"], obj.obs["meniscus_doublet_prob"]
