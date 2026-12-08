"""Pattern graphs for phase 3, named as in the survey (DS1 revision 18, Section 1).

Survey definitions used here (DS1.18, p.5, quoted):
  "Pi is a path on i vertices, Ci is a cycle of length i, and Wi is a wheel with i-1 spokes,
   i.e. a graph formed by some vertex x, connected to all vertices of the cycle Ci-1
   (thus Wi = K1 + Ci-1). Kn,m is a complete n by m bipartite graph, in particular K1,n is
   a star graph. The book graph Bi = K2 + K̄i = K1 + K1,i has i + 2 vertices ... The fan
   graph Fn is defined by Fn = K1 + nK2."
  "For s = 2, Kk - e denotes a Kk without one edge."
  "The graph nG is formed by n disjoint copies of G".
Kk - tP2 is Kk without t disjoint edges (tP2 = t disjoint copies of P2 = K2).
Q3 is the 3-cube.

Names accepted by parse():
  Kk, Kk-e, Kk-tP2, Km,n, Ck, Pk, Wk, Bk, Fk, Q3, and tG for t disjoint copies (e.g. 2K2, 3P3).

Each pattern is (name, k, edges) with vertices 0..k-1. self_test() checks every family against
vertex and edge counts from the definitions and against networkx's own generators where one exists.
"""
import itertools
import re


def complete(k):
    return [(i, j) for i in range(k) for j in range(i + 1, k)]


def cycle(k):
    assert k >= 3
    return [(i, (i + 1) % k) for i in range(k)]


def path(k):
    return [(i, i + 1) for i in range(k - 1)]


def complete_bipartite(m, n):
    return [(i, m + j) for i in range(m) for j in range(n)]


def wheel(i):
    # Wi = K1 + C(i-1): hub 0, rim 1..i-1; the survey's W3 is K3 (Table VIII)
    if i == 3:
        return complete(3)
    assert i >= 4
    rim = [(1 + a, 1 + (a + 1) % (i - 1)) for a in range(i - 1)]
    return [(0, v) for v in range(1, i)] + rim


def book(i):
    # Bi = K2 + (i isolated vertices): spine 0-1, pages 2..i+1
    return [(0, 1)] + [(s, p) for p in range(2, i + 2) for s in (0, 1)]


def fan(n):
    # Fn = K1 + nK2: center 0, blades (1,2), (3,4), ...
    e = []
    for b in range(n):
        a, c = 1 + 2 * b, 2 + 2 * b
        e += [(0, a), (0, c), (a, c)]
    return e


def cube3():
    return [(a, b) for a in range(8) for b in range(a + 1, 8) if bin(a ^ b).count("1") == 1]


def k_minus_tp2(k, t):
    assert 2 * t <= k
    removed = {(2 * a, 2 * a + 1) for a in range(t)}
    return [e for e in complete(k) if e not in removed]


def disjoint(t, k, edges):
    out = []
    for c in range(t):
        out += [(u + c * k, v + c * k) for (u, v) in edges]
    return t * k, out


def parse(name):
    """Return (k, edges) for a survey-style name."""
    s = name.replace(" ", "").replace("−", "-")
    m = re.fullmatch(r"(\d+)(.+)", s)
    if m and not re.fullmatch(r"\d+", s) and not s[0] in "KCPWBFQ":
        t = int(m.group(1))
        k, e = parse(m.group(2))
        return disjoint(t, k, e)
    m = re.fullmatch(r"K(\d+)-e", s)
    if m:
        k = int(m.group(1))
        return k, k_minus_tp2(k, 1)
    m = re.fullmatch(r"K(\d+)-(\d+)P2", s)
    if m:
        k, t = int(m.group(1)), int(m.group(2))
        return k, k_minus_tp2(k, t)
    m = re.fullmatch(r"K(\d+),(\d+)", s)
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        return a + b, complete_bipartite(a, b)
    m = re.fullmatch(r"K(\d+)", s)
    if m:
        k = int(m.group(1))
        return k, complete(k)
    m = re.fullmatch(r"C(\d+)", s)
    if m:
        k = int(m.group(1))
        return k, cycle(k)
    m = re.fullmatch(r"P(\d+)", s)
    if m:
        k = int(m.group(1))
        return k, path(k)
    m = re.fullmatch(r"W(\d+)", s)
    if m:
        k = int(m.group(1))
        return k, wheel(k)
    m = re.fullmatch(r"B(\d+)", s)
    if m:
        k = int(m.group(1))
        return k + 2, book(k)
    m = re.fullmatch(r"F(\d+)", s)
    if m:
        k = int(m.group(1))
        return 2 * k + 1, fan(k)
    if s == "Q3":
        return 8, cube3()
    raise ValueError("unknown pattern name: " + name)


def write_patterns(names, path_out):
    with open(path_out, "w") as f:
        for nm in names:
            k, e = parse(nm)
            f.write(nm + " " + str(k) + " " + str(len(e)) + " " + " ".join(f"{u} {v}" for u, v in e) + "\n")


def self_test():
    import networkx as nx

    def g(k, e):
        G = nx.Graph()
        G.add_nodes_from(range(k))
        G.add_edges_from(e)
        return G

    def same(name, ref):
        k, e = parse(name)
        assert len(set(map(frozenset, e))) == len(e), name + ": repeated edge"
        assert all(u != v for u, v in e), name + ": loop"
        assert nx.is_isomorphic(g(k, e), ref), name + " differs from the reference graph"

    for k in range(1, 9):
        same(f"K{k}", nx.complete_graph(k))
    for k in range(3, 11):
        same(f"C{k}", nx.cycle_graph(k))
    for k in range(1, 11):
        same(f"P{k}", nx.path_graph(k))
    for a in range(1, 7):
        for b in range(1, 7):
            same(f"K{a},{b}", nx.complete_bipartite_graph(a, b))
    for i in range(4, 11):
        # networkx wheel_graph(n) has n nodes: hub joined to a cycle on n-1 nodes
        same(f"W{i}", nx.wheel_graph(i))
    same("Q3", nx.hypercube_graph(3))
    for i in range(1, 9):
        k, e = parse(f"B{i}")
        assert k == i + 2 and len(e) == 2 * i + 1
        ref = nx.complete_multipartite_graph(1, 1, i)  # K1 + K1 + iK1 = K2 + iK1
        same(f"B{i}", ref)
    for n in range(1, 6):
        k, e = parse(f"F{n}")
        assert k == 2 * n + 1 and len(e) == 3 * n
        ref = nx.Graph()
        ref.add_edges_from((0, v) for v in range(1, 2 * n + 1))
        ref.add_edges_from((2 * b + 1, 2 * b + 2) for b in range(n))
        same(f"F{n}", ref)
    for k in range(3, 9):
        ref = nx.complete_graph(k)
        ref.remove_edge(0, 1)
        same(f"K{k}-e", ref)
        for t in range(1, k // 2 + 1):
            ref = nx.complete_graph(k)
            ref.remove_edges_from((2 * a, 2 * a + 1) for a in range(t))
            same(f"K{k}-{t}P2", ref)
    same("2K2", nx.disjoint_union(nx.complete_graph(2), nx.complete_graph(2)))
    same("3P3", nx.disjoint_union_all([nx.path_graph(3)] * 3))
    # survey identities: C4 = K2,2 ; B1 = K3 ; W4 = K4 ; F1 = K3 ; K1,2 = P3
    for a, b in [("C4", "K2,2"), ("B1", "K3"), ("W3", "K3"), ("W4", "K4"), ("F1", "K3"), ("K1,2", "P3"), ("B2", "K4-e")]:
        assert nx.is_isomorphic(g(*parse(a)), g(*parse(b))), a + " != " + b
    return True


if __name__ == "__main__":
    self_test()
    print("patterns self-test: PASS")
