"""Test of the K_s,t check by kst.c and kst_count.py (registration, Amendment 3).

check_subgraph_colormat.py decides whether a color contains K_s,t with kst.c and kst_count.py: a graph contains
K_s,t exactly when some s vertices have at least t common neighbors. This test runs both programs on every graph
on 1..8 vertices (nauty geng) for K1,t (t = 2..7), K2,t (t = 3..6; K2,2 = C4 stays with subg.c and VF2) and K3,t (t = 3..5), and compares each answer
with a brute-force count of copies over every injective map (test_small.py's count, with its own graph6 reader).
Any disagreement is a failure (kill criterion 1).

Usage: python3 test_kst.py GENG OUTDIR [maxn] [--chunk=i/k]
"""
import os
import subprocess
import sys

import numpy as np

import check_subgraph_colormat as csc
import patterns
from test_small import brute_counts, decode_g6

PATTERNS = [f"K1,{t}" for t in range(2, 8)] + [f"K2,{t}" for t in range(3, 7)] + [f"K3,{t}" for t in range(3, 6)]


def main():
    geng, outdir = sys.argv[1], sys.argv[2]
    args = [a for a in sys.argv[3:] if not a.startswith("--chunk")]
    maxn = int(args[0]) if args else 8
    ci, ck = 0, 1
    for a in sys.argv[3:]:
        if a.startswith("--chunk"):
            ci, ck = map(int, a.split("=", 1)[1].split("/"))
    os.makedirs(outdir, exist_ok=True)
    log = open(os.path.join(outdir, f"kst_chunk{ci}of{ck}.txt"), "w")
    total = disagree = found = 0
    for n in range(1, maxn + 1):
        g6s = subprocess.run([geng, "-q", str(n)], capture_output=True, text=True, check=True).stdout.split()
        mine = [(i, s) for i, s in enumerate(g6s) if i % ck == ci]
        if not mine:
            continue
        As = np.array([decode_g6(s) for _, s in mine])
        for nm in PATTERNS:
            k, edges = patterns.parse(nm)
            st = csc.complete_bipartite_sides(nm)
            if st is None:
                raise SystemExit(f"{nm} not taken as complete bipartite")
            counts = brute_counts(As, k, edges) if k <= n else [0] * len(mine)
            for (idx, s), A, cnt in zip(mine, As, counts):
                rows = [["1" if A[i, j] else "0" for j in range(n)] for i in range(n)]
                res = csc.run_kst_pair(rows, 1, *st)
                exp = "found" if cnt > 0 else "none"
                total += 1
                found += exp == "found"
                for tool, (word, _, _) in res.items():
                    if word != exp:
                        disagree += 1
                        log.write(f"DISAGREE n={n} host={idx} {s} {nm} brute={cnt} {tool}={word}\n")
        log.write(f"n={n}: {len(mine)} hosts done\n")
        log.flush()
    line = f"TOTAL host-pattern pairs {total}, with a copy {found}, disagreements {disagree}: " + \
        ("PASS" if disagree == 0 else "FAIL")
    log.write(line + "\n")
    print(line)
    sys.exit(0 if disagree == 0 else 1)


if __name__ == "__main__":
    main()
