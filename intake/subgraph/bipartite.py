"""Bipartiteness of one color of a color matrix, second implementation (the phase-3 registration, Amendment 5).

usage: python3 bipartite.py COLORMAT COLOR    prints BIPARTITE or NOT_BIPARTITE
Its own reader of the color matrix (n lines of n digits, whitespace ignored, the diagonal ignored). The method is a
depth-first 2-coloring with an explicit stack, every component (different from bipartite.c's breadth-first search).
"""
import sys


def read(path):
    rows = []
    with open(path, "rb") as f:
        for line in f.read().decode("ascii").split("\n"):
            r = "".join(ch for ch in line if not ch.isspace())
            if r:
                if not r.isdigit():
                    raise SystemExit("bipartite.py: bad character")
                rows.append(r)
    n = len(rows)
    if any(len(r) != n for r in rows):
        raise SystemExit("bipartite.py: not square")
    return rows


def main():
    rows = read(sys.argv[1])
    c = sys.argv[2]
    n = len(rows)
    adj = [[j for j in range(n) if j != i and rows[i][j] == c] for i in range(n)]
    side = [None] * n
    for s in range(n):
        if side[s] is not None:
            continue
        side[s] = 0
        stack = [s]
        while stack:
            u = stack.pop()
            for w in adj[u]:
                if side[w] is None:
                    side[w] = 1 - side[u]
                    stack.append(w)
                elif side[w] == side[u]:
                    print("NOT_BIPARTITE")
                    return
    print("BIPARTITE")


if __name__ == "__main__":
    main()
