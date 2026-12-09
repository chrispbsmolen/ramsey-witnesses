#!/bin/bash
# Registration test of the phase 3 subgraph checkers, run on the Mac.
# usage: bash run_mac.sh [CORES]     (default 12)
# Builds geng (nauty 2.8.8, from the bundled pynauty 2.8.8.1 source) and subg,
# then runs: patterns self-test; test_small for n = 1..7; test_known; test_small
# for n = 8 split over CORES processes; test_kme (K_k-e by the clique checkers); test_kst (K_s,t by kst.c and
# kst_count.py); test_book and test_sat (books and the SAT checker, Amendment 4); test_bipartite (bipartite.c and
# bipartite.py, Amendment 5); merge. Output in ./out_<time>/
set -euo pipefail
cd "$(dirname "$0")"
CORES=${1:-12}
OUT="out_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$OUT"
exec > >(tee "$OUT/run.log") 2>&1
echo "start $(date)"

echo "== sha256 of inputs"
shasum -a 256 subg.c subg_vf2.py patterns.py test_small.py test_known.py merge_chunks.py test_kme.py test_kst.py kst.c kst_count.py test_book.py book.c book_count.py test_sat.py sat_sub.py test_bipartite.py bipartite.c bipartite.py check_subgraph_colormat.py ../../clique.c ../../phase2/scripts_as_run/build_round2/checker/gen0.c pynauty-2.8.8.1.tar.gz

echo "== python environment"
python3 -m venv .venv
. .venv/bin/activate
pip install -q numpy==2.5.3 networkx==3.7 python-sat==1.9.dev26
python3 -c "import sys, numpy, networkx, pysat; print(sys.version.split()[0], numpy.__version__, networkx.__version__, pysat.__version__)"

echo "== build geng and subg"
rm -rf build && mkdir build
tar xzf pynauty-2.8.8.1.tar.gz -C build
( cd build/pynauty-2.8.8.1/src/nauty2_8_8 && ./configure > /dev/null && make geng > /dev/null )
cp build/pynauty-2.8.8.1/src/nauty2_8_8/geng ./geng
cc -O2 -Wall -o subg subg.c
cc -O2 -Wall -o kst kst.c
cc -O2 -Wall -o book book.c
cc -O2 -Wall -o bipartite bipartite.c
echo "geng counts n=1..8 (expect 1 2 4 11 34 156 1044 12346):"
for n in 1 2 3 4 5 6 7 8; do ./geng -q $n | wc -l | tr -d ' \n'; echo -n " "; done; echo

echo "== patterns self-test"
python3 patterns.py

echo "== n = 1..7, known values, and n = 8 in $CORES chunks, all in parallel"
pids=()
python3 test_small.py ./geng "$OUT/small" 7 1 > "$OUT/small_1to7.log" 2>&1 & pids+=($!)
python3 test_known.py ./geng "$OUT/known" > "$OUT/known.log" 2>&1 & pids+=($!)
for i in $(seq 0 $((CORES - 1))); do
  python3 test_small.py ./geng "$OUT/n8" 8 8 --chunk=$i/$CORES > "$OUT/n8_chunk$i.log" 2>&1 & pids+=($!)
done
# wait for these jobs only: a bare wait would also wait for the tee of the log, which never ends while the script runs
fail=0
for p in "${pids[@]}"; do wait "$p" || fail=1; done
echo "test processes finished, failures: $fail"

echo "== K_k-e check by the two clique checkers against brute force, n = 1..8, k = 4..8, in $CORES chunks"
kpids=()
for i in $(seq 0 $((CORES - 1))); do
  python3 test_kme.py ./geng "$OUT/kme" 8 --chunk=$i/$CORES > "$OUT/kme_chunk$i.log" 2>&1 & kpids+=($!)
done
for p in "${kpids[@]}"; do wait "$p" || fail=1; done
for i in $(seq 0 $((CORES - 1))); do echo "kme chunk $i: $(tail -1 "$OUT/kme_chunk$i.log")"; done

echo "== K_s,t check by kst.c and kst_count.py against brute force, n = 1..8, in $CORES chunks (Amendment 3)"
spids=()
for i in $(seq 0 $((CORES - 1))); do
  python3 test_kst.py ./geng "$OUT/kst" 8 --chunk=$i/$CORES > "$OUT/kst_chunk$i.log" 2>&1 & spids+=($!)
done
for p in "${spids[@]}"; do wait "$p" || fail=1; done
for i in $(seq 0 $((CORES - 1))); do echo "kst chunk $i: $(tail -1 "$OUT/kst_chunk$i.log")"; done

echo "== books by book.c and book_count.py against brute force, n = 1..8, in $CORES chunks (Amendment 4)"
bpids=()
for i in $(seq 0 $((CORES - 1))); do
  python3 test_book.py ./geng "$OUT/book" 8 --chunk=$i/$CORES > "$OUT/book_chunk$i.log" 2>&1 & bpids+=($!)
done
for p in "${bpids[@]}"; do wait "$p" || fail=1; done
for i in $(seq 0 $((CORES - 1))); do echo "book chunk $i: $(tail -1 "$OUT/book_chunk$i.log")"; done

echo "== sat_sub.py against brute force, n = 1..8, in $CORES chunks (Amendment 4)"
tpids=()
for i in $(seq 0 $((CORES - 1))); do
  python3 test_sat.py ./geng "$OUT/sat" 8 --chunk=$i/$CORES > "$OUT/sat_chunk$i.log" 2>&1 & tpids+=($!)
done
for p in "${tpids[@]}"; do wait "$p" || fail=1; done
for i in $(seq 0 $((CORES - 1))); do echo "sat chunk $i: $(tail -1 "$OUT/sat_chunk$i.log")"; done

echo "== bipartite.c and bipartite.py against brute force, every graph on 1 to 8 vertices (Amendment 5)"
python3 test_bipartite.py ./geng "$OUT/bipartite" 8 > "$OUT/bipartite.log" 2>&1 || fail=1
tail -3 "$OUT/bipartite.log"

echo "== results"
tail -1 "$OUT/small_1to7.log"
tail -1 "$OUT/known.log"
res=0
python3 merge_chunks.py "$OUT/n8" "$CORES" 8 12346 || res=$?
echo "end $(date)"
[ "$fail" -eq 0 ] && [ "$res" -eq 0 ] || { echo "CHECKER TEST FAILED"; exit 1; }
