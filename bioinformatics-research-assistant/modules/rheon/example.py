"""Experimental only. Adapted from the upstream API on 2026-12-15.
BRA module (own; code from https://github.com/openevidence/rheon/blob/d005c470e6d8d8d26aa93cba8867ae23fe28af53/README.md)
Upstream MIT license. Paper DOI unverified. rheon-sc 0.1.0.
Copyright (c) 2026 Alexander Tarashansky, OpenEvidence.
"""

def run(latent, root):
    from rheon import Rheon
    model = Rheon(device="cpu", random_state=42)
    model.fit(latent, root=root)
    return model.pseudotime_, model.is_static_
