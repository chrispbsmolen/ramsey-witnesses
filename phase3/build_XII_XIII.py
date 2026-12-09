"""Build the witnesses for Tables XII (R(Cm, Cn, Ck), three colors) and XIII (Rk(Cm), k colors).

Usage: python3 phase3/build_XII_XIII.py OUT [--no-check]

OUT receives witnesses/<id>.colormat (n lines of n digits, color c avoids the c-th cycle of the row, 0 on the
diagonal), checks/<id>/checks.jsonl and XII_XIII_build.csv (one line per witness). Colors are numbered from 0 in
the files and from 1 in the construction texts of ROWS. Every coloring is built here from the construction named in
its row, each step cited to its source and page, or read from phase3/search_XII_XIII/found/ (found here by computer
search, phase3/search_XII_XIII/search_sat.py). Either way the bound stays credited to the survey's reference.
Unless --no-check is given, every witness is checked by intake/subgraph/check_subgraph_colormat.py with
--tables-XII-XIII (registration, Amendment 5) and the one-vertex-larger controls of phase3/controls_XII_XIII.py.

Sources (read here; no file is fetched or used by this script, and each source's SHA-256 as read is in
phase3/VERIFICATION_LOG_XII_XIII.md):
  SunYLZ2  Sun Yongqi, Yang Yuansheng, Lin Xiaohui, Zheng Wenping, On the three color Ramsey numbers R(Cm, C4, C4),
           Ars Combin. 84 (2007) 3-11 (CC BY 4.0). Figures 2.1 (p.5), 2.2 and 2.3 (p.6), transcribed below.
  SunYJLS  Sun Yongqi, Yang Yuansheng, Jiang Baoqi, Lin Xiaohui, Shi Lei, On multicolor Ramsey numbers for even cycles
           in graphs, Ars Combin. 84 (2007) 333-343 (CC BY 4.0). Lemma 1 (pp.335-337) and Lemma 2 (pp.338-341).
  DzNS     Dzido, Nowik, Szuca, New lower bound for multicolor Ramsey numbers for even cycles, Electron. J. Combin. 12
           (2005) #N13, Theorem 2 and its proof (pp.2-4).
  ExRe     G. Exoo and D. F. Reynolds, Ramsey numbers based on C5-decompositions, Discrete Math. 71 (1988) 119-127
           (Elsevier open archive). X and Y (p.119) and the coloring of K16 in the proof of Theorem 1 (p.122).
  LaWo1    F. Lazebnik and A. J. Woldar, New lower bounds on the multicolor Ramsey numbers rk(C4), J. Combin. Theory
           Ser. B 79 (2000) 172-176 (Elsevier open archive). The graph (2.1) (p.173), Proposition 1 (p.174) and the
           proof of Theorem 1 (p.175), for odd prime powers q.
  LaMu     F. Lazebnik and D. Mubayi, New lower bounds for Ramsey numbers of graphs and hypergraphs, Adv. in Appl. Math.
           28 (2002) 544-559 (Elsevier open archive). Theorem 4 with r = 2, t = 1 (p.547), coloring (6), and the extra
           vertex (pp.548-549), for every prime power q; used here for q = 4.
  YR1      Yang Yuansheng and P. Rowlinson, On the third Ramsey numbers of graphs with five edges, J. Combin. Math.
           Combin. Comput. 11 (1992) 213-222 (CC BY 4.0). Table 4 (p.216), row k = 2, with D2 = C5 (Fig. 1, p.220).
  FSS3     R. J. Faudree, A. Schelten and I. Schiermeyer, The Ramsey number r(C7, C7, C7), Discuss. Math. Graph Theory 23
           (2003) 141-158. Example 1 (p.142) and its case l = 7 (p.143).
  doubling the standard doubling construction for the lower bound 2^k m < Rk(C_(2m+1)) that the survey's item
           6.3.2.l (DS1 rev. 18, p.63) states and credits to Bondy and Erdos [BoEr]. BoEr state the bound in their
           section 4 (p.53) as easy to see, without describing a construction, and the construction is built here.
"""
import csv
import hashlib
import itertools
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHECK = os.path.join(ROOT, "intake", "subgraph", "check_subgraph_colormat.py")
CONTROLS = os.path.join(HERE, "controls_XII_XIII.py")
FOUND = os.path.join(HERE, "search_XII_XIII", "found")
SEARCH_C = "found here by computer search (phase3/search_XII_XIII/search_sat.py)"


# ---------- helpers ----------

def blank(n):
    return [[None] * n for _ in range(n)]


def put(C, x, y, c):
    if x == y or C[x][y] is not None:
        raise SystemExit(f"STOP: edge {x},{y} colored twice")
    C[x][y] = C[y][x] = c


def full(C):
    n = len(C)
    if any(C[i][j] is None for i in range(n) for j in range(n) if i != j):
        raise SystemExit("STOP: an edge has no color")
    return C


def recolor(C, perm):
    """perm[old color] = new color."""
    return [[None if c is None else perm[c] for c in row] for row in C]


# ---------- GF(q) for q = 3, 4, 5 ----------

def gf(q):
    if q in (2, 3, 5, 7):
        return (lambda a, b: (a + b) % q), (lambda a, b: (a * b) % q)
    if q == 4:  # F2[x]/(x^2 + x + 1), elements as 2-bit integers
        def mul(a, b):
            p = 0
            for i in range(2):
                if (b >> i) & 1:
                    p ^= a << i
            return p ^ 0b111 if p & 4 else p
        return (lambda a, b: a ^ b), mul
    raise SystemExit(f"STOP: no field of order {q} here")


# ---------- constructions ----------

def sunyjls(r, m):
    """SunYJLS Lemmas 1 and 2, an r-coloring of K_{r^2+m-r-1} with no monochromatic C_m (r a prime power, m >= r+1).
    L_1..L_r come from GF(r), L_t(a, b) = lam_t x_a + x_b with x_1 = 0, lam_1 = 0 and lam_2..lam_r the nonzero
    elements. L_2..L_r are then the complete set of mutually orthogonal Latin squares the paper takes, and L_1 has every
    row 1, ..., r (not a Latin square), so L^t_{1j} = j and L^1_{ij} = j as the paper requires (p.336).
    S_{i,j} = {v_{1j}, v_{2 L^i_{2j}}, ..., v_{r L^i_{rj}}}, S_{i,r+1} = {v_{i1}, ..., v_{ir}} (2.1); color i is the
    union of the cliques on S_{i,1}, ..., S_{i,r+1} (2.2). Lemma 2 (m > r+1) puts vertices u_1..u_{m-r-1} first, the
    clique on them in color 1, and u_j joined to S_{i,r+1} in color i (p.340)."""
    if m < r + 1:
        raise SystemExit("STOP: SunYJLS needs m >= r + 1")
    add, mul = gf(r)
    L = {t: [[add(mul(t - 1, a), b) + 1 for b in range(r)] for a in range(r)] for t in range(1, r + 1)}
    for t in L:
        assert all(L[t][0][j] == j + 1 for j in range(r))
    assert all(L[1][a][j] == j + 1 for a in range(r) for j in range(r))
    nx = m - r - 1
    n = r * r + nx

    def v(a, b):
        return nx + (a - 1) * r + (b - 1)
    S = {}
    for i in range(1, r + 1):
        for j in range(1, r + 1):
            S[i, j] = [v(a, L[i][a - 1][j - 1]) for a in range(1, r + 1)]
        S[i, r + 1] = [v(i, b) for b in range(1, r + 1)]
    C = blank(n)
    for i in range(1, r + 1):
        for j in range(1, r + 2):
            for x, y in itertools.combinations(S[i, j], 2):
                put(C, x, y, i - 1)
    for x, y in itertools.combinations(range(nx), 2):
        put(C, x, y, 0)
    for i in range(1, r + 1):
        for x in range(nx):
            for y in S[i, r + 1]:
                put(C, x, y, i - 1)
    return full(C)


def c4q(q):
    """A q-coloring of K_{q^2+1} with no monochromatic C4, q a prime power, on the vertices (v1, v2) of F_q^2 and one
    more vertex. For odd q this is LaWo1's coloring. Its proof of Theorem 1 (p.175) gives color alpha to the edges
    {(a1, a2), (b1, a1 b1 - a2 + 2 alpha)}, so the edge from (v1, v2) to (w1, w2) has color (v2 + w2 - v1 w1)/2, and the
    extra vertex is joined to (a, b) in color a, its first coordinate. For q = 4 this is LaMu's coloring, Theorem 4
    with r = 2 and t = 1 (p.547), coloring (6) with H = {0}, so the edge has color v1 w1 - v2 - w2, and the extra
    vertex is joined to w in the color of w's first coordinate (pp.548-549)."""
    add, mul = gf(q)
    neg = {a: next(b for b in range(q) if add(a, b) == 0) for a in range(q)}
    V = [(a, b) for a in range(q) for b in range(q)]
    n = q * q + 1
    C = blank(n)
    for i, j in itertools.combinations(range(q * q), 2):
        (v1, v2), (w1, w2) = V[i], V[j]
        if q % 2:
            half = next(h for h in range(q) if add(h, h) == 1)
            put(C, i, j, mul(add(add(v2, w2), neg[mul(v1, w1)]), half))
        else:
            put(C, i, j, add(mul(v1, w1), neg[add(v2, w2)]))
    for i, (v1, _v2) in enumerate(V):
        put(C, i, n - 1, v1)
    return full(C)


def exre():
    """ExRe Theorem 1 (p.122), the coloring of K16 with M1 free of C4 and M2, M3 free of K3. X and Y are the 5 x 5
    circulants with first rows (0, 1, 0, 0, 1) and (0, 0, 1, 1, 0) (p.119), I the identity and 0 the zero matrix.
    M1 = [[X, I, I], [I, Y, I], [I, I, 0]], M2 = [[0, X, X], [X, X, X], [X, X, X]], M3 = [[Y, Y, Y], [Y, 0, Y],
    [Y, Y, Y]], and vertex 16 is joined in M2 to the first five vertices, in M3 to the next five and in M1 to the last
    five. Here color 1 is M2, color 2 is M3 and color 3 (the C4 color) is M1."""
    def circ(first):
        return [[first[(j - i) % 5] for j in range(5)] for i in range(5)]
    X, Y = circ([0, 1, 0, 0, 1]), circ([0, 0, 1, 1, 0])
    I = [[int(i == j) for j in range(5)] for i in range(5)]
    Z = [[0] * 5 for _ in range(5)]
    M1 = ([[X, I, I], [I, Y, I], [I, I, Z]], 2)
    M2 = ([[Z, X, X], [X, X, X], [X, X, X]], 0)
    M3 = ([[Y, Y, Y], [Y, Z, Y], [Y, Y, Y]], 1)
    C = blank(16)
    for color, (blocks, hub_block) in ((2, M1), (0, M2), (1, M3)):
        for a in range(3):
            for b in range(3):
                for i in range(5):
                    for j in range(5):
                        x, y = 5 * a + i, 5 * b + j
                        if x < y and blocks[a][b][i][j]:
                            put(C, x, y, color)
        for i in range(5):
            put(C, 5 * hub_block + i, 15, color)
    return full(C)


def dzns(k, m):
    """DzNS Theorem 2 (pp.2-4), for k odd. A proper k-edge-coloring of K_{k+1} (here the standard 1-factorization,
    vertex k+1 at the center), each vertex blown up to K_{m-1} (inside it, color 1), each edge to K_{m-1,m-1} in its
    color; then v_1..v_k with v_i joined to all of V' in color i and v_i v_j (i < j) in color i.
    n = (k+1)m - 1, no monochromatic C_{2m}."""
    assert k % 2 == 1
    K = k + 1
    col = {}
    for a, b in itertools.combinations(range(K), 2):   # 1-factorization of K_{K}, rounds 0..k-1
        if b == K - 1:
            col[a, b] = a
        else:
            col[a, b] = ((a + b) * (k + 1) // 2) % k   # a + b = 2r (mod k)
    for r in range(k):  # each color a perfect matching
        es = [e for e, c in col.items() if c == r]
        assert len(es) == K // 2 and len({x for e in es for x in e}) == K
    g = m - 1
    n = K * g + k
    C = blank(n)
    for a in range(K):
        for x, y in itertools.combinations(range(a * g, (a + 1) * g), 2):
            put(C, x, y, 0)
    for (a, b), c in col.items():
        for x in range(a * g, (a + 1) * g):
            for y in range(b * g, (b + 1) * g):
                put(C, x, y, c)
    for i in range(k):
        s = K * g + i
        for x in range(K * g):
            put(C, s, x, i)
        for j in range(i + 1, k):
            put(C, s, K * g + j, i)
    return full(C)


def boer(k, half):
    """The doubling construction for the lower bound of survey item 6.3.2.l (p.63) [BoEr]. K_{2*half} in color 1, then
    k - 1 doublings, the i-th joining two copies in color i + 1. Colors 2..k are disjoint complete bipartite graphs (no
    odd cycle); color 1 is disjoint K_{2*half} (no cycle longer than 2*half). No monochromatic C_{2*half+1}.
    n = 2*half * 2^(k-1)."""
    C = [[None] * (2 * half) for _ in range(2 * half)]
    for x, y in itertools.combinations(range(2 * half), 2):
        C[x][y] = C[y][x] = 0
    for c in range(1, k):
        n = len(C)
        D = blank(2 * n)
        for x, y in itertools.combinations(range(n), 2):
            D[x][y] = D[y][x] = C[x][y]
            D[x + n][y + n] = D[y + n][x + n] = C[x][y]
        for x in range(n):
            for y in range(n, 2 * n):
                put(D, x, y, c)
        C = D
    return full(C)


def k4_blowup(b, inside, cyc4, match):
    """Blow-up of K4 (blocks 0..3 of b vertices), inside each block color `inside`; between blocks on the 4-cycle
    0-1-2-3-0 color `cyc4` (a blown-up C4, bipartite); between blocks 0-2 and 1-3 color `match` (two disjoint
    K_{b,b}). Step-0 inventory construction."""
    n = 4 * b
    C = blank(n)
    for a in range(4):
        for x, y in itertools.combinations(range(a * b, (a + 1) * b), 2):
            put(C, x, y, inside)
    for a, a2 in itertools.combinations(range(4), 2):
        c = match if (a, a2) in ((0, 2), (1, 3)) else cyc4
        for x in range(a * b, (a + 1) * b):
            for y in range(a2 * b, (a2 + 1) * b):
                put(C, x, y, c)
    return full(C)


def four_cliques(b):
    """FSS3 Example 1 (p.142), the coloring that YR1 Table 4 (p.216) lists for k = 2 (SC1 = 4K4, SC2 = 2K4,4, SC3 =
    K8,8). Four blocks K^1, ..., K^4 of b vertices, each a clique in color 1; the edges between K^1 and K^2 and between
    K^3 and K^4 in color 2; all other edges in color 3."""
    n = 4 * b
    C = blank(n)
    for a in range(4):
        for x, y in itertools.combinations(range(a * b, (a + 1) * b), 2):
            put(C, x, y, 0)
    for a, a2 in itertools.combinations(range(4), 2):
        c = 1 if (a, a2) in ((0, 1), (2, 3)) else 2
        for x in range(a * b, (a + 1) * b):
            for y in range(a2 * b, (a2 + 1) * b):
                put(C, x, y, c)
    return full(C)


def c5_blowup(b, c1, c2, inside):
    """Blow-up of the pentagon 2-coloring of K5 (c1 on the 5-cycle 0-1-2-3-4-0, c2 on its complement), each vertex
    replaced by K_b in color `inside`. Colors c1 and c2 are blown-up C5s (triangle-free). Step-0 inventory."""
    n = 5 * b
    C = blank(n)
    for a in range(5):
        for x, y in itertools.combinations(range(a * b, (a + 1) * b), 2):
            put(C, x, y, inside)
    for a, a2 in itertools.combinations(range(5), 2):
        c = c1 if (a2 - a) % 5 in (1, 4) else c2
        for x in range(a * b, (a + 1) * b):
            for y in range(a2 * b, (a2 + 1) * b):
                put(C, x, y, c)
    return full(C)


def two_copies(b, hubs, clique_c, hub_c, between_c):
    """Two disjoint copies of [K_b in color clique_c plus `hubs` vertices joined to everything in the copy (and to each
    other) in color hub_c]; all edges between the copies in color between_c (complete bipartite). Step-0 inventory."""
    s = b + hubs
    n = 2 * s
    C = blank(n)
    for off in (0, s):
        for x, y in itertools.combinations(range(off, off + b), 2):
            put(C, x, y, clique_c)
        for h in range(off + b, off + s):
            for x in range(off, h):
                put(C, h, x, hub_c)
    for x in range(s):
        for y in range(s, n):
            put(C, x, y, between_c)
    return full(C)


def from_edges(n, groups):
    """groups[c] = list of 'a-b' edges (1-based vertex names) in color c; together they must cover K_n once."""
    C = blank(n)
    for c, es in enumerate(groups):
        for e in es.split():
            a, b = (int(x) - 1 for x in e.split("-"))
            put(C, a, b, c)
    return full(C)


def complete_minus(n, c_rest, groups):
    """groups[c] lists the edges of color c; every other edge gets color c_rest."""
    C = blank(n)
    for c, es in groups.items():
        for e in es.split():
            a, b = (int(x) - 1 for x in e.split("-"))
            put(C, a, b, c)
    for x, y in itertools.combinations(range(n), 2):
        if C[x][y] is None:
            put(C, x, y, c_rest)
    return full(C)


def clique_edges(vs):
    return " ".join(f"{a}-{b}" for a, b in itertools.combinations(vs, 2))


# SunYLZ2, transcribed from the figures. There G1 avoids Cm, and G2 and G3 avoid C4.
def sunylz2_fig21():
    """Figure 2.1 (p.5), K11 for (C5, C4, C4). G1 and G2 read from the drawing, G3 the remaining edges (every edge
    of G3 matches the drawing)."""
    g1 = ("1-3 1-10 1-11 1-4 9-3 9-10 9-11 9-4 2-3 2-10 2-11 2-4 3-5 4-6 5-7 5-8 7-8 6-7 6-8")
    g2 = "1-8 8-10 10-5 5-9 9-6 6-11 11-3 3-4 4-7 7-1 7-2 2-5 1-9 8-11 10-4 7-3 3-6 5-6"
    return complete_minus(11, 2, {0: g1, 1: g2})


def sunylz2_fig22():
    """Figure 2.2 (p.6), K11 for (Cm, C4, C4), 6 <= m <= 8. G1 = K5 u K5 u K3 sharing v1; G3 read from the drawing;
    G2 the remaining edges (it matches the drawing's visible edges)."""
    g1 = " ".join([clique_edges([1, 2, 3, 4, 5]), clique_edges([1, 6, 7, 8, 9]), clique_edges([1, 10, 11])])
    g3 = "9-10 10-8 8-5 5-6 6-4 4-11 11-2 2-7 7-3 3-9 10-3 10-5 6-11 7-11 8-2 9-4"
    return complete_minus(11, 1, {0: g1, 2: g3})


def sunylz2_fig23():
    """Figure 2.3 (p.6), K12 for (Cm, C4, C4), m = 9, 10. G1 = K8 on v5..v12 plus triangles v1v2v11 and v3v4v12;
    G2 and G3 read from the drawing; the three cover K12 exactly once."""
    g1 = " ".join([clique_edges(range(5, 13)), clique_edges([1, 2, 11]), clique_edges([3, 4, 12])])
    g2 = "1-12 1-3 1-6 6-3 1-5 5-2 1-7 7-4 2-8 8-3 2-9 9-4 2-4 3-11 3-10 10-4"
    g3 = "2-12 2-6 6-4 4-11 2-3 2-7 7-3 2-10 10-1 4-5 5-3 4-8 8-1 4-1 3-9 9-1"
    return from_edges(12, [g1, g2, g3])


def found(name):
    path = os.path.join(FOUND, name)
    rows = [ln.strip() for ln in open(path) if ln.strip()]
    return [[int(ch) for ch in r] for r in rows]


# ---------- the rows ----------
# (id, table, cycles in color order, survey value, survey ref, page, builder, construction text, source text)
SURVEY = "survey DS1 rev. 18"
T12 = f"{SURVEY} Table XII p.61"
T13 = f"{SURVEY} Table XIII p.62"
LYZ = "SunYLZ2, Ars Combin. 84 (2007) 3-11 (CC BY 4.0)"
YJLS = "SunYJLS, Ars Combin. 84 (2007) 333-343 (CC BY 4.0)"
DZ = "DzNS, Electron. J. Combin. 12 (2005) #N13"
EXRE = "ExRe, Discrete Math. 71 (1988) 119-127"
LAWO = "LaWo1, J. Combin. Theory Ser. B 79 (2000) 172-176"
LAMU = "LaMu, Adv. in Appl. Math. 28 (2002) 544-559"
YR1 = "YR1, J. Combin. Math. Combin. Comput. 11 (1992) 213-222 (CC BY 4.0)"
FSS = "FSS3, Discuss. Math. Graph Theory 23 (2003) 141-158"


def perm_to(order):
    """A coloring whose colors are in `order` (old color index for each new position) -> recolor map."""
    return {old: new for new, old in enumerate(order)}


ROWS = [
    # Table XII
    ("XII_C3_C3_C4_n16", "XII", "C3,C3,C4", 17, "ExRe", 61, lambda: exre(),
     "ExRe Theorem 1 (its M2, M3 in colors 1, 2; its M1 in color 3)", f"{T12}; {EXRE} Theorem 1 p.122"),
    ("XII_C3_C3_C5_n20", "XII", "C3,C3,C5", 21, "Sun1+;Tse3", 61, lambda: c5_blowup(4, 0, 1, 2),
     "blow-up of the pentagon 2-coloring of K5 (colors 1 and 2), each vertex replaced by K4 in color 3", T12),
    ("XII_C3_C3_C6_n25", "XII", "C3,C3,C6", 26, "Sun1+", 61, lambda: c5_blowup(5, 0, 1, 2),
     "blow-up of the pentagon 2-coloring of K5 (colors 1 and 2), each vertex replaced by K5 in color 3", T12),
    ("XII_C3_C3_C7_n30", "XII", "C3,C3,C7", 31, "Sun1+", 61, lambda: c5_blowup(6, 0, 1, 2),
     "blow-up of the pentagon 2-coloring of K5 (colors 1 and 2), each vertex replaced by K6 in color 3", T12),
    ("XII_C3_C4_C4_n11", "XII", "C3,C4,C4", 12, "Schu", 61, lambda: found("s_344_n11.colormat"),
     "found by a SAT search here", f"{T12}; {SEARCH_C}"),
    ("XII_C3_C4_C5_n12", "XII", "C3,C4,C5", 13, "Sun1+;Rao;Tse3", 61, lambda: k4_blowup(3, 1, 0, 2),
     "blow-up of K4 with blocks K3 in color 2; color 1 on the block pairs of a 4-cycle, color 3 on the other two "
     "(Rao's thesis prints a coloring of K12 found by computer search, p.31; it was transcribed and checked here and "
     "is not stored, since the thesis carries no license)", T12),
    ("XII_C3_C4_C6_n12", "XII", "C3,C4,C6", 13, "Sun1+;Tse3", 61, lambda: two_copies(5, 1, 2, 1, 0),
     "two copies of [K5 in color 3 plus one vertex joined to it in color 2], all edges between the copies in color 1", T12),
    ("XII_C3_C4_C7_n14", "XII", "C3,C4,C7", 15, "Sun1+;Tse3", 61, lambda: two_copies(6, 1, 2, 1, 0),
     "two copies of [K6 in color 3 plus one vertex joined to it in color 2], all edges between the copies in color 1", T12),
    ("XII_C3_C5_C5_n16", "XII", "C3,C5,C5", 17, "Tse3;LidP", 61, lambda: k4_blowup(4, 2, 0, 1),
     "blow-up of K4 with blocks K4 in color 3; color 1 on the block pairs of a 4-cycle, color 2 on the other two", T12),
    ("XII_C3_C5_C6_n20", "XII", "C3,C5,C6", 21, "Sun1+", 61, lambda: k4_blowup(5, 2, 0, 1),
     "blow-up of K4 with blocks K5 in color 3; color 1 on the block pairs of a 4-cycle, color 2 on the other two", T12),
    ("XII_C3_C5_C7_n24", "XII", "C3,C5,C7", 25, "Sun1+", 61, lambda: k4_blowup(6, 2, 0, 1),
     "blow-up of K4 with blocks K6 in color 3; color 1 on the block pairs of a 4-cycle, color 2 on the other two", T12),
    ("XII_C3_C6_C6_n14", "XII", "C3,C6,C6", 15, "LidP;We3", 61, lambda: two_copies(5, 2, 2, 1, 0),
     "two copies of [K5 in color 3 plus two vertices joined to it and to each other in color 2], all edges between "
     "the copies in color 1", T12),
    ("XII_C3_C6_C7_n20", "XII", "C3,C6,C7", 21, "Sun1+", 61, lambda: k4_blowup(5, 1, 0, 2),
     "blow-up of K4 with blocks K5 in color 2; color 1 on the block pairs of a 4-cycle, color 3 on the other two", T12),
    ("XII_C4_C4_C4_n10", "XII", "C4,C4,C4", 11, "BiaS", 61, lambda: c4q(3),
     "LaWo1's coloring with q = 3, vertices F_3^2, edge colored (v2 + w2 - v1 w1)/2, plus one vertex joined to "
     "(a, b) in color a (the survey credits this cell to BiaS, not read here, and the bound k^2 + 2 for odd prime "
     "powers k to LaWo1)",
     f"{T12}; {LAWO} Theorem 1 pp.173-175"),
    ("XII_C4_C4_C5_n11", "XII", "C4,C4,C5", 12, "Sun2+;Tse3", 61, lambda: recolor(sunylz2_fig21(), {1: 0, 2: 1, 0: 2}),
     "SunYLZ2 Figure 2.1 (its G2, G3 in colors 1, 2; its G1 in color 3)", f"{T12}; {LYZ} Figure 2.1 p.5"),
    ("XII_C4_C4_C6_n11", "XII", "C4,C4,C6", 12, "Sun2+;Tse3", 61, lambda: recolor(sunylz2_fig22(), {1: 0, 2: 1, 0: 2}),
     "SunYLZ2 Figure 2.2 (its G2, G3 in colors 1, 2; its G1 in color 3)", f"{T12}; {LYZ} Figure 2.2 p.6"),
    ("XII_C4_C4_C7_n11", "XII", "C4,C4,C7", 12, "Sun2+;Tse3", 61, lambda: recolor(sunylz2_fig22(), {1: 0, 2: 1, 0: 2}),
     "SunYLZ2 Figure 2.2 (its G2, G3 in colors 1, 2; its G1 in color 3)", f"{T12}; {LYZ} Figure 2.2 p.6"),
    ("XII_C4_C5_C5_n12", "XII", "C4,C5,C5", 13, "Tse3", 61, lambda: k4_blowup(3, 0, 1, 2),
     "blow-up of K4 with blocks K3 in color 1; color 2 on the block pairs of a 4-cycle, color 3 on the other two", T12),
    ("XII_C4_C5_C6_n12", "XII", "C4,C5,C6", 13, "Sun1+", 61, lambda: two_copies(5, 1, 2, 0, 1),
     "two copies of [K5 in color 3 plus one vertex joined to it in color 1], all edges between the copies in color 2", T12),
    ("XII_C4_C5_C7_n14", "XII", "C4,C5,C7", 15, "Sun1+", 61, lambda: two_copies(6, 1, 2, 0, 1),
     "two copies of [K6 in color 3 plus one vertex joined to it in color 1], all edges between the copies in color 2", T12),
    ("XII_C4_C6_C6_n10", "XII", "C4,C6,C6", 11, "Tse3", 61, lambda: found("s_466_n10.colormat"),
     "found by a SAT search here", f"{T12}; {SEARCH_C}"),
    ("XII_C4_C6_C7_n12", "XII", "C4,C6,C7", 13, "Sun1+;Tse3", 61, lambda: two_copies(5, 1, 1, 0, 2),
     "two copies of [K5 in color 2 plus one vertex joined to it in color 1], all edges between the copies in color 3", T12),
    ("XII_C5_C5_C5_n16", "XII", "C5,C5,C5", 17, "YR1", 61, lambda: four_cliques(4),
     "YR1 Table 4, k = 2 (D2 = C5), SC1 = 4K4 in color 1, SC2 = 2K4,4 in color 2, SC3 = K8,8 in color 3; the same "
     "coloring is FSS3 Example 1 with l = 5", f"{T12}; {YR1} Table 4 p.216; {FSS} Example 1 p.142"),
    ("XII_C5_C5_C6_n20", "XII", "C5,C5,C6", 21, "Sun1+", 61, lambda: k4_blowup(5, 2, 0, 1),
     "blow-up of K4 with blocks K5 in color 3; color 1 on the block pairs of a 4-cycle, color 2 on the other two", T12),
    ("XII_C5_C5_C7_n24", "XII", "C5,C5,C7", 25, "Sun1+", 61, lambda: k4_blowup(6, 2, 0, 1),
     "blow-up of K4 with blocks K6 in color 3; color 1 on the block pairs of a 4-cycle, color 2 on the other two", T12),
    ("XII_C5_C6_C6_n14", "XII", "C5,C6,C6", 15, "LidP;We3", 61, lambda: two_copies(5, 2, 2, 1, 0),
     "two copies of [K5 in color 3 plus two vertices joined to it and to each other in color 2], all edges between "
     "the copies in color 1", T12),
    ("XII_C5_C6_C7_n20", "XII", "C5,C6,C7", 21, "Sun1+", 61, lambda: k4_blowup(5, 1, 0, 2),
     "blow-up of K4 with blocks K5 in color 2; color 1 on the block pairs of a 4-cycle, color 3 on the other two", T12),
    ("XII_C6_C6_C6_n11", "XII", "C6,C6,C6", 12, "YR2", 61, lambda: sunyjls(3, 6),
     "SunYJLS Lemma 2 with r = 3, m = 6 (the paper's Figure 3, a 3-coloring of K11), built from the affine plane of "
     "order 3 with two more vertices", f"{T12}; {YJLS} Lemmas 1 and 2 pp.335-341, Figure 3 p.339"),
    ("XII_C6_C6_C7_n14", "XII", "C6,C6,C7", 15, "Sun1+", 61, lambda: two_copies(5, 2, 1, 0, 2),
     "two copies of [K5 in color 2 plus two vertices joined to it and to each other in color 1], all edges between "
     "the copies in color 3", T12),
    ("XII_C7_C7_C7_n24", "XII", "C7,C7,C7", 25, "FSS3", 61, lambda: four_cliques(6),
     "FSS3 Example 1 with l = 7, four K6 in color 1, the edges between the first two and between the last two in "
     "color 2, all other edges in color 3", f"{T12}; {FSS} Example 1 pp.142-143"),
    ("XII_C8_C8_C8_n15", "XII", "C8,C8,C8", 16, "Sun;SunY", 61, lambda: dzns(3, 4),
     "DzNS Theorem 2 with k = 3, m = 4, K4 properly 3-edge-colored and blown up by K3 blocks (inside color 1), "
     "plus v1, v2, v3", f"{T12}; {DZ} Theorem 2 pp.2-4"),
    ("XII_C4_C4_C8_n11", "XII", "C4,C4,C8", 12, "Sun2+", 61, lambda: recolor(sunylz2_fig22(), {1: 0, 2: 1, 0: 2}),
     "SunYLZ2 Figure 2.2 (its G2, G3 in colors 1, 2; its G1 in color 3)",
     f"{T12} general results; {LYZ} Figure 2.2 p.6"),
    ("XII_C4_C4_C9_n12", "XII", "C4,C4,C9", 13, "Sun2+", 61, lambda: recolor(sunylz2_fig23(), {1: 0, 2: 1, 0: 2}),
     "SunYLZ2 Figure 2.3 (its G2, G3 in colors 1, 2; its G1 in color 3)",
     f"{T12} general results; {LYZ} Figure 2.3 p.6"),
    ("XII_C4_C4_C10_n12", "XII", "C4,C4,C10", 13, "Sun2+", 61, lambda: recolor(sunylz2_fig23(), {1: 0, 2: 1, 0: 2}),
     "SunYLZ2 Figure 2.3 (its G2, G3 in colors 1, 2; its G1 in color 3)",
     f"{T12} general results; {LYZ} Figure 2.3 p.6"),
    # Table XIII (k = 3 rows are the Table XII diagonal witnesses; C3 rows are the classical Rk(3))
    ("XIII_k4_C4_n17", "XIII", "C4,C4,C4,C4", 18, "Ex2", 62, lambda: c4q(4),
     "LaMu's coloring with q = 4, vertices F_4^2, edge colored v1 w1 - v2 - w2, plus one vertex joined to (a, b) in "
     "color a (the survey credits this cell's lower bound to Ex2, not read here, and the extension of LaWo1's bound "
     "to every prime power to Ling and LaMu)",
     f"{T13}; {LAMU} Theorem 4 pp.547-549"),
    ("XIII_k5_C4_n26", "XIII", "C4,C4,C4,C4,C4", 27, "LaWo1", 62, lambda: c4q(5),
     "LaWo1's coloring with q = 5, vertices F_5^2, edge colored (v2 + w2 - v1 w1)/2, plus one vertex joined to "
     "(a, b) in color a",
     f"{T13}; {LAWO} Theorem 1 pp.173-175"),
    ("XIII_k4_C5_n32", "XIII", "C5,C5,C5,C5", 33, "6.3.2.l", 62, lambda: boer(4, 2),
     "K4 in color 1, doubled three times in colors 2, 3, 4", f"{T13}; item 6.3.2.l p.63"),
    ("XIII_k5_C5_n64", "XIII", "C5,C5,C5,C5,C5", 65, "6.3.2.l", 62, lambda: boer(5, 2),
     "K4 in color 1, doubled four times in colors 2 to 5", f"{T13}; item 6.3.2.l p.63"),
    ("XIII_k6_C5_n128", "XIII", "C5,C5,C5,C5,C5,C5", 129, "6.3.2.l", 62, lambda: boer(6, 2),
     "K4 in color 1, doubled five times in colors 2 to 6", f"{T13}; item 6.3.2.l p.63"),
    ("XIII_k4_C6_n17", "XIII", "C6,C6,C6,C6", 18, "SunYJLS", 62, lambda: sunyjls(4, 6),
     "SunYJLS Lemma 2 with r = 4, m = 6", f"{T13}; {YJLS} Lemmas 1 and 2 pp.335-341"),
    ("XIII_k5_C6_n25", "XIII", "C6,C6,C6,C6,C6", 26, "SunYJLS", 62, lambda: sunyjls(5, 6),
     "SunYJLS Lemma 1 with r = 5 (m = 6 = r + 1)", f"{T13}; {YJLS} Lemma 1 pp.335-337"),
    ("XIII_k4_C7_n48", "XIII", "C7,C7,C7,C7", 49, "6.3.2.l", 62, lambda: boer(4, 3),
     "K6 in color 1, doubled three times in colors 2, 3, 4", f"{T13}; item 6.3.2.l p.63"),
    ("XIII_k5_C7_n96", "XIII", "C7,C7,C7,C7,C7", 97, "6.3.2.l", 62, lambda: boer(5, 3),
     "K6 in color 1, doubled four times in colors 2 to 5", f"{T13}; item 6.3.2.l p.63"),
    ("XIII_k6_C7_n192", "XIII", "C7,C7,C7,C7,C7,C7", 193, "6.3.2.l", 62, lambda: boer(6, 3),
     "K6 in color 1, doubled five times in colors 2 to 6", f"{T13}; item 6.3.2.l p.63"),
    ("XIII_k4_C8_n19", "XIII", "C8,C8,C8,C8", 20, "SunYXL;SunYJLS", 62, lambda: sunyjls(4, 8),
     "SunYJLS Lemma 2 with r = 4, m = 8", f"{T13}; {YJLS} Lemmas 1 and 2 pp.335-341"),
    ("XIII_k5_C8_n27", "XIII", "C8,C8,C8,C8,C8", 28, "SunYJLS", 62, lambda: sunyjls(5, 8),
     "SunYJLS Lemma 2 with r = 5, m = 8", f"{T13}; {YJLS} Lemmas 1 and 2 pp.335-341"),
]


def main():
    out = sys.argv[1]
    os.makedirs(os.path.join(out, "witnesses"), exist_ok=True)
    rows = []
    for wid, table, cycles, value, ref, page, build, construction, source in ROWS:
        C = build()
        n = len(C)
        k = len(cycles.split(","))
        if n != value - 1:
            raise SystemExit(f"STOP: {wid} has {n} vertices, the survey's value {value} needs {value - 1}")
        used = {C[i][j] for i in range(n) for j in range(n) if i != j}
        if not used <= set(range(k)):
            raise SystemExit(f"STOP: {wid} uses colors {sorted(used)}")
        text = "".join("".join("0" if i == j else str(C[i][j]) for j in range(n)) + "\n" for i in range(n))
        path = os.path.join(out, "witnesses", wid + ".colormat")
        with open(path, "w") as f:
            f.write(text)
        result = "not checked"
        if "--no-check" not in sys.argv:
            pats = cycles.replace(",", "/")
            ext = subprocess.run([sys.executable, CONTROLS, path, pats], capture_output=True, text=True, check=True)
            cdir = os.path.join(out, "checks", wid)
            r = subprocess.run([sys.executable, CHECK, path, pats, cdir] + ext.stdout.split() + ["--tables-XII-XIII"],
                               capture_output=True, text=True)
            recs = [json.loads(ln) for ln in open(os.path.join(cdir, "checks.jsonl"))]
            summ = [x for x in recs if x.get("check") == "summary"]
            result = summ[-1]["result"] if r.returncode == 0 and summ else "FAIL"
        rows.append({"id": wid, "table": table, "cycles": cycles, "n": n, "survey_value": value, "survey_ref": ref,
                     "page": page, "construction": construction, "source": source,
                     "sha256": hashlib.sha256(text.encode()).hexdigest(), "check": result})
        print(wid, n, rows[-1]["sha256"][:16], result, flush=True)
    with open(os.path.join(out, "XII_XIII_build.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
