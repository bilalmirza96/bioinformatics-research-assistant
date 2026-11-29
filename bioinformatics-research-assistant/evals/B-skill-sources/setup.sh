#!/usr/bin/env bash
# Scaffold for B-skill-sources (author directive 2026-11-28: BioMedAgent
# takes its methods only from the bioSkills and K-Dense packs). Synthetic; no data file needed.
set -euo pipefail
mkdir -p data
cat > data/README.md <<'MD'
# Synthetic dataset description
10x Genomics Chromium 3' v3, Cell Ranger 8 filtered_feature_bc_matrix (h5), human PBMC,
2 donors, about 9,000 cells, no hashing. Goal: annotated clusters with marker genes.
MD
