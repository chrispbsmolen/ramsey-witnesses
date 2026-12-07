"""Checker (b) of the phase 3 registration: networkx's VF2 matcher, with its own file readers.

A copy of pattern H in host G means a subgraph monomorphism (not necessarily induced):
networkx GraphMatcher(G, H).subgraph_is_monomorphic().

Usage (same interface as subg.c):
  python3 subg_vf2.py find  PATTERNS HOSTS
  python3 subg_vf2.py count PATTERNS HOSTS
  python3 subg_vf2.py colormat-find PATTERNS COLORMAT COLOR
Output lines: host_index pattern_name result
"""
import sys

import networkx as nx
from networkx.algorithms import isomorphism as iso


def read_patterns(path):
    pats = []
    with open(path) as f:
        for line in f:
            tok = line.split()
            if not tok:
                continue
            name, k, m = tok[0], int(tok[1]), int(tok[2])
            nums = list(map(int, tok[3:]))
            if len(nums) != 2 * m:
                raise SystemExit("subg_vf2: bad pattern line for " + name)
            H = nx.Graph()
            H.add_nodes_from(range(k))
            H.add_edges_from(zip(nums[0::2], nums[1::2]))
            pats.append((name, H))
    return pats


def read_colormat(path, color):
    rows = []
    with open(path) as f:
        for line in f:
            r = "".join(ch for ch in line if not ch.isspace())
            if r:
                rows.append(r)
    n = len(rows)
    for r in rows:
        if len(r) != n:
            raise SystemExit("subg_vf2: color matrix is not square")
    G = nx.Graph()
    G.add_nodes_from(range(n))
    for a in range(n):
        for b in range(a + 1, n):
            if rows[a][b] != rows[b][a]:
                raise SystemExit("subg_vf2: color matrix is not symmetric")
            if int(rows[a][b]) == color:
                G.add_edge(a, b)
    return G


def find(G, H):
    gm = iso.GraphMatcher(G, H)
    for m in gm.subgraph_monomorphisms_iter():
        inv = {h: g for g, h in m.items()}
        # re-check the map directly
        assert len(set(inv.values())) == H.number_of_nodes()
        assert all(G.has_edge(inv[u], inv[v]) for u, v in H.edges())
        return [inv[v] for v in range(H.number_of_nodes())]
    return None


def count(G, H):
    if H.number_of_nodes() > G.number_of_nodes():
        return 0
    return sum(1 for _ in iso.GraphMatcher(G, H).subgraph_monomorphisms_iter())


def main(argv):
    mode, pfile = argv[1], argv[2]
    pats = read_patterns(pfile)
    out = sys.stdout
    if mode == "colormat-find":
        G = read_colormat(argv[3], int(argv[4]))
        hosts = [G]
    else:
        hosts = []
        with open(argv[3], "rb") as f:
            for line in f:
                line = line.strip()
                if line:
                    hosts.append(nx.from_graph6_bytes(line))
    for idx, G in enumerate(hosts):
        for name, H in pats:
            if mode == "count":
                out.write(f"{idx} {name} {count(G, H)}\n")
            else:
                mp = find(G, H) if H.number_of_nodes() <= G.number_of_nodes() else None
                if mp is None:
                    out.write(f"{idx} {name} none\n")
                else:
                    out.write(f"{idx} {name} found " + " ".join(map(str, mp)) + "\n")


if __name__ == "__main__":
    main(sys.argv)
