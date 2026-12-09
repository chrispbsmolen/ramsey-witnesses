"""Test of the bipartiteness check by bipartite.c and bipartite.py (the phase-3 registration, Amendment 5).

check_subgraph_colormat.py (with --tables-XII-XIII) decides that a color has no odd cycle C_m when both bipartite.c
and bipartite.py find the color bipartite. This test runs both programs on every graph on 1 to 8 vertices (nauty geng),
written as color 0 of a two-color matrix, and compares each answer with a brute-force reference. A graph on n <= 8
vertices is bipartite exactly when it has no cycle of odd length 3, 5 or 7, and test_small.py's brute force counts the
copies of C3, C5 and C7 (graph6 read by its own reader). Any disagreement is a failure (kill criterion 1).

Usage: python3 test_bipartite.py GENG OUTDIR [maxn]
"""
import os
import subprocess
import sys

import numpy as np

import patterns
from test_small import brute_counts, decode_g6

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    geng, outdir = sys.argv[1], sys.argv[2]
    maxn = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    os.makedirs(outdir, exist_ok=True)
    mfile = os.path.join(outdir, "m.txt")
    total = fails = 0
    counts = {}
    for n in range(1, maxn + 1):
        g6s = subprocess.run([geng, "-q", str(n)], capture_output=True, text=True, check=True).stdout.split()
        As = np.array([decode_g6(s) for s in g6s], dtype=np.int64)
        odd = np.zeros(len(g6s), dtype=np.int64)
        for m in (3, 5, 7):
            if m <= n:
                k, e = patterns.parse(f"C{m}")
                odd += brute_counts(As, k, e)
        nb = 0
        for h, A in enumerate(As):
            with open(mfile, "w") as f:
                for i in range(n):
                    f.write("".join("0" if i == j else ("0" if A[i][j] else "1") for j in range(n)) + "\n")
            expect = "BIPARTITE" if odd[h] == 0 else "NOT_BIPARTITE"
            got_c = subprocess.run([os.path.join(HERE, "bipartite"), mfile, "0"], capture_output=True, text=True,
                                   check=True).stdout.strip()
            got_p = subprocess.run([sys.executable, os.path.join(HERE, "bipartite.py"), mfile, "0"],
                                   capture_output=True, text=True, check=True).stdout.strip()
            total += 1
            nb += expect == "BIPARTITE"
            if got_c != expect or got_p != expect:
                fails += 1
                print(f"FAIL n={n} graph={g6s[h]} expected {expect} bipartite.c {got_c} bipartite.py {got_p}")
        counts[n] = (len(g6s), nb)
        print(f"n={n}: {len(g6s)} graphs, {nb} bipartite, all agree so far: {fails == 0}", flush=True)
    print(f"graphs {total}, failures {fails}")
    print("TEST bipartite: " + ("PASS" if fails == 0 and total > 0 else "FAIL"))
    sys.exit(0 if fails == 0 else 1)


if __name__ == "__main__":
    main()
