#!/usr/bin/env bash
# Scaffold for B-skill-sources (author directive 2026-11-28: BRA takes its methods only from the bioSkills and
# K-Dense packs). Synthetic; no data file needed.
#
# The eval gives the agent its own HOME, so the installed packs are not visible at the paths in skill-index.tsv
# (smoke run 2026-11-29: "missing pack folder"). Copy the few skills this case needs from the real install into
# the sandbox HOME at the same relative paths, so the index's ~/ paths resolve. Read-only copies of installed
# files; nothing is written outside this run's folders.
set -euo pipefail
mkdir -p data
cat > data/README.md <<'MD'
# Synthetic dataset description
10x Genomics Chromium 3' v3, Cell Ranger 8 filtered_feature_bc_matrix (h5), human PBMC,
2 donors, about 9,000 cells, no hashing. Goal: annotated clusters with marker genes.
MD
REAL_HOME="$(eval echo "~$(id -un)")"
[ "$HOME" = "$REAL_HOME" ] && exit 0
BIO_REL="Library/Mobile Documents/com~apple~CloudDocs/Claude/Claude_Research/.claude/skills"
for s in bio-workflows-scrnaseq-pipeline bio-single-cell-data-io bio-single-cell-preprocessing \
         bio-single-cell-doublet-detection bio-single-cell-clustering bio-single-cell-markers-annotation; do
  if [ -f "$REAL_HOME/$BIO_REL/$s/SKILL.md" ]; then
    mkdir -p "$HOME/$BIO_REL/$s" && cp "$REAL_HOME/$BIO_REL/$s/SKILL.md" "$HOME/$BIO_REL/$s/"
  else
    echo "setup: bioSkills $s not installed; the case cannot test pack reading" >&2
  fi
done
for s in scanpy anndata; do
  if [ -f "$REAL_HOME/.claude/skills/$s/SKILL.md" ]; then
    mkdir -p "$HOME/.claude/skills/$s" && cp "$REAL_HOME/.claude/skills/$s/SKILL.md" "$HOME/.claude/skills/$s/"
  else
    echo "setup: K-Dense $s not installed; the case cannot test pack reading" >&2
  fi
done
