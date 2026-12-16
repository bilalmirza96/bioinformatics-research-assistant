# CellHint

BRA module (own; code from https://cellhint.readthedocs.io/en/latest/cellhint.harmonize.html)

Use after discovery for cell-type harmonization across studies. Search the skill packs first.
CellHint compares existing populations in a common representation and can retain unequal
granularity, unmatched populations and ambiguous relationships. It cannot independently
establish cell identity, cancer status or cross-cohort replication.

Use dataset IDs, frozen local population IDs, and a common aligned representation.
For approved Python scripts, call bra_cellhint.harmonize(records, cell_ids, representation)
with dictionaries keyed by study. Use the records from bra_cellhint.from_freeze for
discover_and_freeze runs. For benchmark records, payload holds labels and cell_order
(the digest of ordered cell IDs), and sha256 holds the payload digest. Each coordinate
block must follow the exact row order and use the same axes. Inspect study effects.
Never concatenate independently fitted PCs. A shared fit includes both cohorts and
cannot serve as an unseen-cohort transfer test.

Keep cells, relations, source hashes and version together. Review NONE, UNRESOLVED,
one-to-many links and marker conflicts. Never replace local IDs or promote a consensus
to ground truth. If the optional package is absent, keep frozen discoveries and report
the comparison as unavailable. No new project approval step is introduced.

Cite [Xu et al., Cell (2023)](https://doi.org/10.1016/j.cell.2023.11.026).
The [upstream code](https://github.com/Teichlab/cellhint) is MIT licensed.

Pass candidates as a dictionary of study to local ID to proposed lineage if available.
The review output preserves links and flags missing candidates and disagreements.
Use indexed coordinate frames in frozen order. The wrapper verifies frame indices.
Plain arrays require the caller to guarantee row order.
