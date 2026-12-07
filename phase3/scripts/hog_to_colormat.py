"""Turn House of Graphs graph 44167 ("R-K11-C4-39", uploaded by Steven Van Overberghe) into the colorings used here.

usage: python3 hog_to_colormat.py graph44167.json OUT_K11.colormat OUT_K12.colormat
graph44167.json is the record from https://houseofgraphs.org/api/graphs/44167 (as read on 6 Dec 2026 it had SHA-256
ed14e68fbbe867d3317d4bc49cfe51e74bdf0e7e8f11929981a09a6e4faee1bc). Its edges are the color with no K11 and its
non-edges the color with no C4. In OUT_K11, digit 0 is a non-edge (no C4) and 1 an edge (no K11).
OUT_K12 is the construction of Boza and Radziszowski (arXiv:2311.13582, Table 1, footnote, p.9): a vertex-disjoint
K3 added in the C4-free color, joined to every old vertex in the other color.
"""
import json, sys
d = json.load(open(sys.argv[1]))
adj = d['adjacencyList']
n = len(adj)
assert n == 39, n
A = [[0] * n for _ in range(n)]
for i, l in enumerate(adj):
    for j in l:
        A[i][j] = 1
assert all(A[i][j] == A[j][i] for i in range(n) for j in range(n))
with open(sys.argv[2], 'w') as f:
    for i in range(n):
        f.write(''.join('0' if i == j else ('1' if A[i][j] else '0') for j in range(n)) + '\n')
m = n + 3
with open(sys.argv[3], 'w') as f:
    for i in range(m):
        row = []
        for j in range(m):
            if i == j:
                row.append('0')
            elif i < n and j < n:
                row.append('1' if A[i][j] else '0')
            elif i >= n and j >= n:
                row.append('0')
            else:
                row.append('1')
        f.write(''.join(row) + '\n')
