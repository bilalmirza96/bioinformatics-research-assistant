"""Experimental only. Adapted from the upstream API on 2026-12-15.
BRA module (own; code from https://github.com/openevidence/meridian/blob/cc9d1b6b5be55232271be97200dbc09689cf240e/README.md)
Upstream MIT license. Paper DOI unverified. meridian-embed 0.5.0.
Copyright (c) 2026 Alexander Tarashansky, OpenEvidence.
"""

def run(latent):
    from meridian import MERIDIAN
    return MERIDIAN(device="cpu", seed=42).fit_transform(latent)
