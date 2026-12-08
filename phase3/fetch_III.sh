#!/bin/bash
# Fetch the published sources of Tables IIIa and IIIb into SRC for phase3/build_III.py.
# usage: bash phase3/fetch_III.sh SRC [CACHE]
# A file already in CACHE (an earlier fetch) is copied instead of fetched. build_III.py checks every file against
# its SHA-256 before use, so a cached copy is used only if it is byte for byte the published one.
set -euo pipefail
SRC=${1:-III_sources}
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
get fidytek_k4_kme.zip "https://mostwiedzy.pl/en/open-research-data/dataset-of-non-isomorphic-graphs-of-the-coloring-types-k4-km-e-n-2-m-5-1-n-r-k4-km-e,707013532732354-0/download"
get fidytek_k4e_kme.zip "https://mostwiedzy.pl/en/open-research-data/dataset-of-non-isomorphic-graphs-being-coloring-types-k4-e-km-e-n-2-m-7-1-n-r-k4-e-km-e,308120122322805-0/download"
get rk3j10.pdf https://users.cecs.anu.edu.au/~bdm/papers/rk3j10.pdf
get rk4j5_18.txt "https://c17b9e45-4ffe-40b9-a65b-ec5db9a9568d.filesusr.com/ugd/e0f46f_7e18cfce78944c2b89072855bf918b02.txt?dn=rk4j5_18.txt"
get ang2_2602.11459_eprint https://arxiv.org/e-print/2602.11459v1
get g55.42 https://cs.indstate.edu/ge/RAMSEY/g55.42
get r5.6.58 https://cs.indstate.edu/ge/RAMSEY/r5.6.58
for z in fidytek_k4_kme.zip fidytek_k4e_kme.zip; do
  [ "$(head -c 2 "$SRC/$z")" = "PK" ] || { echo "STOP: $z is not a zip file (the site may be down); nothing built"; exit 1; }
done
echo "sources ready in $SRC"
