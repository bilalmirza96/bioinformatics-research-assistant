"""Experimental only. Adapted from the upstream API on 2026-12-15.
BRA module (own; code from https://github.com/openevidence/orrery/blob/cdb9a2c6a4ec88fc48d18e13a2a0cd61b0588ac2/README.md)
Upstream MIT license. Paper DOI unverified. orrery-sc 0.1.0.
Copyright (c) 2026 Alexander Tarashansky, OpenEvidence.
"""

def run(source, destination):
    import orrery
    return orrery.build(source, destination, overwrite=False, gene_index=False)
