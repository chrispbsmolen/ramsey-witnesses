"""book_count.py: does color C of a coloring contain the book B_n = K2 + nK1 (n >= 2)? Second, independent program
(Python, own reader; registration, Amendment 4).

A graph contains B_n exactly when one of its edges has at least n common neighbors. For every pair of vertices joined
in the color, this program counts the vertices joined to both, with Python sets.

usage: python3 book_count.py FILE COLOR N  -> prints "FOUND u v" or "NONE"
"""
import sys


def main():
    path, color, need = sys.argv[1], sys.argv[2], int(sys.argv[3])
    rows = []
    with open(path) as f:
        for line in f:
            d = [c for c in line if c.isdigit()]
            if d:
                rows.append(d)
    n = len(rows)
    if any(len(r) != n for r in rows):
        raise SystemExit("not square")
    nbrs = [set() for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j and rows[i][j] == color:
                if rows[j][i] != color:
                    raise SystemExit("not symmetric")
                nbrs[i].add(j)
    for u in range(n):
        for v in sorted(nbrs[u]):
            if v > u and len(nbrs[u] & nbrs[v]) >= need:
                print("FOUND", u, v)
                return
    print("NONE")


if __name__ == "__main__":
    main()
