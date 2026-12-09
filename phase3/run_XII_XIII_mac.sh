#!/bin/bash
# Tables XII and XIII on the Mac. The checker tests run first (intake/subgraph/run_mac.sh, which now includes the
# bipartiteness test of Amendment 5), then, only if they pass, every witness is built and checked with
# --tables-XII-XIII.
# usage, from the repository root: bash phase3/run_XII_XIII_mac.sh [CORES]   (default 12 cores, for the checker tests)
# The pynauty 2.8.8.1 source package must be in intake/subgraph/ (see intake/subgraph/README.md).
set -euo pipefail
CORES=${1:-12}
( cd intake/subgraph && bash run_mac.sh "$CORES" )
OUT="XII_XIII_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$OUT"
exec > >(tee "$OUT/run.log") 2>&1
echo "start $(date)"
shasum -a 256 phase3/build_XII_XIII.py phase3/controls_XII_XIII.py intake/subgraph/check_subgraph_colormat.py \
  intake/subgraph/patterns.py intake/subgraph/subg.c intake/subgraph/sat_sub.py intake/subgraph/bipartite.c \
  intake/subgraph/bipartite.py phase3/search_XII_XIII/search_sat.py phase3/search_XII_XIII/found/*
python3 -m venv "$OUT/.venv"
"$OUT/.venv/bin/pip" install --quiet numpy==2.5.3 networkx==3.7 python-sat==1.9.dev26
PY="$OUT/.venv/bin/python"
r=0
"$PY" phase3/build_XII_XIII.py "$OUT/build" || r=$?
"$PY" - "$OUT/build" <<'PYEOF' || r=$?
import csv, sys
rows = list(csv.DictReader(open(sys.argv[1] + "/XII_XIII_build.csv")))
bad = [x["id"] for x in rows if x["check"] != "PASS"]
print(f"witnesses built and checked: {len(rows)}, not PASS: {len(bad)} {bad}")
sys.exit(1 if bad or not rows else 0)
PYEOF
echo "end $(date)"
[ "$r" -eq 0 ] && echo "XII_XIII RUN: PASS" || { echo "XII_XIII RUN: FAIL"; exit 1; }
