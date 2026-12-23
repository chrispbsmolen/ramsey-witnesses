#!/bin/bash
# Intake check of issue #6: R_5(K2,3) >= 43, Daniel Kirtchakov's coloring of K42 (registration/REGISTRATION_intake.md,
# Amendments 1 and 4: the survey states no lower bound for R_5(K2,3)).
# Run from the repository root: bash intake/checks/2026-12-22_kirtchakov_R5_K2_3_n42/run_check.sh FILE
# FILE is K42_5col.txt of Zenodo record 10.5281/zenodo.25005673. Zenodo refused scripted downloads on 22 December 2026,
# so the file is given as an argument. The script checks its SHA-256 against the value given in issue #6, writes it as
# a color matrix, checks every color with intake/subgraph/check_subgraph_colormat.py (kst.c and kst_count.py for
# K2,3, registration/REGISTRATION_phase3.md Amendment 3; a planted copy and a one-vertex-larger control in every color)
# and computes the canonical hash.
set -euo pipefail
D=intake/checks/2026-12-22_kirtchakov_R5_K2_3_n42
IN="$1"
OUT="$D/run_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$OUT"
exec > >(tee "$OUT/run.log") 2>&1
echo "start $(date)"
python3 -m venv "$OUT/.venv"
"$OUT/.venv/bin/pip" install --quiet networkx==3.7 pynauty
PY="$OUT/.venv/bin/python"
"$PY" --version; "$PY" -c "import networkx, pynauty; print('networkx', networkx.__version__, 'pynauty', pynauty.__version__)"
sha() { if command -v shasum >/dev/null 2>&1; then shasum -a 256 "$@"; else sha256sum "$@"; fi; }
sha intake/subgraph/check_subgraph_colormat.py intake/subgraph/kst.c intake/subgraph/kst_count.py \
  intake/subgraph/patterns.py "$D/convert.py" "$D/canon.py" "$D/run_check.sh"
( cd intake/subgraph && cc -O2 -Wall -o subg subg.c && cc -O2 -Wall -o kst kst.c && cc -O2 -Wall -o book book.c )
sha intake/subgraph/subg intake/subgraph/kst intake/subgraph/book
[ "$(sha "$IN" | cut -d' ' -f1)" = 2583053ff095ce888428b2642fa81aad8de7b53470b8b0b529f9784df5ef4426 ] || { echo "STOP: the file is not the published one"; exit 1; }
echo "input SHA-256 2583053ff095ce888428b2642fa81aad8de7b53470b8b0b529f9784df5ef4426: OK"
"$PY" "$D/convert.py" "$IN" "$OUT/R5_K2x3_n42_kirtchakov.colormat"
sha "$OUT/R5_K2x3_n42_kirtchakov.colormat"
# one-vertex-larger controls: in color c the new vertex is joined in color c to the three smallest color-c neighbors of
# vertex 0, so vertex 0 and the new vertex have three common neighbors in color c, a K2,3; it is joined in color
# c+1 mod 5 to the rest
EXT=$("$PY" - "$OUT/R5_K2x3_n42_kirtchakov.colormat" <<'PYEOF'
import sys
rows = [l.strip() for l in open(sys.argv[1]) if l.strip()]
args = []
for c in range(5):
    t = sorted(j for j in range(1, len(rows)) if rows[0][j] == str(c))[:3]
    args.append(f"--extend={c}:{','.join(map(str, t))}:{(c + 1) % 5}")
print(" ".join(args))
PYEOF
)
echo "controls: $EXT"
"$PY" intake/subgraph/check_subgraph_colormat.py "$OUT/R5_K2x3_n42_kirtchakov.colormat" K2,3/K2,3/K2,3/K2,3/K2,3 "$OUT/checks" $EXT
echo "canonical hash: $("$PY" "$D/canon.py" "$OUT/R5_K2x3_n42_kirtchakov.colormat" 5)"
echo "end $(date)"
echo "ISSUE6 CHECK: PASS"
