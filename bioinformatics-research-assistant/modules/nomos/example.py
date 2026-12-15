"""Experimental only. Adapted from the upstream API on 2026-12-15.
BRA module (own; code from https://github.com/openevidence/nomos/blob/bd34d8f359fa5b87fbd3e0b6c7a65426307e9bd2/README.md)
Upstream MIT license. Paper DOI unverified. nomos-grn 1.1.0.
Copyright (c) 2026 Alexander Tarashansky, OpenEvidence.
"""

def run(adata, factors, donor_key):
    from nomos import Nomos
    result = Nomos(device="cpu", seed=42).fit(
        adata.copy(), tf_names=factors, layer="counts", split_key=donor_key, compute_fdr=True)
    return result.regulons(fdr=0.05)
