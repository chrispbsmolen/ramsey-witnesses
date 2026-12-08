"""Exhaustive search over circulant colorings for Tables VI to X (approved by Christopher Smolen, 8 Dec 2026).

Usage: python3 phase3/search_VI_X/circ_search.py G H N

Tries every circulant coloring of K_N (color 0 joins i, j when j - i = +-d for d in a set D of distances
1..floor(N/2)), in order of the bitmask of D, and prints the first with no G in color 0 and no H in color 1, or NONE.
A circulant graph is vertex-transitive, so it contains a wheel W_k exactly when the neighborhood of vertex 0 contains
a cycle C_(k-1), and a book B_k exactly when some edge 0j has k common neighbors. Other patterns are found by the SAT
encoding of intake/subgraph/sat_sub.py. A coloring printed here is a candidate only: the witness is checked by
intake/subgraph/check_subgraph_colormat.py.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SUB = os.path.join(os.path.dirname(os.path.dirname(HERE)), "intake", "subgraph")
sys.path.insert(0, SUB)
import patterns  # noqa: E402
import sat_sub  # noqa: E402


def circ_adj(N, D):
    d = {x % N for x in D} | {(-x) % N for x in D}
    return [{j for j in range(N) if (j - i) % N in d} for i in range(N)]


def has(adj, nm):
    N = len(adj)
    m = re.fullmatch(r"B(\d+)", nm)
    if m and int(m.group(1)) >= 2:
        b = int(m.group(1))
        return any(len(adj[0] & adj[j]) >= b for j in adj[0])
    m = re.fullmatch(r"W(\d+)", nm)
    if m and int(m.group(1)) >= 4:
        k = int(m.group(1)) - 1
        nb = sorted(adj[0])
        idx = {v: i for i, v in enumerate(nb)}
        sub = [{idx[w] for w in adj[v] if w in idx} for v in nb]
        return sat_sub.find(sub, k, patterns.cycle(k)) is not None
    k, edges = patterns.parse(nm)
    return sat_sub.find(adj, k, edges) is not None


def main():
    G, H, N = sys.argv[1], sys.argv[2], int(sys.argv[3])
    half = N // 2
    for mask in range(1 << half):
        D = [d + 1 for d in range(half) if mask >> d & 1]
        a0 = circ_adj(N, D)
        a1 = circ_adj(N, [d for d in range(1, half + 1) if d not in D])
        if has(a0, G) or has(a1, H):
            continue
        print("FOUND", G, H, N, "D =", " ".join(map(str, D)), flush=True)
        return
    print("NONE", G, H, N)


if __name__ == "__main__":
    main()
