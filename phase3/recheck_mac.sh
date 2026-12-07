#!/bin/bash
# Re-check every phase 3 witness with the tested checkers, on a Mac or any Unix machine.
# usage: bash phase3/recheck_mac.sh [PARTS]     (run from the repository root; default 12 parallel parts)
#
# Rebuilds the 144 Table Va and 37 Chvatal-Harary colorings from phase3/cells_V.csv, checks each with
# intake/subgraph/check_subgraph_colormat.py (both checkers, planted and one-vertex-larger controls), checks the five
# C4 colorings from the authors' graphs (none is stored: K7 and K8 are read again from the author copy of Radziszowski
# and Tse, K10 from the arXiv e-print, K11 and K12 from House of Graphs),
# and confirms that every rebuilt coloring is byte for byte the stored witness or has the SHA-256 in coverage.csv.
# Every check record carries the SHA-256 of the checker sources it ran. Output: ./recheck_<time>/.
# Exits non-zero if any check fails, any rebuilt file differs, or any part fails.
set -euo pipefail
PARTS=${1:-12}
OUT="recheck_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$OUT"
exec > >(tee "$OUT/recheck.log") 2>&1
echo "start $(date)"

echo "== sha256 of the checker sources"
shasum -a 256 intake/subgraph/subg.c intake/subgraph/subg_vf2.py intake/subgraph/patterns.py \
  intake/subgraph/check_subgraph_colormat.py clique.c phase2/scripts_as_run/build_round2/checker/gen0.c \
  phase3/build_V.py phase3/build_Vb.py phase3/cells_V.csv

echo "== python environment"
python3 -m venv "$OUT/.venv"
"$OUT/.venv/bin/pip" install --quiet numpy==2.5.3 networkx==3.7 pillow==12.3.0 pypdfium2==5.13.0
PY="$OUT/.venv/bin/python"
"$PY" -c 'import sys, numpy, networkx; print(sys.version.split()[0], numpy.__version__, networkx.__version__)'

echo "== build subg"
cc -O2 -Wall -o intake/subgraph/subg intake/subgraph/subg.c

echo "== checks, $PARTS parts each for Table Va and Table Vb, and the five C4 colorings from authors' graphs"
pids=()
for i in $(seq 0 $((PARTS - 1))); do
  "$PY" phase3/build_V.py phase3/cells_V.csv "$OUT/Va" --part="$i/$PARTS" > "$OUT/Va_part$i.log" 2>&1 & pids+=($!)
done
for i in 0 1 2 3; do
  "$PY" phase3/build_Vb.py phase3/cells_V.csv "$OUT/Vb" --part="$i/4" > "$OUT/Vb_part$i.log" 2>&1 & pids+=($!)
done
mkdir -p "$OUT/Vb_c4/checks" "$OUT/Vb_c4/witnesses"
# K11 and K12 are not stored (no license is stated for House of Graphs 44167); rebuild them from the published record.
curl -sS -o "$OUT/Vb_c4/graph44167.json" https://houseofgraphs.org/api/graphs/44167
# The API reply also carries a view counter, so the graph itself (its adjacency list) is what is compared.
"$PY" -c 'import json, hashlib, sys; a = json.dumps(json.load(open(sys.argv[1]))["adjacencyList"], separators=(",", ":")); print(hashlib.sha256(a.encode()).hexdigest())' "$OUT/Vb_c4/graph44167.json" \
  | grep -qx 3ae6bdf5109707801a42d5dd12a3849fe47bf4f66a0025cf5f2547ec230ee4a6 || { echo "House of Graphs 44167: adjacency list differs from the one checked"; exit 1; }
# K7 and K8 are not stored (no license stated); read them again from the printed matrices of the author copy,
# rendered at 220 dpi (pypdfium2 gives the same images as pdftoppm -r 220 here).
curl -sS -o "$OUT/Vb_c4/paper42.pdf" https://www.cs.rit.edu/~spr/PUBL/paper42.pdf
echo "205baf022e6994c6c56433dafc5dc661bf8491aa24296cc59ca979c4b5047043  $OUT/Vb_c4/paper42.pdf" | shasum -a 256 -c -
"$PY" -c 'import sys, pypdfium2 as p; d = p.PdfDocument(sys.argv[1]); [d[i].render(scale=220 / 72).to_pil().save(f"{sys.argv[2]}/pg-{i + 1:02d}.png") for i in (8, 9)]' \
  "$OUT/Vb_c4/paper42.pdf" "$OUT/Vb_c4"
"$PY" phase3/scripts/read_matrix_image.py "$OUT/Vb_c4/pg-09.png" 21 620 270 1300 1110 > "$OUT/Vb_c4/k7.txt"
"$PY" phase3/scripts/rat_to_colormat.py "$OUT/Vb_c4/k7.txt" 45 "$OUT/Vb_c4/witnesses/Vb_C4_K7_n21_RaT.colormat"
"$PY" phase3/scripts/read_matrix_image.py "$OUT/Vb_c4/pg-10.png" 25 560 270 1350 1275 > "$OUT/Vb_c4/k8.txt"
"$PY" phase3/scripts/rat_to_colormat.py "$OUT/Vb_c4/k8.txt" 60 "$OUT/Vb_c4/witnesses/Vb_C4_K8_n25_RaT.colormat"
# K10 is not stored (arXiv's license to distribute only); rebuild it from the arXiv e-print of 1310.3017v1.
curl -sS -L -o "$OUT/Vb_c4/lalr.tar.gz" https://arxiv.org/e-print/1310.3017v1
echo "9805f4dcf8132dc9131e6d35a691722f4fe5f51264a64702e5cf6b37f7c5e2fa  $OUT/Vb_c4/lalr.tar.gz" | shasum -a 256 -c -
mkdir -p "$OUT/Vb_c4/lalr" && tar xzf "$OUT/Vb_c4/lalr.tar.gz" -C "$OUT/Vb_c4/lalr" liv_adj.tex
"$PY" phase3/scripts/extract_lalr_h1.py "$OUT/Vb_c4/lalr/liv_adj.tex" "$OUT/Vb_c4/witnesses/Vb_C4_K10_n35_H1_LaLR.colormat"
"$PY" phase3/scripts/hog_to_colormat.py "$OUT/Vb_c4/graph44167.json" \
  "$OUT/Vb_c4/witnesses/Vb_C4_K11_n39_VO_HoG44167.colormat" "$OUT/Vb_c4/witnesses/Vb_C4_K12_n42_BoRa_from_HoG44167.colormat"
shasum -a 256 "$OUT/Vb_c4/witnesses/Vb_C4_K7_n21_RaT.colormat" "$OUT/Vb_c4/witnesses/Vb_C4_K8_n25_RaT.colormat" \
  "$OUT/Vb_c4/witnesses/Vb_C4_K10_n35_H1_LaLR.colormat" "$OUT/Vb_c4/witnesses/Vb_C4_K11_n39_VO_HoG44167.colormat" \
  "$OUT/Vb_c4/witnesses/Vb_C4_K12_n42_BoRa_from_HoG44167.colormat"
for spec in K7:21:RaT K8:25:RaT K10:35:H1_LaLR K11:39:VO_HoG44167 K12:42:BoRa_from_HoG44167; do
  IFS=: read -r k n tag <<< "$spec"
  f="Vb_C4_${k}_n${n}_${tag}"
  w="$OUT/Vb_c4/witnesses/$f.colormat"
  "$PY" intake/subgraph/check_subgraph_colormat.py "$w" "C4/$k" "$OUT/Vb_c4/checks/$f" \
    --extend=0:0-$((n - 1)):1 --extend=1:0-$((n - 1)):0 > "$OUT/Vb_c4_$k.log" 2>&1 & pids+=($!)
done
fail=0
for p in "${pids[@]}"; do wait "$p" || fail=1; done
echo "parts finished, failures: $fail"

echo "== results"
res=0
"$PY" - "$OUT" <<'EOF' || res=$?
import glob, json, os, sys, filecmp
out = sys.argv[1]
records = sorted(glob.glob(os.path.join(out, "*", "checks", "*", "checks.jsonl")))
bad = []
for r in records:
    L = [json.loads(l) for l in open(r)]
    s = [x for x in L if x["check"] == "summary"]
    if not s or s[-1]["result"] != "PASS":
        bad.append(r)
print(f"check records: {len(records)}, not PASS: {len(bad)}")
for b in bad:
    print("  NOT PASS:", b)
built = sorted(glob.glob(os.path.join(out, "Va", "witnesses", "*.colormat")) +
               glob.glob(os.path.join(out, "Vb", "witnesses", "*.colormat")))
diff = [w for w in built if not filecmp.cmp(w, os.path.join("phase3", "witnesses", os.path.basename(w)[:2],
                                                            os.path.basename(w)), shallow=False)]
print(f"rebuilt colorings: {len(built)}, differing from the stored witness: {len(diff)}")
for d in diff:
    print("  DIFFERS:", d)
import csv, hashlib
want = {r["H"]: r["sha256"] for r in csv.DictReader(open("phase3/coverage.csv"))
        if r["table"] == "Vb" and r["G"] == "C4" and r["stored"] == "no" and r["sha256"]}
unstored = []
for k, cid in (("K7", "Vb_C4_K7_n21_RaT"), ("K8", "Vb_C4_K8_n25_RaT"), ("K10", "Vb_C4_K10_n35_H1_LaLR"),
               ("K11", "Vb_C4_K11_n39_VO_HoG44167"), ("K12", "Vb_C4_K12_n42_BoRa_from_HoG44167")):
    h = hashlib.sha256(open(os.path.join(out, "Vb_c4", "witnesses", cid + ".colormat"), "rb").read()).hexdigest()
    if h != want.get(k):
        unstored.append(cid)
print(f"colorings rebuilt from their sources and not stored: 5, SHA-256 differing from coverage.csv: {len(unstored)}")
for u in unstored:
    print("  DIFFERS:", u)
ok = len(records) == 186 and not bad and len(built) == 181 and not diff and not unstored
print("RECHECK:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
EOF
echo "end $(date)"
[ "$fail" -eq 0 ] && [ "$res" -eq 0 ] || { echo "RECHECK FAILED"; exit 1; }
