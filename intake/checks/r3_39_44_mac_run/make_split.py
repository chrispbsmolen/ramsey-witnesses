"""Splits the check "no independent set of n vertices" of a circulant graph into independent pieces.
The graph is vertex transitive, so if an independent set of n vertices exists, one contains vertex 0.
Its other vertices are non-neighbours of 0. Let v be the smallest of them. Then the remaining n-2 vertices are
non-neighbours of 0 and of v, all larger than v. Piece v asks clique.c whether the graph induced on those
vertices has an independent set of n-2 vertices. Every piece answering NONE proves there is no independent set of n.
Usage: python3 make_split.py lists.json n outdir"""
import json, sys, os
L = json.load(open(sys.argv[1])); n = int(sys.argv[2]); out = sys.argv[3]
t, D = L[str(n)]
S = {d % t for d in D} | {(-d) % t for d in D}
adj = lambda a, b: (b - a) % t in S
A = [u for u in range(1, t) if not adj(0, u)]
os.makedirs(out, exist_ok=True)
k = 0
for i, v in enumerate(A):
    B = [u for u in A[i+1:] if not adj(v, u)]
    if len(B) < n - 2:
        continue
    with open(os.path.join(out, 'R3_%d_v%03d.txt' % (n, v)), 'w') as f:
        f.write('%d\n' % len(B))
        for a in B:
            f.write(''.join('1' if adj(a, b) else '0' for b in B) + '\n')
    k += 1
print('R(3,%d): t=%d, %d non-neighbours of 0, %d pieces' % (n, t, len(A), k))
