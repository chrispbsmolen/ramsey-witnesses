"""Test of the book check by book.c and book_count.py (registration, Amendment 4).

check_subgraph_colormat.py (with --tables-VI-X) decides whether a color contains the book B_n = K2 + nK1 (n >= 2,
B2 = K4 - e) with book.c and book_count.py: a graph contains B_n exactly when one of its edges has n common neighbors.
This test runs both programs on every graph on 1 to 8 vertices (nauty geng) for B2 to B6 and compares each answer with
the brute-force count of test_small.py, with its own graph6 reader. Any disagreement is a failure (kill criterion 1).

Usage: python3 test_book.py GENG OUTDIR [maxn] [--chunk=i/k]
"""
import os
import subprocess
import sys

import numpy as np

import check_subgraph_colormat as csc
import patterns
from test_small import brute_counts, decode_g6

PATTERNS = [f"B{n}" for n in range(2, 7)]


def main():
    geng, outdir = sys.argv[1], sys.argv[2]
    args = [a for a in sys.argv[3:] if not a.startswith("--chunk")]
    maxn = int(args[0]) if args else 8
    ci, ck = 0, 1
    for a in sys.argv[3:]:
        if a.startswith("--chunk"):
            ci, ck = map(int, a.split("=", 1)[1].split("/"))
    os.makedirs(outdir, exist_ok=True)
    log = open(os.path.join(outdir, f"book_chunk{ci}of{ck}.txt"), "w")
    total = disagree = found = 0
    for n in range(1, maxn + 1):
        g6s = subprocess.run([geng, "-q", str(n)], capture_output=True, text=True, check=True).stdout.split()
        mine = [(i, s) for i, s in enumerate(g6s) if i % ck == ci]
        if not mine:
            continue
        As = np.array([decode_g6(s) for _, s in mine])
        for nm in PATTERNS:
            k, edges = patterns.parse(nm)
            b = csc.book_pages(nm)
            if b is None:
                raise SystemExit(f"{nm} not taken as a book")
            counts = brute_counts(As, k, edges) if k <= n else [0] * len(mine)
            for (idx, s), A, cnt in zip(mine, As, counts):
                rows = [["1" if A[i, j] else "0" for j in range(n)] for i in range(n)]
                res = csc.run_book_pair(rows, 1, b)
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
