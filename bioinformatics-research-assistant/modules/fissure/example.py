"""Experimental only. Adapted from the upstream API on 2026-12-15.
BRA module (own; code from https://github.com/openevidence/fissure/blob/2704edca3f6388b297dd300549ebd6684b32a5a6/README.md)
Upstream MIT license. Paper DOI unverified. fissure-cluster 0.3.0.
Copyright (c) 2026 Alexander Tarashansky, OpenEvidence.
"""

def run(latent):
    from fissure import Fissure
    return Fissure(device="cpu").fit(latent).labels_
