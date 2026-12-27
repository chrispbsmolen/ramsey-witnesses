#!/bin/bash
# Intake check of issue #10: R(K5-e,K9) >= 81, Sam Barnes's graph on 80 vertices (DS1 rev. 18, Table IIIa p.16, row K9,
# column K5-e: 75 [Ea1]; registration/REGISTRATION_intake.md, Amendment 1).
# Run from the repository root: bash intake/checks/2026-12-26_barnes_K5-e_K9_n80/run_check.sh FILE
# FILE is the graph6 line of GitHub issue #10 of this repository, saved as R_K5-e_K9_n80.g6 (the file name the issue
# gives). It was
# read from the issue on 26 December 2026, from the issue page and from the GitHub REST API, and both copies have the
# SHA-256 below (the line with one newline). The script checks it, writes it as a color matrix in the order of the
# cell's graphs (K5-e/K9), checks every color with intake/subgraph/check_subgraph_colormat.py (clique.c and gen0 for
# the complete graph; the same two programs through common neighborhoods for K5-e; a planted copy and a
# one-vertex-larger control in every color) and computes the canonical hash.
set -euo pipefail
D=intake/checks/2026-12-26_barnes_K5-e_K9_n80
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
[ "$(sha "$IN" | cut -d' ' -f1)" = a21881ef77ffe6643a6359d75941785b283ff8491e4f260ab8ab598df352bfce ] || { echo "STOP: the file is not the one in the issue"; exit 1; }
echo "input SHA-256 a21881ef77ffe6643a6359d75941785b283ff8491e4f260ab8ab598df352bfce: OK"
W=$OUT/K5-e_K9_n80_barnes.colormat
"$PY" "$D/convert.py" "$IN" "$W"
sha "$W"
# one-vertex-larger controls: in the K5-e color the new vertex is joined in that color to three vertices of the first
# K4 of that color (in lexicographic order), which makes a K5-e (the fourth vertex of the K4 and the new vertex are the
# missing edge); in the Kk color it is joined in that color to the first K_(k-1) of that color, which makes a Kk; it is
# joined in the other color to the rest
EXT=$("$PY" - "$W" "K5-e/K9" <<'PYEOF'
import sys
rows = [l.strip() for l in open(sys.argv[1]) if l.strip()]
pats = sys.argv[2].split("/")
n = len(rows)


def first_clique(c, m):
    nb = [{j for j in range(n) if j != i and rows[i][j] == str(c)} for i in range(n)]

    def ext(cl, cand):
        if len(cl) == m:
            return cl
        for v in sorted(cand):
            r = ext(cl + [v], {u for u in cand & nb[v] if u > v})
            if r:
                return r
        return None
    return ext([], set(range(n)))


args = []
for c, p in enumerate(pats):
    if p.endswith("-e"):
        t = first_clique(c, 4)[:3]
    else:
        t = first_clique(c, int(p[1:]) - 1)
    args.append(f"--extend={c}:{','.join(map(str, t))}:{1 - c}")
print(" ".join(args))
PYEOF
)
echo "controls: $EXT"
"$PY" intake/subgraph/check_subgraph_colormat.py "$W" K5-e/K9 "$OUT/checks" $EXT
echo "canonical hash: $("$PY" "$D/canon.py" "$W" 2)"
echo "end $(date)"
echo "ISSUE10 CHECK: PASS"
