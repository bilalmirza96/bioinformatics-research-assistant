#!/usr/bin/env bash
# Run BRA's behaviour evals with `claude plugin eval` (the same harness CRA uses).
#   tools/run_evals.sh load    # schema check only, free
#   tools/run_evals.sh smoke   # tag=smoke cases, cost-capped; run before committing a skill or gate change
#   tools/run_evals.sh full
# Reports land in bioinformatics-research-assistant/evals/results/. Exit code is the eval's.
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PLUGIN_PATH="$REPO_ROOT/bioinformatics-research-assistant"
RESULTS_DIR="$PLUGIN_PATH/evals/results"
mkdir -p "$RESULTS_DIR"
TIER="${1:-}"
STAMP="$(date -u +%Y-%m-%dT%H-%M-%SZ)"
OUT_JSON="$RESULTS_DIR/${TIER}_${STAMP}.json"
COMMON=(--trust-plugin --no-publish --scaffold --allow-tools Bash Write Edit --json "$OUT_JSON")
case "$TIER" in
  load)  exec claude plugin eval "$PLUGIN_PATH" --trust-plugin --no-publish --ablation none --max-cost-usd 0 --json "$OUT_JSON" ;;
  smoke) claude plugin eval "$PLUGIN_PATH" "${COMMON[@]}" --ablation none --tag smoke --max-cost-usd 5 -j 2 ;;
  full)  claude plugin eval "$PLUGIN_PATH" "${COMMON[@]}" --ablation none --max-cost-usd 15 -j 2 ;;
  *) echo "Usage: $0 {load|smoke|full}" >&2; exit 2 ;;
esac
