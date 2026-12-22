#!/bin/bash
# Intake check of issue #7: R(K4,K4,K4-e) >= 56, Julian Germek's coloring of K55 (registration/REGISTRATION_intake.md,
# Amendment 1; survey DS1 rev. 18, 6.5(c) p.68, a text bound within registration/REGISTRATION_phase3.md "Scope").
# Run from the repository root: bash intake/checks/2026-12-22_germek_K4_K4_K4-e_n55/run_check.sh FILE
# FILE is the coloring file of Zenodo record 10.5281/zenodo.25529141 (its name is in the intake row). Zenodo refused scripted downloads
# on 22 December 2026, so the file is given as an argument; it is read in a web browser from the record, and its
# SHA-256 below is the one in the record's own SHA256SUMS file. The script checks it, writes the file as a color
# matrix, checks every color with intake/subgraph/check_subgraph_colormat.py (clique.c and gen0 for K4, the same two
# programs through common neighborhoods for K4-e, a planted copy and a one-vertex-larger control in every color) and
# computes the canonical hash.
set -euo pipefail
D=intake/checks/2026-12-22_germek_K4_K4_K4-e_n55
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
[ "$(sha "$IN" | cut -d' ' -f1)" = 4e9933b8d14152336d92b5b2780569ddb936d0860344f2b57dceac24b33c71f6 ] || { echo "STOP: the file is not the published one"; exit 1; }
echo "input SHA-256 4e9933b8d14152336d92b5b2780569ddb936d0860344f2b57dceac24b33c71f6: OK"
"$PY" "$D/convert.py" "$IN" "$OUT/K4_K4_K4-e_n55_germek.colormat"
sha "$OUT/K4_K4_K4-e_n55_germek.colormat"
# one-vertex-larger controls: in color c the new vertex is joined in color c to the first triangle of color c (in
# lexicographic order), which makes a K4 in color c (K4 contains K4-e); it is joined in another color to the rest
EXT=$("$PY" - "$OUT/K4_K4_K4-e_n55_germek.colormat" <<'PYEOF'
import itertools, sys
rows = [l.strip() for l in open(sys.argv[1]) if l.strip()]
n = len(rows)
args = []
for c in range(3):
    t = next(t for t in itertools.combinations(range(n), 3) if all(rows[a][b] == str(c) for a, b in itertools.combinations(t, 2)))
    args.append(f"--extend={c}:{','.join(map(str, t))}:{(c + 1) % 3}")
print(" ".join(args))
PYEOF
)
echo "controls: $EXT"
"$PY" intake/subgraph/check_subgraph_colormat.py "$OUT/K4_K4_K4-e_n55_germek.colormat" K4/K4/K4-e "$OUT/checks" $EXT
echo "canonical hash: $("$PY" "$D/canon.py" "$OUT/K4_K4_K4-e_n55_germek.colormat" 3)"
echo "end $(date)"
echo "ISSUE7 CHECK: PASS"
