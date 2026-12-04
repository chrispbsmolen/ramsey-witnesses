import numpy as np, json, sys
F2 = np.load('out/F2.npy'); N0 = 673; n1 = 4 * N0; n2 = 4 * n1
def lift(perm, n): perm = np.asarray(perm); return np.concatenate([i * n + perm for i in range(4)])
def block_perms(n): return [np.concatenate([bp[i] * n + np.arange(n) for i in range(4)]) for bp in ([1,0,2,3],[0,1,3,2],[2,3,0,1])]
def is_aut(C, p):
    for s in range(0, len(C), 1024):
        if not (C[p[s:s+1024]][:, p] == C[s:s+1024]).all(): return False
    return True
rot = (np.arange(N0) + 1) % N0
g1 = [lift(rot, N0)] + block_perms(N0)
g2 = [lift(g, n1) for g in g1] + block_perms(n1)
auts = [is_aut(F2, g) for g in g2]
seen = {0}; todo = [0]
while todo:
    v = todo.pop()
    for g in g2:
        w = int(g[v])
        if w not in seen: seen.add(w); todo.append(w)
print(json.dumps(dict(generators=len(g2), all_automorphisms=all(auts), orbit_of_0=len(seen), n=n2)))
