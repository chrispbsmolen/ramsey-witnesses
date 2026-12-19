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
