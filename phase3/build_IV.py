"""Build the witnesses for Tables IVa, IVb and IVc (C4 against stars, and complete bipartite graphs).

Usage: python3 phase3/build_IV.py SRC OUT [--only=ID;ID] [--part=i/k] [--no-check]

SRC holds the sources. phase3/fetch_IV.sh fetches the two papers and Van Overberghe's repository, and copies the House
of Graphs files downloaded by hand when its CACHE folder has them in CACHE/hog. Each file is checked against its
SHA-256 pinned below before use. OUT receives witnesses/<id>.colormat, checks/<id>/ and IV_build.csv
(IV_build_part<i>of<k>.csv with --part=i/k). Color 0 avoids G (the row of the table), color 1 avoids H (the column); in
Table IVa G is C4 and H is the star K1,n. Unless --no-check is given, every witness is checked by
intake/subgraph/check_subgraph_colormat.py.

Each route names its source, and its page where the source has one. "built here" means the coloring was made here from a published
construction. "found here by computer search" means the coloring was found by the programs in phase3/search_IV/:
the colorings found by sa.c are stored in phase3/search_IV/found/, and the others are written below as their
parameters and rebuilt from them. Either way the bound stays credited to the survey's reference.

A graph with min degree d on N vertices whose complement has max degree N - 1 - d: the complement has no K1,n
exactly when N - 1 - d <= n - 1, that is d >= N - n (survey 3.3.1(a) and Boza8 p.1).
"""
import csv
import hashlib
import itertools
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from build_III import empty, add, complement, decode_g6, petersen, paley9, colormat, swap  # noqa: E402

CHECK = os.path.join(ROOT, "intake", "subgraph", "check_subgraph_colormat.py")
SEARCH = os.path.join(HERE, "search_IV")

SOURCES = {  # fetched by phase3/fetch_IV.sh
    "cws14.pdf": "676c2c4b39c56eca186709a29d8e0b56d44e7114dbdac0c4c795d4e014193c30",   # WuSZR author copy
    "wsr13.pdf": "439bc9a29a5fda96edf9155c0672cc4fde690ac46e69c18ee2c7ff32c038e894",   # WuSR author copy
}
VO_BIP = {  # Van Overberghe, github.com/Steven-VO/circulant-Ramsey at f972741, RamseyGraphs/Bipartite
    "K(3,4)K(2,5)n19.g6": "cd267fb23c9f87501354a6538f8c74685351b1d468d441be3dc3d236b70140b4",
    "K(3,4)K(3,3)n18.g6": "c753e210b83bb627f41467a6e89ec7d15c9cd4f868f2edee1ae6c3df1e19c10c",
    "K(3,4)K(3,4)n24.g6": "2c55695f5621729a3e3d56911efc3ee559048aa55602a6381c19d98313aa8c4f",
    "K(3,5)K(2,4)n18.g6": "916607a5cfd207dd773bf69c20069cea004d4f49d0fd4d2562fbaf62bfaf5741",
    "K(3,5)K(2,5)n20.g6": "e36d450e9a47ccf03fefe8bc08c3194663812385b0957d07a6e3f8c92668f467",
    "K(3,5)K(3,3)n20.g6": "e36d450e9a47ccf03fefe8bc08c3194663812385b0957d07a6e3f8c92668f467",
    "K(3,5)K(3,4)n24.g6": "45f75e89b4064f6f611141714c27a6f23ac5bb5fa871f27909db38fcd4d383e9",
    "K(2,8)K(2,6)n24.g6": "73c4fca732ece9164c3fe41ffcb0f81a67ea162ee727aa48ab671e5e469e5a7c",
    "K(2,10)K(2,7)n28.g6": "c7af5348a91b717cd144e2e363861e2a8c4fd66e60f9d5f074456d515ada0d8e",
    "K(2,10)K(2,8)n32.g6": "dc34ce42475c5b9da5c0690ed8db4995e45a4545de9eb1474ead4108d2702cb3",
    "K(2,11)K(2,3)n21.g6": "f325e4914a206167cc20347dd9529630f87b9a275296effd10ce63bf85f34ceb",
    "K(2,11)K(2,4)n24.g6": "f6fede963c700f859789902ee5fd6a1e482bfab20cf652ed554da8a59fb4f0e2",
    "K(2,11)K(2,6)n28.g6": "05bb6f59f9a690973cfa986eafd30d941efe1556e417bc459685798417e2c951",
    "K(2,11)K(2,7)n32.g6": "420761ba523d21b12554de47ed576384542991510a7ffa2606ad52dfbaf02c64",
    "K(2,11)K(2,8)n34.g6": "cade6b3a95cb1b7b2a2794cec261130959e63c5a18709a54409583ba839ffa4a",
    "K(2,11)K(2,9)n36.g6": "fc2e79e11e4ee5d514bda9338b5d91a947852fe5e0c32320f2c6bee91b348867",
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def need(src, name):
    data = open(os.path.join(src, name), "rb").read()
    if sha(data) != SOURCES[name]:
        raise SystemExit(f"STOP: {name} has SHA-256 {sha(data)}, expected {SOURCES[name]}")
    return data


def pdf_text(src, name):
    import pypdfium2
    need(src, name)
    doc = pypdfium2.PdfDocument(os.path.join(src, name))
    return "".join(doc[i].get_textpage().get_text_range() for i in range(len(doc)))


# ---------- small standard graphs ----------

def cycle(n):
    A = empty(n)
    for i in range(n):
        add(A, i, (i + 1) % n)
    return A


def complete(n):
    A = empty(n)
    for i in range(n):
        for j in range(i + 1, n):
            add(A, i, j)
    return A


def cube_q3():
    A = empty(8)
    for x in range(8):
        for b in range(3):
            add(A, x, x ^ (1 << b))
    return A


def perfect_or_near_matching(n):
    """A maximum matching on n vertices: i ~ i xor 1 (vertex n - 1 unmatched when n is odd)."""
    A = empty(n)
    for i in range(0, n - 1, 2):
        add(A, i, i + 1)
    return A


def circulant(n, dists):
    A = empty(n)
    for i in range(n):
        for d in dists:
            add(A, i, (i + d) % n)
    return A


def remove(A, gone):
    keep = [v for v in range(len(A)) if v not in set(gone)]
    pos = {v: t for t, v in enumerate(keep)}
    B = empty(len(keep))
    for v in keep:
        for w in A[v]:
            if w in pos:
                add(B, pos[v], pos[w])
    return B


# ---------- finite fields, Paley graphs, projective planes ----------

def field(q):
    """(elements, add, mul, zero) for GF(q), q prime or q in {4, 25}."""
    if all(q % p for p in range(2, q)):
        els = list(range(q))
        return els, (lambda a, b: (a + b) % q), (lambda a, b: (a * b) % q)
    if q == 4:   # GF(2)[x]/(x^2 + x + 1), element a0 + a1 x as the integer a0 + 2 a1
        def mul(a, b):
            r = 0
            for i in range(2):
                if (b >> i) & 1:
                    r ^= a << i
            if r & 4:
                r ^= 0b111
            return r
        return list(range(4)), (lambda a, b: a ^ b), mul
    if q == 25:  # GF(5)[x]/(x^2 - 2): 2 is not a square mod 5
        els = [(a, b) for a in range(5) for b in range(5)]
        return els, (lambda x, y: ((x[0] + y[0]) % 5, (x[1] + y[1]) % 5)), \
            (lambda x, y: ((x[0] * y[0] + 2 * x[1] * y[1]) % 5, (x[0] * y[1] + x[1] * y[0]) % 5))
    raise ValueError(q)


def paley(q):
    """Paley graph of order q (q = 1 mod 4): x ~ y when x - y is a nonzero square. srg(q, (q-1)/2, (q-5)/4, (q-1)/4)."""
    if q == 9:
        return paley9()
    els, plus, mul = field(q)
    zero = els[0]
    neg = {x: next(y for y in els if plus(x, y) == zero) for x in els}
    sq = {mul(x, x) for x in els if x != zero}
    A = empty(q)
    for s, x in enumerate(els):
        for t, y in enumerate(els):
            if s != t and plus(x, neg[y]) in sq:
                add(A, s, t)
    return A


def polarity_graph(q):
    """The Erdos-Renyi polarity graph ER_q: the points of PG(2, q), x ~ y (x != y) when x . y = 0 (orthogonal
    polarity). q^2 + q + 1 vertices; the q + 1 absolute points (x . x = 0) have degree q, the others q + 1; no C4.
    Returns (A, points, absolute point indices)."""
    els, plus, mul = field(q)
    zero, one = els[0], els[1]
    pts = [(x, y, one) for x in els for y in els] + [(x, one, zero) for x in els] + [(one, zero, zero)]
    def dot(a, b):
        s = zero
        for i in range(3):
            s = plus(s, mul(a[i], b[i]))
        return s
    n = len(pts)
    A = empty(n)
    for i in range(n):
        for j in range(i + 1, n):
            if dot(pts[i], pts[j]) == zero:
                add(A, i, j)
    absolute = [i for i in range(n) if dot(pts[i], pts[i]) == zero]
    return A, pts, absolute


# ---------- graphs printed in the papers ----------

def wuszr_gq(src, q):
    """WuSZR (Graphs Combin. 31, 2015), author copy cws14.pdf, Table 1 (PDF pp.6-7): the matrices M* of the simple polarity
    graphs G_2, G_3, G_4, rows v1..v(q^2+q+1), read from the PDF's text layer."""
    txt = pdf_text(src, "cws14.pdf")
    n = q * q + q + 1
    start = txt.index("Table 1 The adjacency matrices")
    start = txt.index("(%s) G%d" % ("abc"[q - 2], q), start)
    rows = re.findall(r"v(\d+) ([01]{%d})\r?\n" % n, txt[start:])
    rows = rows[:n]
    if [int(r[0]) for r in rows] != list(range(1, n + 1)):
        raise SystemExit(f"STOP: WuSZR Table 1 G{q} not read as {n} rows v1..v{n}")
    A = empty(n)
    for i, (_, r) in enumerate(rows):
        for j, c in enumerate(r):
            if c == "1":
                if i == j:
                    raise SystemExit("STOP: WuSZR M* has a loop")
                add(A, i, j)
    if not all(i in A[j] for i in range(n) for j in A[i]):
        raise SystemExit(f"STOP: WuSZR G{q} not symmetric")
    return A


def wusr_matrix(src, table, labels):
    """A matrix printed in WuSR (Discrete Appl. Math. 186, 2015), author copy wsr13.pdf, Appendix, read from the text
    layer: the rows after 'Table <table>. Matrix of graph', one per label, digits separated by spaces."""
    txt = pdf_text(src, "wsr13.pdf")
    start = txt.index("Table %s. Matrix of graph" % table)
    n = len(labels)
    A = empty(n)
    pos = start
    for i, lab in enumerate(labels):
        m = re.compile(r"%s((?: [01]){%d})\r?\n" % (re.escape(lab), n)).search(txt, pos)
        if not m:
            raise SystemExit(f"STOP: WuSR Table {table} row {lab} not found")
        pos = m.end()
        for j, c in enumerate(m.group(1).split()):
            if c == "1":
                add(A, i, j)
    if not all(i in A[j] for i in range(n) for j in A[i]):
        raise SystemExit(f"STOP: WuSR Table {table} not symmetric")
    return A


def wusr_h20_series(src):
    """WuSR Appendix 1, Construction 1 (p.11): H20 from Table 3; H21..H24 by the rule
    E(H_i) = (E(H_(i-1)) minus E_(i-21)) plus {u_(i-21) x : x an end of an edge of E_(i-21)};
    each result is compared with the printed Tables 4-7."""
    lab20 = ["v%d,%d" % (i, j) for i in range(4) for j in range(4)] + ["w%d" % k for k in range(4)]
    H = wusr_matrix(src, "3", lab20)
    E = [[((0, 0), (1, 0)), ((2, 0), (3, 2))], [((0, 2), (2, 1)), ((1, 1), (3, 0))],
         [((0, 1), (3, 1)), ((1, 2), (2, 2))], [((0, 3), (3, 3)), ((1, 3), (2, 3))]]
    v = lambda ij: ij[0] * 4 + ij[1]
    out = {20: H}
    labels = lab20
    for j in range(4):
        n = len(H)
        B = empty(n + 1)
        for a in range(n):
            for b in H[a]:
                add(B, a, b)
        for x, y in E[j]:
            if v(y) not in B[v(x)]:
                raise SystemExit(f"STOP: WuSR E{j} edge not in H{20 + j}")
            B[v(x)].discard(v(y))
            B[v(y)].discard(v(x))
            add(B, n, v(x))
            add(B, n, v(y))
        H = B
        labels = labels + ["u%d" % j]
        printed = wusr_matrix(src, str(4 + j), labels)
        if printed != H:
            raise SystemExit(f"STOP: WuSR H{21 + j} by the rule differs from Table {4 + j}")
        out[21 + j] = H
    return out


def h50():
    """WuSR Appendix 2 (p.14), Robertson's pentagon-pentagram (via Hafner): V = {u_ij, v_ij : 0 <= i, j <= 4};
    u_ij ~ u_ij' iff j - j' = +-1; v_ij ~ v_ij' iff j - j' = +-2; u_ij ~ v_i'j' iff j = i i' + j' (mod 5).
    The Hoffman-Singleton graph, the (7,5)-cage. Vertex order: u_00..u_44, then v_00..v_44."""
    idx = {}
    for t in "uv":
        for i in range(5):
            for j in range(5):
                idx[(t, i, j)] = len(idx)
    A = empty(50)
    for i in range(5):
        for j in range(5):
            for jp in range(5):
                if (j - jp) % 5 in (1, 4):
                    add(A, idx[("u", i, j)], idx[("u", i, jp)])
                if (j - jp) % 5 in (2, 3):
                    add(A, idx[("v", i, j)], idx[("v", i, jp)])
            for ip in range(5):
                for jp in range(5):
                    if j == (i * ip + jp) % 5:
                        add(A, idx[("u", i, j)], idx[("v", ip, jp)])
    return A, idx


def wusr_h40_h41_h4x(src):
    """WuSR Appendix 2: H40 = H50 minus {u_4j, v_4j} (Construction 3, p.15); H41 (Construction 4, p.15, compared with
    Table 9); H42..H49 (Construction 5, p.16) = H50 minus u00, u01, u02, v01, v11, v21, v31, v41 in that order."""
    A, idx = h50()
    keys = sorted(idx, key=idx.get)
    k40 = [k for k in keys if k[1] != 4]
    H40 = remove(A, [idx[k] for k in keys if k[1] == 4])
    p = {k: t for t, k in enumerate(k40)}
    H41 = empty(41)
    for a in range(40):
        for b in H40[a]:
            add(H41, a, b)
    for x, y in ((("u", 0, 0), ("v", 1, 0)), (("u", 0, 1), ("v", 2, 1)), (("u", 3, 2), ("u", 3, 3))):
        if p[y] not in H41[p[x]]:
            raise SystemExit("STOP: WuSR Construction 4 edge not in H40")
        H41[p[x]].discard(p[y])
        H41[p[y]].discard(p[x])
        add(H41, 40, p[x])
        add(H41, 40, p[y])
    lab41 = ["%s%d,%d" % k for k in k40] + ["w"]
    if wusr_matrix(src, "9", lab41) != H41:
        raise SystemExit("STOP: WuSR H41 by the rule differs from Table 9")
    order = [("u", 0, 0), ("u", 0, 1), ("u", 0, 2), ("v", 0, 1), ("v", 1, 1), ("v", 2, 1), ("v", 3, 1), ("v", 4, 1)]
    H4x = {50 - t: remove(A, [idx[k] for k in order[:t]]) for t in range(1, 9)}
    return H40, H41, H4x


# ---------- symmetric Hadamard matrices ----------

def hadamard_sylvester(m):
    H = [[1]]
    while len(H) < m:
        H = [r + r for r in H] + [r + [-x for x in r] for r in H]
    if len(H) != m:
        raise ValueError(m)
    return H


def hadamard_paley2(q):
    """Paley's second construction (q = 1 mod 4 prime power): the symmetric conference matrix C of order q + 1
    (Jacobsthal matrix bordered by ones), H = [[C + I, C - I], [C - I, -C - I]], symmetric, order 2(q + 1)."""
    if q == 9:
        els = [(a, b) for a in range(3) for b in range(3)]
        plus = lambda x, y: ((x[0] + y[0]) % 3, (x[1] + y[1]) % 3)
        mul = lambda x, y: ((x[0] * y[0] - x[1] * y[1]) % 3, (x[0] * y[1] + x[1] * y[0]) % 3)
    else:
        els, plus, mul = field(q)
    zero = els[0]
    neg = {x: next(y for y in els if plus(x, y) == zero) for x in els}
    sq = {mul(x, x) for x in els if x != zero}
    chi = lambda x: 0 if x == zero else (1 if x in sq else -1)
    n = q + 1
    C = [[0] * n for _ in range(n)]
    for i in range(1, n):
        C[0][i] = C[i][0] = 1
        for j in range(1, n):
            C[i][j] = chi(plus(els[i - 1], neg[els[j - 1]]))
    I = lambda i, j: 1 if i == j else 0
    H = [[0] * (2 * n) for _ in range(2 * n)]
    for i in range(n):
        for j in range(n):
            H[i][j] = C[i][j] + I(i, j)
            H[i][n + j] = H[n + i][j] = C[i][j] - I(i, j)
            H[n + i][n + j] = -C[i][j] - I(i, j)
    return H


def kron(A, B):
    return [[a * b for a in ra for b in rb] for ra in A for rb in B]


def symmetric_hadamard(m):
    if m & (m - 1) == 0:
        return hadamard_sylvester(m)
    if m in (12, 20, 28, 36):
        return hadamard_paley2(m // 2 - 1)
    if m in (24, 40):
        return kron(hadamard_sylvester(2), symmetric_hadamard(m // 2))
    raise ValueError(m)


def hadamard_graph(m):
    """From a symmetric Hadamard matrix H of order m = 4n - 4: switch rows and columns together (D H D, D diagonal,
    D_kk = H_0k) so that row and column 0 are all +1, drop vertex 0, and join i ~ j (i != j) when the entry is -1.
    On the 4n - 5 vertices any two have at most n - 1 common neighbors (no K2,n) and in the complement at most
    n - 2 (no K2,n-1): two rows orthogonal to each other and to the all-ones row agree in exactly m/4 places as
    -1/-1 and m/4 as +1/+1. Derivation written here for survey 3.3.2(i) [LoM1]; LoM1 itself not read."""
    H = symmetric_hadamard(m)
    if any(H[i][j] != H[j][i] for i in range(m) for j in range(m)):
        raise SystemExit("STOP: Hadamard matrix not symmetric")
    if any(sum(H[i][k] * H[j][k] for k in range(m)) != (m if i == j else 0) for i in range(m) for j in range(m)):
        raise SystemExit("STOP: not a Hadamard matrix")
    d = H[0]
    S = [[d[i] * H[i][j] * d[j] for j in range(m)] for i in range(m)]
    A = empty(m - 1)
    for i in range(1, m):
        for j in range(i + 1, m):
            if S[i][j] == -1:
                add(A, i - 1, j - 1)
    return A


# ---------- files ----------

def vo_bip(src, name):
    path = os.path.join(src, "circulant-Ramsey", "RamseyGraphs", "Bipartite", name)
    data = open(path, "rb").read()
    if sha(data) != VO_BIP[name]:
        raise SystemExit(f"STOP: {name} has SHA-256 {sha(data)}, expected {VO_BIP[name]}")
    return decode_g6(data.decode().split()[0])


HOG_FILES = {  # House of Graphs graph id -> SHA-256 of the graph6 file Christopher Smolen downloaded by hand, 8 Dec 2026
    53036: "522e409f17cd184caafee3bdf43c0cfd015719c47d2f90411ca1e94ced8200a3",
    56941: "4038ab9bf357926a579decc731974ae1b3f5a48c934d61efdfef1823844e25a2",
    56942: "3309a10a53e5ce53db14d92f10f16760daf7a30a7e43d1d09806366fddad5c57",
    56943: "3be40f21dc8ba2a2356d22436ca24213834f14c4d15754b2a976ee4c013e065a",
    56944: "7143e1ff1c9f5e3ff35bc9aa81035637fd9ff761aa2d8fae65b3ac35c1ea2864",
    56945: "c9f74677c9e1eaa177745309943525cdd10ebf3321f296bbf02a836c291afc59",
}


def hog(src, gid):
    """A House of Graphs graph (houseofgraphs.org/graphs/<id>), downloaded by hand as graph6 into SRC/hog/ (the site
    disallows automated fetching and gives no license, so the file is not stored here)."""
    d = os.path.join(src, "hog")
    names = [f for f in sorted(os.listdir(d)) if re.search(r"(?<!\d)%d(?!\d)" % gid, f)] if os.path.isdir(d) else []
    if len(names) != 1:
        raise SystemExit(f"STOP: expected one file for House of Graphs graph {gid} in {d}, found {names}")
    data = open(os.path.join(d, names[0]), "rb").read()
    if sha(data) != HOG_FILES.get(gid):
        raise SystemExit(f"STOP: House of Graphs {gid} file has SHA-256 {sha(data)}, expected {HOG_FILES.get(gid)}")
    lines = [l for l in data.decode().split() if not l.startswith(">>")]
    return decode_g6(lines[0])


def found(cid):
    """A coloring found here by computer search, stored in phase3/search_IV/found/<id>.colormat."""
    rows = [l.strip() for l in open(os.path.join(SEARCH, "found", cid + ".colormat")) if l.strip()]
    return rows


def kst(nm):
    """(s, t) with s <= t for Ks,t; C4 = K2,2."""
    if nm == "C4":
        return 2, 2
    a, b = map(int, re.fullmatch(r"K(\d+),(\d+)", nm).groups())
    return min(a, b), max(a, b)


def cid_of(table, G, H, n):
    return f"{table}_{G.replace(',', 'x')}_{H.replace(',', 'x')}_n{n}"


def block_circulant2(b, d00, d11, d01):
    """Two blocks of b vertices, (0, i) = i and (1, i) = b + i: (0,i) ~ (0,j) iff j - i in +-d00, (1,i) ~ (1,j) iff
    j - i in +-d11, (0,i) ~ (1,j) iff j - i in d01 (mod b)."""
    A = empty(2 * b)
    for i in range(b):
        for d in d00:
            add(A, i, (i + d) % b)
        for d in d11:
            add(A, b + i, b + (i + d) % b)
        for d in d01:
            add(A, i, b + (i + d) % b)
    return A


def block_circulant2_plus(b, d00, d11, d01, extra):
    """block_circulant2 on 2b vertices and one more vertex 2b, joined to all of block 0 when extra has bit 1 and to
    all of block 1 when extra has bit 2."""
    B = block_circulant2(b, d00, d11, d01)
    A = empty(2 * b + 1)
    for i in range(2 * b):
        for j in B[i]:
            add(A, i, j)
        if (extra & 1 and i < b) or (extra & 2 and i >= b):
            add(A, 2 * b, i)
    return A


# ---------- the routes ----------

WUSZR = "WuSZR (Graphs Combin. 31 (2015)), author copy www.cs.rit.edu/~spr/PUBL/cws14.pdf"
WUSR = "WuSR (Discrete Appl. Math. 186 (2015)), author copy www.cs.rit.edu/~spr/PUBL/wsr13.pdf"
VOD = "github.com/Steven-VO/circulant-Ramsey f972741, RamseyGraphs/Bipartite"
HERE_C = "built here (MIT, this repository)"
SEARCH_C = "found here by computer search (MIT, this repository)"


def build_rows(src):
    out = []

    def row(table, G, H, rows, route, construction, source, credit, stored=True):
        rows = [r if isinstance(r, str) else "".join(r) for r in rows]
        out.append(dict(table=table, G=G, H=H, n=len(rows), rows=rows, route=route, construction=construction,
                        source=source, file_credit=credit, stored=stored))

    def c4_star(n, A, route, construction, source, credit=HERE_C, stored=True):
        """Table IVa: color 0 = A (no C4), color 1 = its complement (no K1,n when min degree >= N - n)."""
        row("IVa", "C4", f"K1,{n}", colormat(A), route, construction, source, credit, stored)

    def searched(table, G, H, n, how):
        cid = cid_of(table, G, H, n)
        rows = found(cid)
        row(table, G, H, rows, "computer_search", how + f"; stored as phase3/search_IV/found/{cid}.colormat",
            "phase3/search_IV", SEARCH_C)

    def circ(table, G, H, n, dists):
        row(table, G, H, colormat(circulant(n, dists)), "computer_search",
            f"circulant coloring on Z_{n}: color 0 joins i, j when j - i = +-d, d in {{{', '.join(map(str, dists))}}}; "
            "found here by exhaustive search over circulant colorings (phase3/search_IV/circ.c)",
            "phase3/search_IV", SEARCH_C)

    def bcirc(table, G, H, n, d00, d11, d01):
        row(table, G, H, colormat(block_circulant2(n // 2, d00, d11, d01)), "computer_search",
            f"2-block circulant coloring on 2 x Z_{n // 2} (phase3/build_IV.py block_circulant2): color 0 is "
            f"D00 = +-{{{', '.join(map(str, d00))}}}, D11 = +-{{{', '.join(map(str, d11))}}}, "
            f"D01 = {{{', '.join(map(str, d01))}}}; found here by exhaustive search over 2-block circulant colorings "
            "(phase3/search_IV/bc.c)", "phase3/search_IV", SEARCH_C)

    def bcirc1(table, G, H, n, d00, d11, d01, extra):
        side = {1: "block 0", 2: "block 1", 3: "both blocks"}.get(extra, "neither block")
        row(table, G, H, colormat(block_circulant2_plus((n - 1) // 2, d00, d11, d01, extra)), "computer_search",
            f"2-block circulant coloring on 2 x Z_{(n - 1) // 2} plus one vertex (phase3/build_IV.py "
            f"block_circulant2_plus): color 0 is D00 = +-{{{', '.join(map(str, d00))}}}, D11 = +-{{{', '.join(map(str, d11))}}}, "
            f"D01 = {{{', '.join(map(str, d01))}}}, the extra vertex joined in color 0 to {side}; found here by "
            "exhaustive search over such colorings (phase3/search_IV/bc1.c)", "phase3/search_IV", SEARCH_C)

    sa = "found here by simulated annealing (phase3/search_IV/sa.c)"

    # ----- Table IVa: C4 against K1,n; color 0 is a C4-free graph on N vertices with min degree >= N - n -----
    c4_star(2, complete(3), "construction", "K3 (min degree 2 >= 3 - 2)", "survey 3.3.1; standard graph")
    for n, N in ((3, 5), (4, 6), (5, 7), (6, 8)):
        c4_star(n, cycle(N), "construction", f"the cycle C{N} (min degree 2 >= {N} - {n})", "standard graph")
    c4_star(7, petersen(), "construction", "the Petersen graph (3-regular, girth 5)", "standard graph")
    searched("IVa", "C4", "K1,8", 11, sa + "; a C4-free graph on 11 vertices with min degree 3")
    E3, _, abs3 = polarity_graph(3)
    c4_star(9, remove(E3, [abs3[0]]), "construction",
            "the polarity graph ER_3 of PG(2,3) minus one absolute point (its neighbors are not absolute and drop from "
            "degree 4 to 3; min degree 3 >= 12 - 9)", "survey 3.3.2(d) [Par3]; polarity graph built here")
    c4_star(10, E3, "construction", "the polarity graph ER_3 of PG(2,3) (13 vertices, min degree 3)",
            "survey 3.3.2(d) [Par3]; polarity graph built here")
    G4 = wuszr_gq(src, 4)
    c4_star(11, remove(G4, [19] + sorted(G4[19])), "construction",
            "WuSZR Construction 14 with q = 4: H15 = G_4 minus the closed neighborhood of v20 (G_4 from the printed "
            "matrix, Table 1(c)); 4-regular", WUSZR + " (PDF pages) pp.6-7 Table 1(c), p.9 Construction 14")
    searched("IVa", "C4", "K1,12", 16, sa + "; a C4-free graph on 16 vertices with min degree 4")
    # Construction 13 (q = 4): H20 = G_4 minus v21; H_(20 - i) = H_(21 - i) minus v_(16 + i)
    for n, i in ((15, 1), (14, 2), (13, 3)):
        gone = [20] + [16 + k - 1 for k in range(1, i + 1)]
        c4_star(n, remove(G4, gone), "construction",
                f"WuSZR Construction 13 with q = 4, i = {i}: H{20 - i} = G_4 minus v21 and "
                + ", ".join(f"v{16 + k}" for k in range(1, i + 1)) + " (G_4 from the printed matrix, Table 1(c)); min degree 4",
                WUSZR + " (PDF pages) pp.6-7 Table 1(c), pp.8-9 Construction 13")
    E4, _, abs4 = polarity_graph(4)
    c4_star(16, remove(E4, [abs4[0]]), "construction",
            "the polarity graph ER_4 of PG(2,4) minus one absolute point (its neighbors are not absolute and drop from "
            "degree 5 to 4; min degree 4 >= 20 - 16)", "survey 3.3.2(d) [Par3]; polarity graph built here")
    c4_star(17, E4, "construction", "the polarity graph ER_4 of PG(2,4) (21 vertices, min degree 4)",
            "survey 3.3.2(d) [Par3]; polarity graph built here")
    H2x = wusr_h20_series(src)
    for n, N in ((18, 22), (19, 23), (20, 24)):
        c4_star(n, H2x[N], "construction",
                f"WuSR Construction 1: H{N} from the (4,5)-graph H20 of Table 3 by the stated edge replacements "
                f"(checked against the printed Table {N - 17}); min degree 4", WUSR + " Appendix 1, pp.11-13")
    E5, pts5, abs5 = polarity_graph(5)
    gone21 = [pts5.index(p) for p in [(0, 0, 1), (1, 1, 0), (2, 1, 0), (3, 1, 0), (4, 1, 0)]]
    c4_star(21, remove(E5, gone21), "computer_search",
            "the polarity graph ER_5 of PG(2,5) minus the points (0,0,1), (1,1,0), (2,1,0), (3,1,0), (4,1,0); min "
            "degree 5 on 26 vertices; the five points found here by exhaustive search over vertex deletions "
            "(phase3/search_IV/er_delete.py)", "phase3/search_IV", SEARCH_C)
    searched("IVa", "C4", "K1,22", 27, sa + "; a C4-free graph on 27 vertices with min degree 5")
    a, b_ = abs5[0], abs5[1]
    c = (E5[a] & E5[b_]).pop()
    c4_star(23, remove(E5, [a, b_, c]), "construction",
            "WuSZR Construction 15 with q = 5: G_5 minus two absolute points and their common neighbor (in WuSZR's "
            "labels v21, v31 and v30); G_5 built here as the polarity graph ER_5 of PG(2,5) (WuSZR print G_q only "
            "for q <= 4); min degree 5", WUSZR + " (PDF pages) pp.9-10 Construction 15")
    searched("IVa", "C4", "K1,24", 29, sa + "; a C4-free graph on 29 vertices with min degree 5")
    c4_star(25, remove(E5, [abs5[0]]), "construction",
            "the polarity graph ER_5 of PG(2,5) minus one absolute point (min degree 5 >= 30 - 25)",
            "survey 3.3.2(d) [Par3]; polarity graph built here")
    c4_star(26, E5, "construction", "the polarity graph ER_5 of PG(2,5) (31 vertices, min degree 5)",
            "survey 3.3.2(d) [Par3]; polarity graph built here")
    searched("IVa", "C4", "K1,27", 32, sa + "; a C4-free graph on 32 vertices with min degree 5 (the (5,5)-graph "
             "of order 32 that WuSR p.7 attribute to Wang was not read here)")
    for n, gid in ((28, 53036), (29, 56941), (30, 56942), (31, 56943), (32, 56944), (33, 56945)):
        c4_star(n, hog(src, gid), "author_file",
                f"House of Graphs graph {gid}, H{n + 6} of Boza8 Lemma 9 (no C4; its complement has max degree "
                f"{n - 1}), in color 0", f"Boza8 (arXiv 2409.12770v2) p.4, the identifiers and Lemma 9; houseofgraphs.org/graphs/{gid}",
                "House of Graphs; not stored (no license)", stored=False)
    H40, H41, H4x = wusr_h40_h41_h4x(src)
    c4_star(34, H40, "construction", "the (6,5)-cage H40 = H50 minus {u_4j, v_4j} (WuSR Construction 3); 6-regular",
            WUSR + " Appendix 2, pp.14-15")
    c4_star(35, H41, "construction", "WuSR Construction 4: H41 (checked against the printed Table 9); 6-regular",
            WUSR + " Appendix 2, pp.15-16")
    for n, N in ((36, 42), (37, 43), (38, 44), (39, 45), (40, 46)):
        c4_star(n, H4x[N], "construction",
                f"WuSR Construction 5: H{N} = H50 minus the first {50 - N} of u00, u01, u02, v01, v11, v21, v31, v41; "
                "min degree 6", WUSR + " Appendix 2, p.16")
    # ----- Tables IVb and IVc: Km,n against Kk,l -----
    def b(table, G, H, rows, route, construction, source, credit=HERE_C):
        row(table, G, H, rows, route, construction, source, credit)

    def matching(table, G, H, N):
        """3.3.1: K1,2 = P3; color 1 a maximum matching (no P3), color 0 the rest."""
        b(table, G, H, swap(colormat(perfect_or_near_matching(N))), "construction",
          f"color 1 a maximum matching on {N} vertices (no K1,2 = P3), color 0 the rest", "survey 3.3.1 [ChH2]; "
          "construction written here")

    def cyc1(table, G, H, N):
        """K1,3: color 1 the cycle C_N (no K1,3), color 0 its complement (survey 3.3.2(b) [HaMe3])."""
        b(table, G, H, swap(colormat(cycle(N))), "construction",
          f"color 1 the cycle C{N} (2-regular, no K1,3), color 0 its complement", "survey 3.3.2(b) [HaMe3]; "
          "construction written here")

    pet = colormat(petersen())        # color 0 = Petersen, color 1 = L(K5)
    lk5 = swap(pet)                   # color 0 = L(K5), color 1 = Petersen
    PET1 = "color 1 the Petersen graph (3-regular, no C4), color 0 its complement L(K5) (any two vertices have at " \
           "most 4 common neighbors, any three at most 2)"
    for t in ("IVb",):
        matching(t, "K2,2", "K1,2", 3)
        b(t, "K2,2", "K1,3", colormat(cycle(5)), "construction", "C5 in color 0 and its complement C5 in color 1",
          "standard graph")
        for n, N in ((4, 6), (5, 7), (6, 8)):
            b(t, "K2,2", f"K1,{n}", colormat(cycle(N)), "construction",
              f"color 0 the cycle C{N}, color 1 its complement (max degree {N - 3})", "standard graph")
        b(t, "K2,2", "K2,2", colormat(cycle(5)), "construction", "C5 in each color", "standard graph")
        matching(t, "K2,3", "K1,2", 4)
        cyc1(t, "K2,3", "K1,3", 6)
        b(t, "K2,3", "K1,4", swap(colormat(cube_q3())), "construction",
          "color 1 the cube Q3 (3-regular), color 0 its complement (any two vertices have at most 2 common "
          "neighbors)", "standard graph; derivation written here")
        b(t, "K2,3", "K1,5", colormat(paley(9)), "construction",
          "color 0 the Paley graph of order 9 (srg(9,4,1,2)), color 1 its complement (4-regular)", "standard graph")
        E2, _, _ = polarity_graph(2)
        b(t, "K2,3", "K2,2", swap(colormat(E2)), "construction",
          "color 1 the polarity graph ER_2 (7 vertices, no C4), color 0 its complement", "polarity graph built here")
        b(t, "K2,3", "K2,3", colormat(paley(9)), "construction",
          "the Paley graph of order 9, srg(9,4,1,2), and its complement", "survey 3.3.2(g) [EHM2]; standard graph")
        matching(t, "K2,4", "K1,2", 5)
        cyc1(t, "K2,4", "K1,3", 7)
        b(t, "K2,4", "K1,4", swap(colormat(cube_q3())), "construction",
          "as for K2,3 against K1,4: color 1 the cube Q3, color 0 its complement (no K2,3, so no K2,4)",
          "standard graph; derivation written here")
        b(t, "K2,4", "K2,2", swap(colormat(remove(petersen(), [0, 1]))), "construction",
          "color 1 the Petersen graph minus two adjacent vertices (no C4), color 0 its complement",
          "derivation written here")
        b(t, "K2,4", "K2,4", colormat(paley(13)), "construction",
          "the Paley graph of order 13, srg(13,6,2,3), and its complement", "survey 3.3.2(g) [EHM2]; standard graph")
        matching(t, "K2,5", "K1,2", 6)
        cyc1(t, "K2,5", "K1,3", 8)
        b(t, "K2,5", "K1,4", lk5, "construction", PET1, "standard graph; derivation written here")
        b(t, "K2,5", "K2,2", lk5, "construction", PET1, "standard graph; derivation written here")
        b(t, "K2,5", "K2,4", colormat(hadamard_graph(16)), "construction",
          "color 0 the graph of a symmetric Hadamard matrix of order 16 (Sylvester), built as in phase3/build_IV.py hadamard_graph",
          "survey 3.3.2(i) [LoM1]; derivation written here")
        b(t, "K2,5", "K2,5", colormat(paley(17)), "construction",
          "the Paley graph of order 17, srg(17,8,3,4), and its complement", "survey 3.3.2(g) [EHM2]; standard graph")
        matching(t, "K2,6", "K1,2", 7)
        cyc1(t, "K2,6", "K1,3", 9)
        b(t, "K2,6", "K1,4", lk5, "construction", PET1, "standard graph; derivation written here")
        b(t, "K2,6", "K2,5", colormat(hadamard_graph(20)), "construction",
          "color 0 the graph of a symmetric Hadamard matrix of order 20 (Paley's second construction, q = 9), built as in "
          "phase3/build_IV.py hadamard_graph", "survey 3.3.2(i) [LoM1]; derivation written here")
        matching(t, "K3,3", "K1,2", 6)
        cyc1(t, "K3,3", "K1,3", 7)
        b(t, "K3,3", "K1,4", lk5, "construction", PET1, "standard graph; derivation written here")
        b(t, "K3,3", "K2,2", lk5, "construction", PET1, "standard graph; derivation written here")
        matching(t, "K3,4", "K1,2", 6)
        cyc1(t, "K3,4", "K1,3", 8)
        b(t, "K3,4", "K1,4", lk5, "construction", PET1, "standard graph; derivation written here")
        b(t, "K3,4", "K2,2", lk5, "construction", PET1, "standard graph; derivation written here")
        for H, f in (("K2,5", "K(3,4)K(2,5)n19.g6"), ("K3,3", "K(3,4)K(3,3)n18.g6"), ("K3,4", "K(3,4)K(3,4)n24.g6")):
            b(t, "K3,4", H, colormat(vo_bip(src, f)), "author_file", f"VO file {f} in color 0", VOD,
              "Van Overberghe (GPL-3.0)")
        matching(t, "K3,5", "K1,2", 8)
        cyc1(t, "K3,5", "K1,3", 9)
        for H, f in (("K2,4", "K(3,5)K(2,4)n18.g6"), ("K2,5", "K(3,5)K(2,5)n20.g6"), ("K3,3", "K(3,5)K(3,3)n20.g6"),
                     ("K3,4", "K(3,5)K(3,4)n24.g6")):
            b(t, "K3,5", H, colormat(vo_bip(src, f)), "author_file", f"VO file {f} in color 0", VOD,
              "Van Overberghe (GPL-3.0)")
    # IVc
    t = "IVc"
    b(t, "K2,6", "K2,5", colormat(hadamard_graph(20)), "construction",
      "color 0 the graph of a symmetric Hadamard matrix of order 20 (Paley's second construction, q = 9), built as in "
      "phase3/build_IV.py hadamard_graph", "survey 3.3.2(i) [LoM1]; derivation written here")
    E3, _, _ = polarity_graph(3)
    b(t, "K2,7", "K2,2", swap(colormat(E3)), "construction",
      "color 1 the polarity graph ER_3 (13 vertices, no C4), color 0 its complement", "polarity graph built here")
    for G, H, m, how in (("K2,7", "K2,6", 24, "H2 x H12, H12 by Paley's second construction with q = 5"),
                         ("K2,8", "K2,7", 28, "Paley's second construction, q = 13"),
                         ("K2,9", "K2,8", 32, "Sylvester"),
                         ("K2,10", "K2,9", 36, "Paley's second construction, q = 17"),
                         ("K2,11", "K2,10", 40, "H2 x H20, H20 by Paley's second construction with q = 9")):
        b(t, G, H, colormat(hadamard_graph(m)), "construction",
          f"color 0 the graph of a symmetric Hadamard matrix of order {m} ({how}), built as in phase3/build_IV.py hadamard_graph",
          "survey 3.3.2(i) [LoM1]; derivation written here")
    for G, q in (("K2,7", 25), ("K2,8", 29), ("K2,10", 37), ("K2,11", 41)):
        k = (q - 1) // 2
        b(t, G, G, colormat(paley(q)), "construction",
          f"the Paley graph of order {q}, srg({q},{k},{(q - 5) // 4},{(q - 1) // 4}), and its complement",
          "survey 3.3.2(g) [EHM2]; standard graph")
    for G, H, f in (("K2,8", "K2,6", "K(2,8)K(2,6)n24.g6"), ("K2,10", "K2,7", "K(2,10)K(2,7)n28.g6"),
                    ("K2,10", "K2,8", "K(2,10)K(2,8)n32.g6"), ("K2,11", "K2,3", "K(2,11)K(2,3)n21.g6"),
                    ("K2,11", "K2,4", "K(2,11)K(2,4)n24.g6"), ("K2,11", "K2,6", "K(2,11)K(2,6)n28.g6"),
                    ("K2,11", "K2,7", "K(2,11)K(2,7)n32.g6"), ("K2,11", "K2,8", "K(2,11)K(2,8)n34.g6"),
                    ("K2,11", "K2,9", "K(2,11)K(2,9)n36.g6")):
        b(t, G, H, colormat(vo_bip(src, f)), "author_file", f"VO file {f} in color 0", VOD, "Van Overberghe (GPL-3.0)")

    # ----- entries found by computer search (Christopher Smolen's decision of 7 Dec 2026) -----
    for spec in SEARCHED:
        table, G, H, N, kind = spec[:5]
        if kind == "circ":
            circ(table, G, H, N, spec[5])
        elif kind == "bc":
            bcirc(table, G, H, N, *spec[5:])
        elif kind == "bc1":
            bcirc1(table, G, H, N, *spec[5:])
        else:
            searched(table, G, H, N, sa)
    return out


# (table, G, H, N, how, ...): circ = circulant on Z_N with distances; bc = 2-block circulant (D00, D11, D01);
# sa = simulated annealing, coloring stored in phase3/search_IV/found
SEARCHED = [
    ("IVb", "K2,3", "K1,6", 10, "circ", (1, 2)),
    ("IVb", "K2,4", "K1,5", 10, "circ", (2, 4, 5)),
    ("IVb", "K2,4", "K1,6", 12, "bc", (1,), (2,), (0, 1, 2, 3)),
    ("IVb", "K2,4", "K2,3", 11, "bc1", (1,), (2,), (0, 1, 2), 1),
    ("IVb", "K2,5", "K1,5", 12, "circ", (1, 4, 5, 6)),
    ("IVb", "K2,5", "K1,6", 13, "sa"),
    ("IVb", "K2,5", "K2,3", 12, "circ", (1, 2, 5)),
    ("IVb", "K2,6", "K1,5", 13, "circ", (1, 2, 3, 5)),
    ("IVb", "K2,6", "K1,6", 14, "bc", (1, 2), (1, 3), (0, 1, 2, 3)),
    ("IVb", "K2,6", "K2,2", 11, "sa"),
    ("IVb", "K2,6", "K2,3", 13, "circ", (1, 2, 3, 5)),
    ("IVb", "K2,6", "K2,4", 16, "bc", (1, 2), (3, 4), (0, 1, 2, 3, 5)),
    ("IVb", "K3,3", "K1,5", 11, "circ", (1, 2, 3)),
    ("IVb", "K3,3", "K1,6", 12, "circ", (1, 2, 3)),
    ("IVb", "K3,3", "K2,3", 12, "circ", (1, 2, 5)),
    ("IVb", "K3,3", "K2,4", 15, "sa"),
    ("IVb", "K3,3", "K2,5", 17, "circ", (3, 5, 6, 7)),
    ("IVb", "K3,3", "K3,3", 17, "circ", (3, 5, 6, 7)),
    ("IVb", "K3,4", "K1,5", 12, "circ", (1, 2, 3, 6)),
    ("IVb", "K3,4", "K1,6", 13, "sa"),
    ("IVb", "K3,4", "K2,3", 13, "sa"),
    ("IVb", "K3,4", "K2,4", 16, "bc", (1, 2), (2, 3, 4), (0, 2, 3, 5)),
    ("IVb", "K3,5", "K1,4", 12, "sa"),
    ("IVb", "K3,5", "K1,5", 14, "sa"),
    ("IVb", "K3,5", "K1,6", 16, "bc", (1, 2), (2, 3), (0, 1, 2, 3, 4, 6)),
    ("IVb", "K3,5", "K2,2", 13, "sa"),
    ("IVb", "K3,5", "K2,3", 16, "bc", (1, 2), (2, 3), (0, 1, 2, 3, 4, 6)),
    ("IVc", "K2,6", "K2,2", 11, "sa"),
    ("IVc", "K2,6", "K2,3", 13, "circ", (1, 2, 3, 5)),
    ("IVc", "K2,6", "K2,4", 16, "bc", (1, 2), (3, 4), (0, 1, 2, 3, 5)),
    ("IVc", "K2,6", "K2,6", 20, "bc", (1, 3), (2, 4, 5), (0, 1, 2, 4, 5)),
    ("IVc", "K2,7", "K2,3", 16, "bc", (1, 2), (2, 3), (0, 1, 2, 3, 4, 6)),
    ("IVc", "K2,7", "K2,4", 18, "bc", (1, 2), (3, 4), (0, 1, 2, 4, 5, 7)),
    ("IVc", "K2,7", "K2,5", 20, "bc", (1, 3), (2, 4, 5), (0, 1, 2, 3, 5, 6)),
    ("IVc", "K2,8", "K2,2", 14, "sa"),
    ("IVc", "K2,8", "K2,3", 17, "sa"),
    ("IVc", "K2,8", "K2,4", 19, "sa"),
    ("IVc", "K2,8", "K2,5", 21, "circ", (1, 3, 4, 5, 6, 9)),
    ("IVc", "K2,9", "K2,2", 15, "sa"),
    ("IVc", "K2,9", "K2,3", 18, "sa"),
    ("IVc", "K2,9", "K2,4", 21, "sa"),
    ("IVc", "K2,9", "K2,5", 24, "bc", (1, 2, 3), (3, 4, 5), (0, 1, 3, 4, 5, 7, 8, 10)),
    ("IVc", "K2,9", "K2,6", 26, "bc", (1, 2, 4), (3, 5, 6), (0, 1, 2, 4, 5, 6, 8, 9)),
    ("IVc", "K2,9", "K2,7", 28, "bc", (1, 2, 4), (3, 5, 6, 7), (0, 1, 2, 5, 6, 8, 10, 11)),
    ("IVc", "K2,9", "K2,9", 32, "bc", (1, 3, 4), (4, 5, 7), (0, 1, 2, 4, 5, 7, 8, 10, 11, 12)),
    ("IVc", "K2,10", "K2,2", 16, "bc", (1, 2, 3), (1, 2, 3, 4), (0, 1, 2, 3, 5)),
    ("IVc", "K2,10", "K2,3", 20, "bc", (1, 2, 3, 5), (1, 3, 4, 5), (0, 1, 2, 3, 5, 6)),
    ("IVc", "K2,10", "K2,5", 26, "bc", (1, 3, 4), (2, 5, 6), (0, 1, 2, 4, 5, 6, 7, 8, 10)),
    ("IVc", "K2,10", "K2,6", 26, "bc", (1, 2, 4), (3, 5, 6), (0, 1, 2, 4, 5, 6, 8, 9)),
    ("IVc", "K2,11", "K2,2", 17, "sa"),
]


def survey_kinds():
    """(table, G, H) -> the survey's kind for Tables IVa, IVb, IVc, from the transcription."""
    kinds = {}
    for r in csv.DictReader(open(os.path.join(HERE, "cells_DS1rev18_tables_III_XIII.csv"), encoding="utf-8")):
        if r["table"] in ("IVa", "IVb", "IVc"):
            kinds[(r["table"], r["G"], r["H"])] = r["kind"]
    return kinds


def find_kst_minus(rows, color, s, t):
    """Some s vertices of `color` with at least t - 1 common neighbors (a copy of K_s,t-1), or None."""
    n = len(rows)
    nb = [{j for j in range(n) if j != i and rows[i][j] == color} for i in range(n)]
    for S in itertools.combinations(range(n), s):
        common = set(range(n)) - set(S)
        for v in S:
            common &= nb[v]
        if len(common) >= t - 1:
            return list(S)
    return None


def common_t(rows, color, r, t):
    """t vertices that are common neighbors in `color` of some r vertices (r = 0: any t vertices), or None."""
    n = len(rows)
    nb = [{j for j in range(n) if j != i and rows[i][j] == color} for i in range(n)]
    for S in itertools.combinations(range(n), r):
        common = set(range(n)) - set(S)
        for v in S:
            common &= nb[v]
        if len(common) >= t:
            return sorted(common)[:t]
    return None


def extension_args(rows, G, H, kind):
    """One-vertex-larger controls. For an exact value, the new vertex is joined in one color to every vertex: the
    other color is unchanged, so the value forces a copy in the first. For a bound, the new vertex is joined in
    color c to s vertices of color c that have t - 1 common neighbors (C4 = K2,2: two vertices with a common
    neighbor); the new vertex is then a t-th common neighbor, so color c contains K_s,t. If no s vertices have t - 1
    common neighbors, it is joined to t common neighbors of some s - 1 vertices instead, and with them it has t common
    neighbors. Only a color with neither gets no extension control (the notes say so)."""
    n = len(rows)
    args, notes = [], []
    for c, nm in ((0, G), (1, H)):
        other = 1 - c
        if kind == "exact":
            args.append(f"--extend={c}:0-{n - 1}:{other}")
            continue
        s, t = kst(nm)
        verts = find_kst_minus(rows, str(c), s, t)
        if not verts:
            # no s vertices with t - 1 common neighbors: take s - 1 vertices of color c with at least t common
            # neighbors (for s = 1, no vertices and all n) and join the new vertex to t of those neighbors; the
            # s - 1 vertices and the new vertex then have t common neighbors
            verts = common_t(rows, str(c), s - 1, t)
        if verts:
            args.append(f"--extend={c}:{','.join(map(str, verts))}:{other}")
        else:
            notes.append(f"color {c}: no K{s},{t - 1} and no K{s - 1},{t} to extend")
    return args, notes


def main():
    src, out = sys.argv[1], sys.argv[2]
    only = [x for a in sys.argv[3:] if a.startswith("--only=") for x in a.split("=", 1)[1].split(";")]
    part = [a for a in sys.argv[3:] if a.startswith("--part=")]
    pi, pk = map(int, part[0].split("=")[1].split("/")) if part else (0, 1)
    check = "--no-check" not in sys.argv
    os.makedirs(os.path.join(out, "witnesses"), exist_ok=True)
    kinds = survey_kinds()
    res = []
    for t, r in enumerate(build_rows(src)):
        cid = cid_of(r["table"], r["G"], r["H"], r["n"])
        if only and cid not in only:
            continue
        if t % pk != pi:
            continue
        path = os.path.join(out, "witnesses", cid + ".colormat")
        with open(path, "w") as f:
            f.write("\n".join(r["rows"]) + "\n")
        st = ""
        kind = kinds[(r["table"], r["G"], r["H"])]
        ext, notes = extension_args(r["rows"], r["G"], r["H"], kind)
        r["ext_notes"] = "; ".join(notes)
        if check:
            p = subprocess.run([sys.executable, CHECK, path, f"{r['G']}/{r['H']}", os.path.join(out, "checks", cid)]
                               + ext, capture_output=True, text=True)
            st = "PASS" if p.returncode == 0 else "FAIL"
        print(cid, r["route"], st, flush=True)
        res.append([cid, r["table"], r["G"], r["H"], r["n"], r["route"], r["construction"], r["source"],
                    r["file_credit"], r["stored"], hashlib.sha256(open(path, "rb").read()).hexdigest(), st, kind,
                    r["ext_notes"]])
    with open(os.path.join(out, f"IV_build{'_part%dof%d' % (pi, pk) if part else ''}.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "table", "G", "H", "n", "route", "construction", "source", "file_credit", "stored", "sha256",
                    "check", "survey_kind", "extension_notes"])
        w.writerows(res)


if __name__ == "__main__":
    main()
