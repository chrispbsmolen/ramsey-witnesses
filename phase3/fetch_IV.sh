#!/bin/bash
# Fetch the published sources of Tables IVa, IVb and IVc into SRC for phase3/build_IV.py.
# usage: bash phase3/fetch_IV.sh SRC [CACHE]
# A file already in CACHE (an earlier fetch) is copied instead of fetched. build_IV.py checks every file against
# its SHA-256 before use, so a cached copy is used only if it is byte for byte the published one.
set -euo pipefail
SRC=${1:-IV_sources}
CACHE=${2:-}
mkdir -p "$SRC"
get() {   # get NAME URL
  if [ -n "$CACHE" ] && [ -f "$CACHE/$1" ]; then cp "$CACHE/$1" "$SRC/$1"; echo "  $1 from $CACHE"; return; fi
  curl -sS -f -L -o "$SRC/$1" "$2"
  echo "  $1 fetched"
}
if [ -n "$CACHE" ] && [ -d "$CACHE/circulant-Ramsey/.git" ]; then
  cp -R "$CACHE/circulant-Ramsey" "$SRC/"
else
  [ -d "$SRC/circulant-Ramsey" ] || git clone -q https://github.com/Steven-VO/circulant-Ramsey "$SRC/circulant-Ramsey"
fi
git -C "$SRC/circulant-Ramsey" checkout -q f972741192120565db444cfe88ed3c326ba35982
get cws14.pdf https://www.cs.rit.edu/~spr/PUBL/cws14.pdf
get wsr13.pdf https://www.cs.rit.edu/~spr/PUBL/wsr13.pdf
# House of Graphs files are downloaded by hand into CACHE/hog (the site disallows automated fetching)
if [ -n "$CACHE" ] && [ -d "$CACHE/hog" ]; then cp -R "$CACHE/hog" "$SRC/"; echo "  hog/ from $CACHE"; fi
echo "sources ready in $SRC"
