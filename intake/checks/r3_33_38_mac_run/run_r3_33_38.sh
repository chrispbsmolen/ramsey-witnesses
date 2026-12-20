#!/bin/bash
# Checks the six graphs R(3,33) to R(3,38) of the 2026 circulant paper (Coniglio, Furini, Ljubic, San Segundo,
# Thuerauf, Traversi, Table 7) with the repository's clique.c, one core per graph (6 cores), at low priority.
# Run of 20 Dec 2026 (Christopher: "oh, then that is fine to check the,"): these six passed on 14 and 15 Dec in a cloud
# workspace whose outputs were not kept, so they are run again here and the answers kept.
# Each graph is checked whole: clique.c --sym looks only for independent sets through vertex 0, which is exact because a
# circulant graph is vertex transitive (the rotation is checked on the published file separately). The triangle check
# runs on each whole graph too. Keeps the Mac awake and keeps running after Terminal is closed. Run it again after a
# restart: graphs with an answer are skipped. Progress: bash status.sh
set -euo pipefail
D="$HOME/r3_checks_33_38"   # the run folder on the Mac
C="$HOME/ramsey-witnesses/clique.c"   # a clone of this repository
cd "$D"
[ -f "$C" ] || { echo "STOP: clique.c not found at $C"; exit 1; }
cc -O3 -o clique "$C"
mkdir -p graphs out
python3 make_graphs.py lists_33_38.json graphs >/dev/null
for g in graphs/R3_*_t*.txt; do echo "$(basename $g) triangle: $(./clique 3 --sym < $g 2>/dev/null)"; done > out/triangles.txt
cat out/triangles.txt
cat > graph.sh <<'P'
#!/bin/bash
# One graph. An answer is kept only if clique answered NONE or FOUND, so a stopped or killed run is never counted.
f="$1"; b=$(basename "$f" .txt); n=$(echo "$b" | cut -d_ -f2)
grep -q -E '^(NONE|FOUND)' "out/$b.out" 2>/dev/null && exit 0
s=$(date +%s); r=$(./clique $n --sym --complement < "$f" 2>/dev/null) || true; e=$(date +%s)
case "$r" in
  NONE*|FOUND*) echo "$r seconds $((e-s))" > "out/$b.tmp" && mv "out/$b.tmp" "out/$b.out" ;;
  *) echo "no answer (\"$r\") after $((e-s)) seconds, $(date '+%Y-%m-%d %H:%M')" >> "out/$b.stopped"; exit 1 ;;
esac
P
chmod +x graph.sh
ls graphs/R3_*_t*.txt | sort -t_ -k2,2n > queue.txt
echo "started $(date '+%Y-%m-%d %H:%M %Z'), $(wc -l < queue.txt) graphs" >> log.txt
nohup caffeinate -i nice -n 10 xargs -P 6 -n 1 ./graph.sh < queue.txt > /dev/null 2>&1 &
echo "Running on 6 cores in the background. Progress: bash $D/status.sh"
