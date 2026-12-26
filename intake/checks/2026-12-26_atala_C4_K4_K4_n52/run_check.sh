#!/bin/bash
# Intake check of issue #9: R(C4,K4,K4) >= 53, Yair Nik Atala Ríos's coloring of K52 (registration/REGISTRATION_intake.md,
# Amendment 1; survey DS1 rev. 18, 6.3.3(a) p.64 and 6.5(d) p.68, a text bound within registration/REGISTRATION_phase3.md "Scope").
# Run from the repository root: bash intake/checks/2026-12-26_atala_C4_K4_K4_n52/run_check.sh FILE
# FILE is the coloring file of Zenodo record 10.5281/zenodo.25666060 (its name is in the intake row). Zenodo refused scripted
# downloads, so the file is given as an argument; it was read in a web browser from the record on 26 December 2026, and
# its SHA-256 below is the one computed there, which the copy rebuilt here matches (as does the MD5 Zenodo lists). The
# script checks it, writes the file as a color matrix, checks every color with intake/subgraph/check_subgraph_colormat.py
# (clique.c and gen0 for K4; the same two programs through common neighborhoods for K4-e; subg.c and VF2 for C4; a
# planted copy and a one-vertex-larger control in every color) and computes the canonical hash.
set -euo pipefail
D=intake/checks/2026-12-26_atala_C4_K4_K4_n52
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
sha intake/subgraph/check_subgraph_colormat.py intake/subgraph/patterns.py clique.c \
  phase2/scripts_as_run/build_round2/checker/gen0.c "$D/convert.py" "$D/canon.py" "$D/run_check.sh"
[ "$(sha "$IN" | cut -d' ' -f1)" = f0acc32402a83c40ea1e199e73ba3c32f402a3fe41b2683b51b03444fe791ac6 ] || { echo "STOP: the file is not the published one"; exit 1; }
echo "input SHA-256 f0acc32402a83c40ea1e199e73ba3c32f402a3fe41b2683b51b03444fe791ac6: OK"
# subg.c is compiled here, as intake/subgraph/README.md says (the binary is not kept in the repository)
( cd intake/subgraph && cc -O2 -Wall -o subg subg.c )
"$PY" "$D/convert.py" "$IN" "$OUT/C4_K4_K4_n52_atala.colormat"
sha "$OUT/C4_K4_K4_n52_atala.colormat"
# one-vertex-larger controls: in a K4 or K4-e color c the new vertex is joined in color c to the first triangle of
# color c (in lexicographic order), which makes a K4 in color c (K4 contains K4-e); in the C4 color it is joined in
# that color to the two ends of the first path of length 2 of that color, which makes a C4; it is joined in another
# color to the rest
EXT=$("$PY" - "$OUT/C4_K4_K4_n52_atala.colormat" "C4/K4/K4" <<'PYEOF'
import itertools, sys
rows = [l.strip() for l in open(sys.argv[1]) if l.strip()]
pats = sys.argv[2].split("/")
n = len(rows)
args = []
for c, p in enumerate(pats):
    if p == "C4":
        a, x, b = next((a, x, b) for x in range(n) for a, b in itertools.combinations(range(n), 2)
                       if x not in (a, b) and rows[a][x] == str(c) and rows[x][b] == str(c))
        t = (a, b)
    else:
        t = next(t for t in itertools.combinations(range(n), 3) if all(rows[a][b] == str(c) for a, b in itertools.combinations(t, 2)))
    args.append(f"--extend={c}:{','.join(map(str, t))}:{(c + 1) % 3}")
print(" ".join(args))
PYEOF
)
echo "controls: $EXT"
"$PY" intake/subgraph/check_subgraph_colormat.py "$OUT/C4_K4_K4_n52_atala.colormat" C4/K4/K4 "$OUT/checks" $EXT
echo "canonical hash: $("$PY" "$D/canon.py" "$OUT/C4_K4_K4_n52_atala.colormat" 3)"
echo "end $(date)"
echo "ISSUE9 CHECK: PASS"
