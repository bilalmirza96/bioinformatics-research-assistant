"""Experimental only. Adapted from the upstream API on 2026-12-15.
BRA module (own; code from https://github.com/openevidence/fulcrum/blob/4eeb06220eb7d28985ddc7734ce7ebdfe1572b37/README.md)
Upstream MIT license. Paper DOI unverified. fulcrum-sc 0.3.0.
Copyright (c) 2026 Alexander Tarashansky, OpenEvidence.
"""

def run(adata, sample_key, formula, contrast, embedding):
    import fulcrum
    return fulcrum.fit(adata.copy(), sample_key=sample_key, design=formula,
                       contrast=contrast, use_rep=embedding, device="cpu", seed=42)
