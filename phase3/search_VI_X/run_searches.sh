#!/bin/bash
# The computer searches for Tables VI to X (approved by Christopher Smolen, 8 Dec 2026: the 26 entries with neither a
# construction nor a file, then VII B10/C4 and IXa B4/B9). Run from the repository root:
#   bash phase3/search_VI_X/run_searches.sh
# Each search writes its output to phase3/search_VI_X/logs/<id>.txt (the command first) and, when it finds a coloring,
# the coloring to phase3/search_VI_X/found/<id>.colormat. The four circulant entries of Table VIII are rebuilt by
# phase3/build_VI_X.py from their distance sets; their search output is logs/circ_search_<id>.txt.
set -euo pipefail
D=phase3/search_VI_X
sat() {   # sat TABLE G H N [options]
  local id="$1_$2_$3_n$4"
  { echo "command: python3 $D/sat_search.py $(echo "${*:2}")"; python3 "$D/sat_search.py" "$2" "$3" "$4" "${@:5}"; } > "$D/logs/$id.txt"
  if grep -q '^FOUND' "$D/logs/$id.txt"; then sed -n '/^FOUND/,$p' "$D/logs/$id.txt" | tail -n +2 > "$D/found/$id.colormat"; fi
  echo "$id: $(grep -m1 '^FOUND\|^NONE' "$D/logs/$id.txt")"
}
circ() {  # circ TABLE G H N
  local id="$1_$2_$3_n$4"
  { echo "command: python3 $D/circ_search.py $2 $3 $4"; python3 "$D/circ_search.py" "$2" "$3" "$4"; } > "$D/logs/circ_search_$id.txt"
  echo "$id (circulant): $(tail -n 1 "$D/logs/circ_search_$id.txt")"
}
for e in "VI W5 C4 8" "VII B3 C4 8" "VII B3 C5 9" "VII B4 C4 10" "VII B5 C4 11" "VII B6 C4 12" "VII B7 C4 15" \
         "VII B8 C4 16" "VII B9 C4 17" "VII B10 C4 18" "VII B11 C4 19" "VII B8 C6 16" "VII B9 C6 17" "VII B10 C6 18" \
         "IXa B2 B3 10" "IXa B2 B4 12" "IXa B2 B6 16" "IXa B2 B7 17" "IXa B3 B4 14"; do
  sat $e
done
sat VI W9 C4 11 --lazy-wheels
sat VI W9 C6 12 --lazy-wheels
sat IXa B4 B9 26 --blocks=2
sat IXa B5 B9 27 --blocks=3
sat VIII W4 W6 18 --lazy-wheels --blocks=9
for e in "VIII W4 W5 16" "VIII W5 W5 14" "VIII W5 W6 16" "VIII W6 W6 16"; do
  circ $e
done
