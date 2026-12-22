"""SHA-256 of the canonical form of a multicolor coloring (table/COLUMNS.md, canonical_hash): the pynauty certificate
of the layered graph, as intake/check_colormat.py computes it (function copied from there unchanged).

usage: python3 canon.py FILE.colormat NUMBER_OF_COLORS
"""
import hashlib
import sys

import pynauty


def canonical_hash(a, r):
    n, L = len(a), (r).bit_length()
    adj = {x: [] for x in range(n * L)}
    for v in range(n):
        for l in range(L):
            for l2 in range(l + 1, L):
                adj[l * n + v].append(l2 * n + v)
    for u in range(n):
        for v in range(u + 1, n):
            c = a[u][v] + 1
            for l in range(L):
                if c >> l & 1:
                    adj[l * n + u].append(l * n + v)
    g = pynauty.Graph(n * L, adjacency_dict=adj, vertex_coloring=[set(range(l * n, (l + 1) * n)) for l in range(L)])
    return hashlib.sha256(pynauty.certificate(g)).hexdigest()


a = [[int(ch) for ch in ln.strip()] for ln in open(sys.argv[1]) if ln.strip()]
print(canonical_hash(a, int(sys.argv[2])))
