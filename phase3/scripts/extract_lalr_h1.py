"""Extract the graph H1 of Livinsky, Lange and Radziszowski (arXiv:1310.3017, Figure 3) from the arXiv source.

usage: python3 extract_lalr_h1.py liv_adj.tex OUT.colormat
liv_adj.tex is a file of the arXiv source package of 1310.3017 (the package as downloaded here had SHA-256
9805f4dcf8132dc9131e6d35a691722f4fe5f51264a64702e5cf6b37f7c5e2fa). The 35 table rows of 0 and 1 are the adjacency
matrix. In OUT, digit 0 is an edge of H1 (the color with no C4) and digit 1 a non-edge (no K10).
"""
import sys
rows = []
for line in open(sys.argv[1]):
    if 'multicolumn' in line:
        continue
    cells = [c.strip() for c in line.split('\\\\')[0].split('&')]
    bits = [c for c in cells if c in ('0', '1')]
    if len(bits) == 35:
        rows.append([int(b) for b in bits])
n = len(rows)
assert n == 35, n
assert all(rows[i][j] == rows[j][i] for i in range(n) for j in range(n)), 'not symmetric'
assert all(rows[i][i] == 0 for i in range(n))
assert all(sum(r) == 6 for r in rows), 'H1 is 6-regular in the paper'
with open(sys.argv[2], 'w') as f:
    for i in range(n):
        f.write(''.join('0' if i == j else ('0' if rows[i][j] else '1') for j in range(n)) + '\n')
print('H1: 35 vertices, 105 edges, 6-regular')
