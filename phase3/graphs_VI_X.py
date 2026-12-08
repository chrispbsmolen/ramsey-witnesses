"""Graphs used by phase3/build_VI_X.py. Each function returns an adjacency matrix (list of lists of 0/1).

Nothing here decides that a coloring is good: every witness is checked by intake/subgraph/check_subgraph_colormat.py.
srg_params() below is used only to confirm that a strongly regular graph came out with the parameters its name says.
"""
import itertools


def empty(n):
    return [[0] * n for _ in range(n)]


def add(A, i, j):
    if i != j:
        A[i][j] = A[j][i] = 1


def complement(A):
    n = len(A)
    return [[0 if i == j else 1 - A[i][j] for j in range(n)] for i in range(n)]


def from_pairs(n, adj):
    A = empty(n)
    for i in range(n):
        for j in range(i + 1, n):
            if adj(i, j):
                add(A, i, j)
    return A


def srg_params(A):
    """(v, k, lambda, mu) if A is strongly regular, else None."""
    n = len(A)
    nb = [{j for j in range(n) if A[i][j]} for i in range(n)]
    ks = {len(s) for s in nb}
    if len(ks) != 1:
        return None
    lam, mu = set(), set()
    for i in range(n):
        for j in range(i + 1, n):
            (lam if A[i][j] else mu).add(len(nb[i] & nb[j]))
    if len(lam) > 1 or len(mu) > 1:
        return None
    return (n, ks.pop(), lam.pop() if lam else None, mu.pop() if mu else None)


# ---------- unions and joins ----------

def disjoint_cliques(m, a):
    """m disjoint copies of K_a (m*a vertices); its complement is the complete multipartite graph K_{a,...,a}."""
    return from_pairs(m * a, lambda i, j: i // a == j // a)


def cliques_sharing_vertex(m, a):
    """m copies of K_a with one vertex (vertex 0) in common: 1 + m(a-1) vertices."""
    n = 1 + m * (a - 1)
    return from_pairs(n, lambda i, j: i == 0 or (i - 1) // (a - 1) == (j - 1) // (a - 1))


def tripartite_plus_two(a):
    """K_{a,a,a} with parts U1 = 0..a-1, U2 = a..2a-1, U3 = 2a..3a-1, a vertex s = 3a joined to U1 and a vertex t = 3a+1
    joined to U3 (s and t not adjacent). LinP arXiv:1909.13533v3 p.8."""
    n = 3 * a + 2
    A = from_pairs(3 * a, lambda i, j: i // a != j // a)
    A = [row + [0, 0] for row in A] + [[0] * n, [0] * n]
    for u in range(a):
        add(A, 3 * a, u)
        add(A, 3 * a + 1, 2 * a + u)
    return A


def cycle(n):
    return from_pairs(n, lambda i, j: (j - i) % n in (1, n - 1))


def circulant(n, dists):
    d = {x % n for x in dists} | {(-x) % n for x in dists}
    return from_pairs(n, lambda i, j: (j - i) % n in d)


def blowup(A, t):
    """A with every vertex replaced by t pairwise nonadjacent twins."""
    n = len(A)
    return from_pairs(n * t, lambda i, j: A[i // t][j // t] == 1)


def petersen():
    sub = list(itertools.combinations(range(5), 2))
    return from_pairs(10, lambda i, j: not set(sub[i]) & set(sub[j]))


def kneser(n, k):
    sub = list(itertools.combinations(range(n), k))
    return from_pairs(len(sub), lambda i, j: not set(sub[i]) & set(sub[j]))


def rook(a):
    """K_a x K_a: cells (r, c), adjacent when in the same row or column."""
    return from_pairs(a * a, lambda i, j: i // a == j // a or i % a == j % a)


def latin_square_graph_cyclic(m):
    """L3(m) from the Cayley table of Z_m: cells (r, c) with symbol r + c, adjacent when they share a row, a column or a
    symbol."""
    def adj(i, j):
        r1, c1, r2, c2 = i // m, i % m, j // m, j % m
        return r1 == r2 or c1 == c2 or (r1 + c1 - r2 - c2) % m == 0
    return from_pairs(m * m, adj)


# ---------- finite fields ----------

def gf(p, k):
    """GF(p^k) for k = 1 or 2: elements are pairs (a, b) = a + b x with x^2 = c for a nonsquare c mod p (k = 2), or
    integers (k = 1). Returns (elements, add, mul, zero)."""
    if k == 1:
        return list(range(p)), lambda a, b: (a + b) % p, lambda a, b: (a * b) % p, 0
    sq = {(y * y) % p for y in range(1, p)}
    c = min(x for x in range(1, p) if x not in sq)
    els = [(a, b) for a in range(p) for b in range(p)]

    def ad(u, v):
        return ((u[0] + v[0]) % p, (u[1] + v[1]) % p)

    def mu(u, v):
        return ((u[0] * v[0] + c * u[1] * v[1]) % p, (u[0] * v[1] + u[1] * v[0]) % p)
    return els, ad, mu, (0, 0)


def neg(F, x):
    els, ad, mu, z = F
    return next(y for y in els if ad(x, y) == z)


def squares(F):
    els, ad, mu, z = F
    return {mu(x, x) for x in els if x != z}


def paley(p, k=1):
    """Paley graph of order q = p^k (q = 1 mod 4): x ~ y when x - y is a nonzero square."""
    F = gf(p, k)
    els, ad, mu, z = F
    Q = squares(F)
    return from_pairs(len(els), lambda i, j: ad(els[i], neg(F, els[j])) in Q)


def two_block_cayley(F, D11, D12, D22):
    """Wesley arXiv:2410.03625v2 p.6: Gamma_G(D11, D12, D22) on V1 + V2 (two copies of the group G): x, y in V1 adjacent
    when y - x in D11, x, y in V2 when y - x in D22, x in V1 and y in V2 when y - x in D12. Vertex (b, x) is b*|G| + i."""
    els, ad, mu, z = F
    m = len(els)

    def diff(i, j):
        return ad(els[j], neg(F, els[i]))

    def adj(u, v):
        bu, bv = u // m, v // m
        i, j = u % m, v % m
        if bu == bv:
            return diff(i, j) in (D11 if bu == 0 else D22)
        if bu == 0:
            return diff(i, j) in D12
        return diff(j, i) in D12
    return from_pairs(2 * m, adj)


def zm(m):
    return list(range(m)), lambda a, b: (a + b) % m, lambda a, b: (a * b) % m, 0


def wesley_block_circulant(m, D11, D12):
    """Wesley Appendix A p.16: 2-block circulant on 2m vertices with D22 = complement of D11 in Z_m minus 0."""
    D22 = set(range(1, m)) - set(D11)
    return two_block_cayley(zm(m), set(D11), set(D12), D22)


# ---------- polar spaces over GF(2) ----------

def _vectors(d):
    return [v for v in itertools.product((0, 1), repeat=d) if any(v)]


def symplectic_graph(m):
    """Sp(2m, 2): points of PG(2m-1, 2), adjacent when orthogonal for x1y2 + x2y1 + ... (srg(63,30,13,15) for m = 3,
    srg(255,126,61,63) for m = 4)."""
    P = _vectors(2 * m)

    def B(x, y):
        return sum(x[2 * i] * y[2 * i + 1] + x[2 * i + 1] * y[2 * i] for i in range(m)) % 2
    return from_pairs(len(P), lambda i, j: B(P[i], P[j]) == 0)


def quadric_graph(m, kind):
    """Singular points of a nondegenerate quadric in PG(2m-1, 2), adjacent when orthogonal (collinear on the quadric).
    kind '+': Q = x1x2 + ... + x(2m-1)x(2m); kind '-': the last pair replaced by x^2 + xy + y^2."""
    d = 2 * m

    def Q(x):
        s = sum(x[2 * i] * x[2 * i + 1] for i in range(m))
        if kind == "-":
            a, b = x[d - 2], x[d - 1]
            s += a * a + b * b
        return s % 2

    def B(x, y):
        return (Q(tuple((a + b) % 2 for a, b in zip(x, y))) - Q(x) - Q(y)) % 2
    P = [v for v in _vectors(d) if Q(v) == 0]
    return from_pairs(len(P), lambda i, j: B(P[i], P[j]) == 0)


def skew_lines_pg3_2():
    """Lines of PG(3, 2) (2-dimensional subspaces of GF(2)^4), adjacent when skew: the complement of J_2(4, 2)."""
    vecs = _vectors(4)
    lines = set()
    for a, b in itertools.combinations(vecs, 2):
        c = tuple((x + y) % 2 for x, y in zip(a, b))
        lines.add(frozenset((a, b, c)))
    L = sorted(lines, key=sorted)
    return from_pairs(len(L), lambda i, j: not (L[i] & L[j]))


def polarity_minus_absolute(q):
    """Erdos-Renyi polarity graph ER_q (points of PG(2, q), x ~ y for x != y when x . y = 0) with one absolute point
    (x . x = 0) removed. q prime."""
    pts = []
    for v in itertools.product(range(q), repeat=3):
        if any(v):
            f = next(c for c in v if c)
            inv = pow(f, q - 2, q)
            w = tuple((c * inv) % q for c in v)
            if w not in pts:
                pts.append(w)

    def dot(x, y):
        return sum(a * b for a, b in zip(x, y)) % q
    absolute = next(p for p in pts if dot(p, p) == 0)
    pts = [p for p in pts if p != absolute]
    return from_pairs(len(pts), lambda i, j: dot(pts[i], pts[j]) == 0)


def zhao_wang_f(n):
    """ZhaoW arXiv:2211.02338v2 p.6 Prop. 3.3, read as follows. The 2-coloring of K5 with red C5 (i ~ i+1) and blue
    pentagram; vertex 0 is kept, vertices 1 and 4 become red K_n, vertices 2 and 3 become blue K_n; every edge between
    parts takes the color of the K5 edge between their vertices. The two red K_n are then blue-joined (1, 4 are
    pentagram neighbors) and the two blue K_n red-joined (2, 3 are C5 neighbors), as the proposition requires.
    Returns the red graph (1 + 4n vertices)."""
    part = [0] + [1] * n + [2] * n + [3] * n + [4] * n
    red_inside = {1, 4}

    def red(i, j):
        a, b = part[i], part[j]
        if a == b:
            return a in red_inside
        return (b - a) % 5 in (1, 4)
    return from_pairs(len(part), red)
