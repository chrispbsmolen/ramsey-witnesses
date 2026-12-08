#!/bin/bash
# Fetch the published sources of Tables VI to X into SRC for phase3/build_VI_X.py.
# usage: bash phase3/fetch_VI_X.sh SRC [CACHE]
# A file already in CACHE (an earlier fetch) is copied instead of fetched. build_VI_X.py checks every file against
# its SHA-256 before use, so a cached copy is used only if it is byte for byte the published one.
set -euo pipefail
SRC=${1:-VI_X_sources}
CACHE=${2:-}
mkdir -p "$SRC"
get() {   # get NAME URL
  if [ -n "$CACHE" ] && [ -f "$CACHE/$1" ]; then cp "$CACHE/$1" "$SRC/$1"; echo "  $1 from $CACHE"; return; fi
  curl -sS -f -L -o "$SRC/$1" "$2"
  echo "  $1 fetched"
}
repo() {   # repo NAME URL COMMIT
  if [ -n "$CACHE" ] && [ -d "$CACHE/$1/.git" ]; then
    cp -R "$CACHE/$1" "$SRC/"
  else
    [ -d "$SRC/$1" ] || git clone -q "$2" "$SRC/$1"
  fi
  git -C "$SRC/$1" checkout -q "$3"
  echo "  $1 at $3"
}
repo circulant-Ramsey https://github.com/Steven-VO/circulant-Ramsey f972741192120565db444cfe88ed3c326ba35982
repo ramsey-books-wheels https://github.com/gwen-mckinley/ramsey-books-wheels a4809717b5d3c0083292c72e83fdbfbb22092d15
get we2.pdf https://arxiv.org/pdf/2410.03625v2
get linp.pdf https://arxiv.org/pdf/1909.13533v3
get zhaow.pdf https://arxiv.org/pdf/2211.02338v2
echo "sources ready in $SRC"
