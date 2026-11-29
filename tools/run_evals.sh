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
COMMON=(--trust-plugin --no-publish --scaffold --keep-temp --allow-tools Bash Write Edit --json "$OUT_JSON")
# save_traces: copy each run's trace.jsonl to evals/results/<stamp>/traces/<case>.jsonl, then remove only the
# kept /tmp/e-* run directory it came from (the shape --keep-temp produces; anything else is left alone).
save_traces() {
  [[ -f "$OUT_JSON" ]] || return 0
  local dir="$RESULTS_DIR/$STAMP/traces"; mkdir -p "$dir"
  python3 - "$OUT_JSON" "$dir" <<'PY'
import json, re, shutil, sys
from pathlib import Path
rep, out = json.load(open(sys.argv[1])), Path(sys.argv[2])
for case in rep.get("cases", []):
    for arm, runs in (case.get("arms") or {}).items():
        for i, run in enumerate(runs):
            tp = Path(run.get("tracePath") or "")
            if not tp.is_file():
                continue
            name = case["name"] + ("" if arm == "with" else f"_{arm}") + (f"_run{i+1}" if len(runs) > 1 else "")
            shutil.copy(tp, out / f"{name}.jsonl")
            run_dir = tp.parent.parent
            if re.fullmatch(r"/(private/)?tmp/e-[\w-]+", str(run_dir)):
                # the harness seals home/ and tmp/ (mode 000) and leaves the dir read-only: unseal, then remove
                for p in [run_dir, *run_dir.rglob("*")]:
                    try:
                        if p.is_dir() and not p.is_symlink():
                            p.chmod(0o700)
                    except OSError:
                        pass
                shutil.rmtree(run_dir, ignore_errors=True)
                if run_dir.exists():
                    print("could not remove", run_dir)
            print("trace:", out / f"{name}.jsonl")
PY
}
case "$TIER" in
  load)  exec claude plugin eval "$PLUGIN_PATH" --trust-plugin --no-publish --ablation none --max-cost-usd 0 --json "$OUT_JSON" ;;
  smoke) rc=0; claude plugin eval "$PLUGIN_PATH" "${COMMON[@]}" --ablation none --tag smoke --max-cost-usd 5 -j 2 || rc=$?; save_traces; exit $rc ;;
  full)  rc=0; claude plugin eval "$PLUGIN_PATH" "${COMMON[@]}" --ablation none --max-cost-usd 15 -j 2 || rc=$?; save_traces; exit $rc ;;
  *) echo "Usage: $0 {load|smoke|full}" >&2; exit 2 ;;
esac
