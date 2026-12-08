"""Test of the K_k - e check by the two clique checkers (Tables III, registration's clique-check rule).

check_subgraph_colormat.py decides whether a color contains K_k - e (k >= 4) with clique.c and gen0: a graph
contains K_k - e exactly when two vertices u, v have a K_(k-2) in their common neighborhood. This test runs
that check, with each of the two programs, on every graph on 1..8 vertices (nauty geng) for k = 4..8, and
compares each answer with a brute-force count of K_k - e copies over every injective map (test_small.py's
count, with its own graph6 reader). Any disagreement is a failure (kill criterion 1).

Usage: python3 test_kme.py GENG OUTDIR [maxn] [--chunk=i/k]
"""
import os
import subprocess
import sys
import tempfile

import numpy as np

import check_subgraph_colormat as csc
import patterns
from test_small import brute_counts, decode_g6


def main():
    geng, outdir = sys.argv[1], sys.argv[2]
    args = [a for a in sys.argv[3:] if not a.startswith("--chunk")]
    maxn = int(args[0]) if args else 8
    ci, ck = 0, 1
    for a in sys.argv[3:]:
        if a.startswith("--chunk"):
            ci, ck = map(int, a.split("=", 1)[1].split("/"))
    os.makedirs(outdir, exist_ok=True)
    bindir = tempfile.mkdtemp()
    csc.build_clique_tools(bindir)
    log = open(os.path.join(outdir, f"kme_chunk{ci}of{ck}.txt"), "w")
    total = disagree = found = 0
    for n in range(1, maxn + 1):
        g6s = subprocess.run([geng, "-q", str(n)], capture_output=True, text=True, check=True).stdout.split()
        mine = [(i, s) for i, s in enumerate(g6s) if i % ck == ci]
        if not mine:
            continue
        As = np.array([decode_g6(s) for _, s in mine])
        for k in range(4, 9):
            nm = f"K{k}-e"
            kk, edges = patterns.parse(nm)
            counts = brute_counts(As, kk, edges)
            for (idx, s), A, cnt in zip(mine, As, counts):
                rows = [["1" if A[i, j] else "0" for j in range(n)] for i in range(n)]
                res = csc.run_kme_pair(bindir, rows, 1, k)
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
