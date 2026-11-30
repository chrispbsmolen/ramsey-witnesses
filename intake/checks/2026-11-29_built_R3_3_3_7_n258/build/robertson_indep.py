#!/usr/bin/env python3
"""robertson_indep.py - second, independent implementation of Robertson's construction, written from the
text of A. Robertson, EJC 6 (1999) #R3, Part Two, 'The Construction' (page 4), for r = 1, k1 = k.
Pure Python; reads the colour matrix itself (no numpy, no verify_ramsey, no constructions.py).

Paper notation: T_{r+2}(x0, x1, x2, x3) is the matrix of a (3,3,k) colouring of K_{M-1}: x0 on the diagonal,
no x1- or x2-coloured triangle, no x3-coloured K_k.  T(y0, y1, y2, y3) = the same matrix with the diagonal
replaced by y0 and colour x_i replaced by y_i.
    A = T(0,2,3,4)  B = T(0,3,1,4)  C = T(0,1,2,4)  D = T(3,2,1,4)  E = T(2,1,3,4)  F = T(1,3,2,4)
    H = [[A, D^t, E^t, 1], [D, B, F^t, 2], [E, F, C, 3], [1, 2, 3, G]]   (block rows/cols V1, V2, V3, W)
G = colour 4 on R(k) - 1 = k - 1 vertices.  |H| = 3(M-1) + k - 1.
Input file colours 0, 1, 2 are taken as x1, x2, x3 (0 and 1 triangle-free, 2 K_k-free, as written by the search).
Output: paper colours 1..4 written as digits 0..3 (colour c -> c-1), diagonal written as '0' (same file format
as build_3337.py, so the two outputs can be compared byte for byte).
usage: robertson_indep.py T.colormat k OUT.colormat"""
import sys, hashlib

src, k, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
rows = [l.strip() for l in open(src) if l.strip()]
m = len(rows)
T = [[int(ch) for ch in r] for r in rows]
assert all(len(r) == m for r in T)
for i in range(m):
    for j in range(m):
        if i != j:
            assert T[i][j] == T[j][i] and T[i][j] in (0, 1, 2)


def block(y0, y1, y2, y3):
    """T(y0, y1, y2, y3): file colour 0 = x1 -> y1, 1 = x2 -> y2, 2 = x3 -> y3, diagonal -> y0."""
    lut = {0: y1, 1: y2, 2: y3}
    return [[y0 if i == j else lut[T[i][j]] for j in range(m)] for i in range(m)]


A, B, C = block(0, 2, 3, 4), block(0, 3, 1, 4), block(0, 1, 2, 4)
D, E, F = block(3, 2, 1, 4), block(2, 1, 3, 4), block(1, 3, 2, 4)
g = k - 1
n = 3 * m + g
H = [[None] * n for _ in range(n)]


def put(r0, c0, X, transpose=False):
    for i in range(m):
        for j in range(m):
            v = X[j][i] if transpose else X[i][j]
            H[r0 + i][c0 + j] = v


V1, V2, V3, W = 0, m, 2 * m, 3 * m
put(V1, V1, A); put(V2, V2, B); put(V3, V3, C)
put(V2, V1, D); put(V1, V2, D, True)
put(V3, V1, E); put(V1, V3, E, True)
put(V3, V2, F); put(V2, V3, F, True)
for w in range(W, n):
    for v in range(m):
        for base, col in ((V1, 1), (V2, 2), (V3, 3)):
            H[w][base + v] = H[base + v][w] = col
    for w2 in range(W, n):
        H[w][w2] = 4
for i in range(n):
    H[i][i] = 0
for i in range(n):
    for j in range(n):
        if i != j:
            assert H[i][j] in (1, 2, 3, 4) and H[i][j] == H[j][i], (i, j, H[i][j], H[j][i])
with open(out, 'w') as f:
    f.write('\n'.join(''.join('0' if i == j else str(H[i][j] - 1) for j in range(n)) for i in range(n)) + '\n')
print('n=%d input_sha256=%s out_sha256=%s' % (n, hashlib.sha256(open(src, 'rb').read()).hexdigest(),
                                              hashlib.sha256(open(out, 'rb').read()).hexdigest()))
