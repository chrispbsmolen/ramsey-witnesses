#!/bin/bash
# Checks the six graphs R(3,39) to R(3,44) of the 2026 circulant paper with the repository's clique.c,
# using 12 of the Mac's 16 cores (Christopher, 15 Dec 2026: "no 12 is fine"), at low priority.
# Each graph's check is split into independent pieces (make_split.py says why that is exact), and all pieces of
# all six graphs go through one queue, smallest graph first. Keeps running after Terminal is closed and keeps the
# Mac awake. Run it again after a restart: finished pieces are skipped. Progress: bash status.sh
set -euo pipefail
D="$HOME/r3_checks"   # the run folder on the Mac
C="$HOME/ramsey-witnesses/clique.c"   # a clone of this repository
cd "$D"
[ -f "$C" ] || { echo "STOP: clique.c not found at $C"; exit 1; }
cc -O3 -o clique "$C"
mkdir -p pieces out
for n in 39 40 41 42 43 44; do
  [ -n "$(ls pieces/R3_${n}_v*.txt 2>/dev/null | head -1)" ] || python3 make_split.py lists_39_44.json $n pieces
done
# triangle check of each whole graph (instant)
python3 make_graphs.py lists_39_44.json pieces >/dev/null
for g in pieces/R3_*_t*.txt; do echo "$(basename $g) triangle: $(./clique 3 --sym < $g 2>/dev/null)"; done > out/triangles.txt
cat out/triangles.txt
cat > piece.sh <<'P'
#!/bin/bash
# One piece. A result is kept only if clique answered NONE or FOUND, so a stopped or killed piece is never counted as
# done and runs again on the next start.
f="$1"; b=$(basename "$f" .txt); n=$(echo "$b" | cut -d_ -f2)
grep -q -E '^(NONE|FOUND)' "out/$b.out" 2>/dev/null && exit 0
s=$(date +%s); r=$(./clique $((n-2)) --complement < "$f" 2>/dev/null) || true; e=$(date +%s)
case "$r" in
  NONE*|FOUND*) echo "$r seconds $((e-s))" > "out/$b.tmp" && mv "out/$b.tmp" "out/$b.out" ;;
  *) echo "no answer (\"$r\") after $((e-s)) seconds, $(date '+%Y-%m-%d %H:%M')" >> "out/$b.stopped"; exit 1 ;;
esac
P
chmod +x piece.sh
ls pieces/R3_*_v*.txt | sort -t_ -k2,2n -k3,3 > queue.txt
echo "started $(date '+%Y-%m-%d %H:%M'), $(wc -l < queue.txt) pieces" >> log.txt
nohup caffeinate -i nice -n 10 xargs -P 12 -n 1 ./piece.sh < queue.txt > /dev/null 2>&1 &
echo "Running on 12 cores in the background. Progress: bash $D/status.sh"
