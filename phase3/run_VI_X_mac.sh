#!/bin/bash
# Tables VI, VII, VIII, IXa, IXb and X on the Mac: the checker tests first (intake/subgraph/run_mac.sh, which now
# includes the book and SAT tests of Amendment 4), then, only if they pass, the sources are fetched and every witness is
# built and checked with --tables-VI-X.
# usage, from the repository root: bash phase3/run_VI_X_mac.sh [CORES] [CACHE]   (default 12 cores; CACHE: a folder
# of sources fetched earlier, used for any file it holds; every file is checked against its SHA-256)
# The pynauty 2.8.8.1 source package must be in intake/subgraph/ (see intake/subgraph/README.md).
set -euo pipefail
CORES=${1:-12}
CACHE=${2:-}
[ -z "$CACHE" ] || CACHE=$(cd "$CACHE" && pwd)
( cd intake/subgraph && bash run_mac.sh "$CORES" )
OUT="VI_X_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$OUT"
exec > >(tee "$OUT/run.log") 2>&1
echo "start $(date)"
shasum -a 256 phase3/build_VI_X.py phase3/graphs_VI_X.py phase3/fetch_VI_X.sh intake/subgraph/check_subgraph_colormat.py \
  intake/subgraph/patterns.py intake/subgraph/book.c intake/subgraph/book_count.py intake/subgraph/sat_sub.py \
  phase3/search_VI_X/*.py phase3/search_VI_X/found/*
python3 -m venv "$OUT/.venv"
"$OUT/.venv/bin/pip" install --quiet numpy==2.5.3 networkx==3.7 pypdfium2==5.13.0 python-sat==1.9.dev26
PY="$OUT/.venv/bin/python"
bash phase3/fetch_VI_X.sh "$OUT/sources" "$CACHE"
pids=()
for i in $(seq 0 $((CORES - 1))); do
  "$PY" phase3/build_VI_X.py "$OUT/sources" "$OUT/build" --part=$i/$CORES > "$OUT/part$i.log" 2>&1 & pids+=($!)
done
fail=0
for p in "${pids[@]}"; do wait "$p" || fail=1; done
r=0
"$PY" - "$OUT/build" <<'PYEOF' || r=$?
import csv, glob, sys
rows, head = [], None
parts = sorted(glob.glob(sys.argv[1] + "/VI_X_build_part*.csv"))
if not parts:
    print("no part finished; see the part logs")
    sys.exit(1)
for f in parts:
    r = list(csv.reader(open(f)))
    head = r[0]
    rows += r[1:]
with open(sys.argv[1] + "/VI_X_build.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(head); w.writerows(sorted(rows))
bad = [x[0] for x in rows if x[head.index("check")] != "PASS"]
print(f"witnesses built and checked: {len(rows)}, not PASS: {len(bad)} {bad}")
sys.exit(1 if bad else 0)
PYEOF
echo "end $(date)"
[ "$fail" -eq 0 ] && [ "$r" -eq 0 ] && echo "VI_X RUN: PASS" || { echo "VI_X RUN: FAIL"; exit 1; }
