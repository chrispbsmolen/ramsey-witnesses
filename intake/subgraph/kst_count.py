"""kst_count.py: does color C of a coloring contain K_{s,t}? Second, independent method (Python, own reader).

A graph contains K_{s,t} (s <= t) exactly when some s vertices have at least t common neighbors. This program
computes, for every s-subset (itertools.combinations), the size of the intersection of the neighbor sets as
Python integers used as bit masks, and reports the first subset reaching t.

usage: python3 kst_count.py FILE COLOR S T  -> prints "FOUND v1 .. vs" or "NONE"
"""
import itertools
import sys


def read(path):
    rows = []
    with open(path) as f:
        for line in f:
            d = [c for c in line if c.isdigit()]
            if d:
                rows.append(d)
    n = len(rows)
    if any(len(r) != n for r in rows):
        raise SystemExit("not square")
    return rows


def main():
    path, color, s, t = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    rows = read(path)
    n = len(rows)
    for i in range(n):
        for j in range(n):
            if i != j and (rows[i][j] == color) != (rows[j][i] == color):
                raise SystemExit("not symmetric")
    mask = [sum(1 << j for j in range(n) if j != i and rows[i][j] == color) for i in range(n)]
    for S in itertools.combinations(range(n), s):
        common = (1 << n) - 1
        for v in S:
            common &= mask[v]
        if bin(common).count("1") >= t:
            print("FOUND", *S)
            return
    print("NONE")


if __name__ == "__main__":
    main()
