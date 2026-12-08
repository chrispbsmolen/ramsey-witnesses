"""Checker (b) for Tables VI to X (registration, Amendment 4): subgraph search as a SAT problem, solved by CaDiCaL
1.5.3 through python-sat, with its own file readers.

A copy of pattern H (k vertices) in host G (n vertices) is an injective map f with f(a) ~ f(b) in G for every edge ab
of H (a monomorphism; the copy need not be induced). Variables x(p, v) mean f(p) = v. Clauses: every pattern vertex
goes to some host vertex; at most one host vertex per pattern vertex and at most one pattern vertex per host vertex
(pairwise clauses); for every edge ab of H and host vertex v, x(a, v) implies x(b, w) for some neighbor w of v. A
model is decoded and checked against the host's edges before it is printed.

Usage (same interface as subg.c):
  python3 sat_sub.py find PATTERNS HOSTS                 (HOSTS: graph6, one per line)
  python3 sat_sub.py colormat-find PATTERNS COLORMAT COLOR
Output lines: host_index pattern_name none, or host_index pattern_name found v_0 ... v_(k-1)
"""
import sys

from pysat.solvers import Cadical153


def read_patterns(path):
    pats = []
    with open(path) as f:
        for line in f:
            tok = line.split()
            if not tok:
                continue
            name, k, m = tok[0], int(tok[1]), int(tok[2])
            nums = [int(t) for t in tok[3:]]
            if len(nums) != 2 * m:
                raise SystemExit("sat_sub: bad pattern line for " + name)
            pats.append((name, k, list(zip(nums[0::2], nums[1::2]))))
    return pats


def read_colormat(path, color):
    rows = []
    with open(path) as f:
        for line in f:
            r = [ch for ch in line if ch.isdigit()]
            if r:
                rows.append(r)
    n = len(rows)
    if any(len(r) != n for r in rows):
        raise SystemExit("sat_sub: color matrix is not square")
    adj = [set() for _ in range(n)]
    for a in range(n):
        for b in range(n):
            if a != b:
                if rows[a][b] != rows[b][a]:
                    raise SystemExit("sat_sub: color matrix is not symmetric")
                if rows[a][b] == str(color):
                    adj[a].add(b)
    return adj


def read_graph6(line):
    data = [c - 63 for c in line]
    if data[0] == 63:
        raise SystemExit("sat_sub: graph6 with n > 62 not needed here")
    n, bits = data[0], []
    for d in data[1:]:
        bits.extend((d >> (5 - i)) & 1 for i in range(6))
    adj = [set() for _ in range(n)]
    t = 0
    for j in range(1, n):
        for i in range(j):
            if bits[t]:
                adj[i].add(j)
                adj[j].add(i)
            t += 1
    return adj


def find(adj, k, edges):
    n = len(adj)
    if k > n:
        return None
    var = lambda p, v: p * n + v + 1
    clauses = [[var(p, v) for v in range(n)] for p in range(k)]
    for p in range(k):
        for v in range(n):
            for w in range(v + 1, n):
                clauses.append([-var(p, v), -var(p, w)])
    for v in range(n):
        for p in range(k):
            for q in range(p + 1, k):
                clauses.append([-var(p, v), -var(q, v)])
    for a, b in edges:
        for (s, t) in ((a, b), (b, a)):
            for v in range(n):
                clauses.append([-var(s, v)] + [var(t, w) for w in adj[v]])
    with Cadical153(bootstrap_with=clauses) as solver:
        if not solver.solve():
            return None
        model = set(l for l in solver.get_model() if l > 0)
    mp = []
    for p in range(k):
        hits = [v for v in range(n) if var(p, v) in model]
        assert len(hits) == 1
        mp.append(hits[0])
    # re-check the map directly
    assert len(set(mp)) == k
    assert all(mp[b] in adj[mp[a]] for a, b in edges)
    return mp


def main(argv):
    mode, pats = argv[1], read_patterns(argv[2])
    if mode == "colormat-find":
        hosts = [read_colormat(argv[3], int(argv[4]))]
    elif mode == "find":
        with open(argv[3], "rb") as f:
            hosts = [read_graph6(line.strip()) for line in f if line.strip()]
    else:
        raise SystemExit("sat_sub: mode is find or colormat-find")
    for idx, adj in enumerate(hosts):
        for name, k, edges in pats:
            mp = find(adj, k, edges)
            if mp is None:
                sys.stdout.write(f"{idx} {name} none\n")
            else:
                sys.stdout.write(f"{idx} {name} found " + " ".join(map(str, mp)) + "\n")


if __name__ == "__main__":
    main(sys.argv)
