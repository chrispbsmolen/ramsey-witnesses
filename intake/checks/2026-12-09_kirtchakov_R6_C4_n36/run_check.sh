#!/bin/bash
# Intake check of issue #5: R_6(C4) >= 37, Daniel Kirtchakov's coloring of K36 (registration/REGISTRATION_intake.md,
# Amendment 1). Run from the repository root: bash intake/checks/2026-12-09_kirtchakov_R6_C4_n36/run_check.sh
# It fetches the file from its Zenodo record, checks its SHA-256, writes it as a color matrix, checks every color with
# intake/subgraph/check_subgraph_colormat.py (subg.c and VF2 for C4, a planted copy and a one-vertex-larger control in
# every color) and computes the canonical hash. The pynauty 2.8.8.1 source package must be in intake/subgraph/. The
# checker's C programs are compiled first, as intake/subgraph/README.md and run_mac.sh compile them.
set -euo pipefail
D=intake/checks/2026-12-09_kirtchakov_R6_C4_n36
OUT="$D/run_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$OUT"
exec > >(tee "$OUT/run.log") 2>&1
echo "start $(date)"
python3 -m venv "$OUT/.venv"
"$OUT/.venv/bin/pip" install --quiet numpy==2.5.3 networkx==3.7 intake/subgraph/pynauty-2.8.8.1.tar.gz
PY="$OUT/.venv/bin/python"
"$PY" --version; "$PY" -c "import networkx, pynauty; print('networkx', networkx.__version__, 'pynauty', pynauty.__version__)"
shasum -a 256 intake/subgraph/check_subgraph_colormat.py intake/subgraph/subg.c intake/subgraph/subg_vf2.py \
  intake/subgraph/patterns.py "$D/convert.py" "$D/canon.py" "$D/run_check.sh"
( cd intake/subgraph && cc -O2 -Wall -o subg subg.c && cc -O2 -Wall -o kst kst.c && cc -O2 -Wall -o book book.c )
shasum -a 256 intake/subgraph/subg intake/subgraph/kst intake/subgraph/book
curl -sS -f -L -o "$OUT/K36_6col.txt" https://zenodo.org/api/records/24992468/files/K36_6col.txt/content
echo "c08a0724e727d8b7376b5a7cf184a0d71d42741245d6071ce2611b59427a69d4  $OUT/K36_6col.txt" | shasum -a 256 -c -
"$PY" "$D/convert.py" "$OUT/K36_6col.txt" "$OUT/R6_C4_n36_kirtchakov.colormat"
shasum -a 256 "$OUT/R6_C4_n36_kirtchakov.colormat"
# one-vertex-larger controls: in color c the new vertex is joined in color c to the two smallest color-c neighbors
# u < v of vertex 0, so u-0-v and the new vertex make a C4 in color c; it is joined in color c+1 mod 6 to the rest
EXT=$("$PY" - "$OUT/R6_C4_n36_kirtchakov.colormat" <<'PYEOF'
import sys
rows = [l.strip() for l in open(sys.argv[1]) if l.strip()]
args = []
for c in range(6):
    u, v = sorted(j for j in range(1, len(rows)) if rows[0][j] == str(c))[:2]
    args.append(f"--extend={c}:{u},{v}:{(c + 1) % 6}")
print(" ".join(args))
PYEOF
)
echo "controls: $EXT"
"$PY" intake/subgraph/check_subgraph_colormat.py "$OUT/R6_C4_n36_kirtchakov.colormat" C4/C4/C4/C4/C4/C4 "$OUT/checks" $EXT
echo "canonical hash: $("$PY" "$D/canon.py" "$OUT/R6_C4_n36_kirtchakov.colormat" 6)"
echo "end $(date)"
echo "ISSUE5 CHECK: PASS"
