"""Turn a matrix read by read_matrix_image.py into a coloring: digit 0 = edge (no C4), 1 = non-edge (no K_m).

usage: python3 rat_to_colormat.py matrix.txt EDGES OUT.colormat   (EDGES = the edge count in the figure caption)
"""
import sys
M = [list(map(int, l.strip())) for l in open(sys.argv[1]) if l.strip()]
n = len(M)
assert all(len(r) == n for r in M)
assert all(M[i][j] == M[j][i] for i in range(n) for j in range(n)), 'not symmetric'
assert all(M[i][i] == 0 for i in range(n))
assert sum(map(sum, M)) // 2 == int(sys.argv[2]), 'edge count differs from the caption'
with open(sys.argv[3], 'w') as f:
    for i in range(n):
        f.write(''.join('0' if i == j else ('0' if M[i][j] else '1') for j in range(n)) + '\n')
