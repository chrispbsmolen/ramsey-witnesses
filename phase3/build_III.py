"""Build the witnesses for Tables IIIa and IIIb (complete graphs and complete graphs minus an edge).

Usage: python3 phase3/build_III.py SRC OUT [--only=G,H] [--part=i/k] [--no-check]

SRC holds the published sources, each checked against its SHA-256 below before use (phase3/fetch_III.sh
fetches them). OUT receives witnesses/<id>.colormat, checks/<id>/ and III_build.csv. Color 0 avoids G (the
row of the table), color 1 avoids H (the column). Every witness is checked by
intake/subgraph/check_subgraph_colormat.py: K_k by clique.c and gen0, K_k - e (k >= 4) by the same two
programs through common neighborhoods, K3 - e (the path P3) by subg.c and VF2.

Each route below names its source and page. "built here" means the coloring was made here from a published
construction or from another witness of this repository; the bound stays credited to the survey's reference.
"""
import csv
import gzip
import hashlib
import itertools
import os
import re
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHECK = os.path.join(ROOT, "intake", "subgraph", "check_subgraph_colormat.py")

# published sources: file name in SRC -> SHA-256
SOURCES = {  # fetched by phase3/fetch_III.sh; the VO checkout and the Fidytek members are hashed further below
    "rk3j10.pdf": "9d145bebbcf2eb8f3f9e6383f44ba2b6dc88a665990b216cf71b11cbb5684bd3",
    "rk4j5_18.txt": "9c9b0fdd7f8376b1a687c6a4bdd4eb1eaf887ffee453afb45ad5cbad365623f0",
    "ang2_2602.11459_eprint": "a9a7ee78688e271a1198ebe7da5c0f64ef0b42520dc66b77131baf26a0a49880",
    "g55.42": "36ba90fb6727c9a876ecc127d8acbe9b9bf07a5b0925364a1b2f46f6e15052aa",
    "r5.6.58": "41bc270eeaf6f7136d88cccc71b8c19749d5a65c9c4dab3f9430d65429c558fb",
}
VO_FILES = {
    "J4J8n29.g6": "08264fdfe50bc59943753903eeaf2a24d9dd876054f3252d2bb9ff4679918d4b",
    "J4K8n35.g6": "74dfd6519328a98e948c74ceca123623d65cbd4ac1acef6764be08728ad2be59",
    "J4J10n42.g6": "d5fc9f9cfb15c24b92279ed56be29a5e8e2772557fcef4da9e9293257c384a88",
    "K4J8n51.g6": "48a406103048c8d2618dc8671626129eb15ba9736be4855ad4d44d80d5cd1692",
    "K4J9n61.g6": "3aa10b156e2d10b883e11063e53b10b134d54c278f297c8f1027fe47aeb5978b",
    "J5J6n36.g6": "e9d4ec0fcfd678c0eed6dc7fee3cce3a121fbef55c94c929a7ebfd366ccac13c",
    "J5J7n64.g6": "3e9b8b3ca9c473a81fd46fa1ead09b2cc2ba8f1f96eb0f325996c4cd64c05c8e",
    "J5J9n68.g6": "b7f04df9008216d812e9f96a8099942282b0c34e37ca988c304dc1873e8fc541",
    "K5J8n80.g6": "388e837b63967adcf33652cb4d66b5bd9ffbb5333539acff4ac94b5644058c7d",
    "K5J9n120.g6": "e780bf8d78a4f2f3cda25af3c5afb345fc926e708a4d4ffd595d3579b6125d22",
    "J6J8n82.g6": "59ca279b3284293ccf289953bb2358a568f04fe16dfae2c066fca989d95de1ca",
    "J5K6n42.g6": "408611111727b27095f73e3aaec344584d23955cf1de499f5e0384b7610b1b1f",
    "J4K9n40.g6": "86525964d1630e88c04eddd987374b0659b6ff63d0ffb827c2b5328c8d7ad256",
    "J4K10n48.g6": "cc708d8677b2e9ee6439f82a44c07fc53638022e24a0e86cc635c5a9e5fa9ee7",
    "K3J12n48.g6": "07726ea9ec7233655a1ca635dce11791014c8814daed1926db59f8c19c0f75b6",
    "K3J14n60.g6": "568e5ddf41c69236ec10ca4430b179f9dd2d2b4ed24ab6d00cc4bcd64ec1e91b",
}
FIDYTEK = {  # zip, member -> SHA-256 of the member (the zip is built by the site, so the member is what is pinned)
    ("fidytek_k4_kme.zip", "dataset_k4kme/k4k4e_10.g6"): "b14e14252d038f62fb0a0ff06667ec1d712200774cbb27bf1e1451f3334b5f4f",
    ("fidytek_k4e_kme.zip", "dataset_k4ekme/k4ek5e_12.g6"): "6dd20f1ca2c35026128d7d72ac7e7e4bb9e9eac5df878ea29ab4dbb6076ce8da",
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def need(src, name):
    path = os.path.join(src, name)
    data = open(path, "rb").read()
    want = SOURCES.get(name)
    if want and sha(data) != want:
        raise SystemExit(f"STOP: {name} has SHA-256 {sha(data)}, expected {want}")
    return data


# ---------- graphs as adjacency sets ----------

def empty(n):
    return [set() for _ in range(n)]


def add(A, u, v):
    if u != v:
        A[u].add(v)
        A[v].add(u)


def complement(A):
    n = len(A)
    return [set(range(n)) - A[i] - {i} for i in range(n)]


def decode_g6(s):
    s = s.strip()
    b = [c - 63 for c in s.encode()]
    if b[0] == 63:
        n = (b[1] << 12) | (b[2] << 6) | b[3]
        b = b[4:]
    else:
        n = b[0]
        b = b[1:]
    bits = [(x >> t) & 1 for x in b for t in range(5, -1, -1)]
    A = empty(n)
    p = 0
    for j in range(1, n):
        for i in range(j):
            if bits[p]:
                add(A, i, j)
            p += 1
    return A


def circulant(n, dists):
    A = empty(n)
    for i in range(n):
        for d in dists:
            add(A, i, (i + d) % n)
    return A


def block_circulant(b, blocks):
    """Exoo's notation: blocks[(r, c)] is the set of positions of color 1 in the first row of block (r, c);
    entry (i, j) of block (r, c) is color 1 when (j - i) mod b is in that set."""
    r = max(k[0] for k in blocks) + 1
    A = empty(r * b)
    for (R, C), S in blocks.items():
        for i in range(b):
            for j in range(b):
                if (j - i) % b in S:
                    add(A, R * b + i, C * b + j)
    return A


def gf16_cube_graph():
    """GF(16) = GF(2)[x]/(x^4 + x + 1); x ~ y when x - y (= x + y) is a nonzero cube (Ra1 p.140, mark g)."""
    def mul(a, b):
        r = 0
        for _ in range(4):
            if b & 1:
                r ^= a
            b >>= 1
            a <<= 1
            if a & 16:
                a ^= 0b10011
        return r
    cubes = {mul(mul(x, x), x) for x in range(1, 16)}
    A = empty(16)
    for x in range(16):
        for y in range(16):
            if x != y and (x ^ y) in cubes:
                add(A, x, y)
    return A


def ra1_construction1(p):
    """Ra1 (JCMCC 8, 1990) p.138, Construction 1: V = X1..X4, X_i = {x_in : 1 <= n <= p};
    E = {x_in x_(i+1)m : i = 1, 3; n != m} u {x_in x_jn : i = 1, 2; j = 3, 4}."""
    A = empty(4 * p)
    v = lambda i, m: (i - 1) * p + (m - 1)
    for i in (1, 3):
        for n_ in range(1, p + 1):
            for m in range(1, p + 1):
                if n_ != m:
                    add(A, v(i, n_), v(i + 1, m))
    for i in (1, 2):
        for j in (3, 4):
            for n_ in range(1, p + 1):
                add(A, v(i, n_), v(j, n_))
    return A


def petersen():
    A = empty(10)
    for i in range(5):
        add(A, i, (i + 1) % 5)
        add(A, 5 + i, 5 + (i + 2) % 5)
        add(A, i, 5 + i)
    return A


def schlafli_lines():
    """The 27 lines on a cubic surface, two lines adjacent when they meet: srg(27, 10, 1, 5), every edge in
    exactly one triangle. Lines a_i, b_i (i = 1..6) and c_ij; a_i meets b_j (i != j) and c_ij; b_i meets c_ij;
    c_ij meets c_kl when {i, j} and {k, l} are disjoint."""
    names = [("a", i) for i in range(6)] + [("b", i) for i in range(6)] + \
        [("c", ij) for ij in itertools.combinations(range(6), 2)]
    idx = {x: t for t, x in enumerate(names)}
    A = empty(27)
    for i in range(6):
        for j in range(6):
            if i != j:
                add(A, idx[("a", i)], idx[("b", j)])
    for ij in itertools.combinations(range(6), 2):
        for i in ij:
            add(A, idx[("a", i)], idx[("c", ij)])
            add(A, idx[("b", i)], idx[("c", ij)])
        for kl in itertools.combinations(range(6), 2):
            if not set(ij) & set(kl):
                add(A, idx[("c", ij)], idx[("c", kl)])
    return A


def paley9():
    """Paley graph of order 9 (GF(9) = GF(3)[i], i^2 = -1): x ~ y when x - y is a nonzero square."""
    els = [(a, b) for a in range(3) for b in range(3)]
    def mul(x, y):
        return ((x[0] * y[0] - x[1] * y[1]) % 3, (x[0] * y[1] + x[1] * y[0]) % 3)
    squares = {mul(x, x) for x in els if x != (0, 0)}
    A = empty(9)
    for s, x in enumerate(els):
        for t, y in enumerate(els):
            if s != t and ((x[0] - y[0]) % 3, (x[1] - y[1]) % 3) in squares:
                add(A, s, t)
    return A


def ce_plus_21():
    """Ra3 (Ars Combin. 36, 1993) pp.225-226: V = {x} u {y, ybar : y in Z10}; y ~ z iff y - z = +-1, +-4;
    ybar ~ zbar iff y - z = +-2, +-3, 5; y ~ zbar iff y - z = 0, +-1, +-3 (mod 10); x ~ every y."""
    A = empty(21)
    Y = lambda y: 1 + y % 10
    Yb = lambda y: 11 + y % 10
    for y in range(10):
        add(A, 0, Y(y))
        for z in range(10):
            d = (y - z) % 10
            if d in (1, 9, 4, 6):
                add(A, Y(y), Y(z))
            if d in (2, 8, 3, 7, 5):
                add(A, Yb(y), Yb(z))
            if d in (0, 1, 9, 3, 7):
                add(A, Y(y), Yb(z))
    return A


def mpr_figure1(src):
    """MPR (McKay, Piwakowski, Radziszowski), author copy rk3j10.pdf, pp.6-7, Figure 1: adjacency lists of a
    (10,36,162)-graph, read from the PDF's text layer."""
    import pypdfium2
    need(src, "rk3j10.pdf")
    doc = pypdfium2.PdfDocument(os.path.join(src, "rk3j10.pdf"))
    txt = "".join(doc[i].get_textpage().get_text_range() for i in range(len(doc)))
    # The lists are read in order 0..35. In the text layer the page number can run into a label ("6" + "30:" reads
    # "630:"), so a label is accepted when it ends with the expected vertex number; the symmetry test below
    # catches any misreading.
    A = empty(36)
    seen = set()
    for m in re.finditer(r"(\d+):((?:\s+\d+){9})", txt):
        v = len(seen)
        nb = [int(x) for x in m.group(2).split()]
        if v < 36 and m.group(1).endswith(str(v)) and all(w < 36 for w in nb):
            seen.add(v)
            for w in nb:
                A[v].add(w)
    sym = all(v in A[w] for v in range(36) for w in A[v])
    if seen != set(range(36)) or any(len(a) != 9 for a in A) or not sym:
        raise SystemExit("STOP: MPR Figure 1 not read as 36 lists of 9 with a symmetric result")
    return A


def matrix_txt(path):
    """A 0/1 matrix printed as rows of digits (spaces and brackets ignored)."""
    rows = []
    for line in open(path):
        d = re.sub(r"[^01]", "", line)
        if d:
            rows.append(d)
    joined = "".join(rows)
    n = int(round(len(joined) ** 0.5))
    if n * n != len(joined):
        raise SystemExit(f"STOP: {path} is not a square matrix")
    A = empty(n)
    for i in range(n):
        for j in range(n):
            if joined[i * n + j] == "1":
                add(A, i, j)
    return A


def colormat(A0):
    """color 0 = edges of A0, color 1 = the rest"""
    n = len(A0)
    return ["".join("0" if (j == i or j in A0[i]) else "1" for j in range(n)) for i in range(n)]


def swap(rows):
    return ["".join({"0": "1", "1": "0"}[c] if j != i else "0" for j, c in enumerate(r)) for i, r in enumerate(rows)]


def induced(rows, keep):
    return ["".join(rows[i][j] for j in keep) for i in keep]


def join_two(rows_a, rows_b, cross):
    """Disjoint union of two colorings with every cross edge in color `cross`."""
    a, b = len(rows_a), len(rows_b)
    out = [r + cross * b for r in rows_a] + [cross * a + r for r in rows_b]
    return [r[:i] + "0" + r[i + 1:] for i, r in enumerate(out)]


def add_vertex(rows, color):
    n = len(rows)
    return [r + color for r in rows] + [color * n + "0"]


def perfect_matching_coloring(n, avoid_p3_color):
    """3.1.a: the color that must avoid P3 = K3 - e is a perfect matching; the other color is K_n minus it."""
    other = "1" if avoid_p3_color == "0" else "0"
    rows = []
    for i in range(n):
        rows.append("".join("0" if i == j else (avoid_p3_color if j == (i ^ 1) else other) for j in range(n)))
    return rows


def vo(src, name):
    path = os.path.join(src, "circulant-Ramsey", "RamseyGraphs", "Jn", name)
    data = open(path, "rb").read()
    if sha(data) != VO_FILES[name]:
        raise SystemExit(f"STOP: {name} has SHA-256 {sha(data)}, expected {VO_FILES[name]}")
    return decode_g6(data.decode().split()[0])


def fidytek(src, zname, member):
    z = zipfile.ZipFile(os.path.join(src, zname))
    data = z.read(member)
    if sha(data) != FIDYTEK[(zname, member)]:
        raise SystemExit(f"STOP: {member} has SHA-256 {sha(data)}, expected {FIDYTEK[(zname, member)]}")
    return [decode_g6(s) for s in data.decode().split()], sha(data)


def kk(nm):
    """('K', k) for Kk, ('J', k) for Kk-e"""
    m = re.fullmatch(r"K(\d+)(-e)?", nm)
    return ("J" if m.group(2) else "K"), int(m.group(1))


# ---------- the routes ----------

def build_rows(src):
    out = []

    def row(G, H, rows, route, construction, source, credit, stored):
        out.append(dict(G=G, H=H, n=len(rows), rows=rows, route=route, construction=construction,
                        source=source, file_credit=credit, stored=stored))

    pm_src = "survey item 3.1.a, p.16: R(K3 - e, K_k) = R(K3 - e, K_(k+1) - e) = 2k - 1"
    pm_con = "3.1.a: the color avoiding K3 - e (the path P3) is a perfect matching on {n} vertices, the other color " \
             "its complement, whose largest clique has {c}"
    # K3-e against K_m - e (m = 3..11): value 2m - 3, witness on 2m - 4 vertices
    for m in range(3, 12):
        n = 2 * m - 4
        row("K3-e", f"K{m}-e", perfect_matching_coloring(n, "0"), "formula_3.1.a",
            pm_con.format(n=n, c=f"{n // 2} vertex" if n // 2 == 1 else f"{n // 2} vertices"), pm_src, "built here (MIT, this repository)", True)
    # K_m - e (m = 4..7) and K_m (m = 3..10) against K3-e
    for nm, val in [("K3", 5), ("K4-e", 5), ("K4", 7), ("K5-e", 7), ("K5", 9), ("K6-e", 9), ("K6", 11),
                    ("K7-e", 11), ("K7", 13), ("K8", 15), ("K9", 17), ("K10", 19)]:
        n = val - 1
        row(nm, "K3-e", perfect_matching_coloring(n, "1"), "formula_3.1.a",
            pm_con.format(n=n, c=f"{n // 2} vertex" if n // 2 == 1 else f"{n // 2} vertices"), pm_src, "built here (MIT, this repository)", True)

    here = "built here (MIT, this repository)"
    VOD = "built here from Van Overberghe's J5J7n64.g6 (GPL-3.0, as that file)"
    # K3 against K_m - e
    K33 = empty(6)
    for i in range(3):
        for j in range(3, 6):
            add(K33, i, j)
    row("K3", "K4-e", colormat(K33), "construction", "K3,3 in color 0, two disjoint triangles in color 1",
        "ChH2 (the survey's reference; not read here)", here, True)
    row("K3", "K5-e", colormat(petersen()), "construction", "the Petersen graph in color 0, its complement in color 1",
        "the survey's reference Clan (not read here); the Petersen graph is triangle-free", here, True)
    row("K3", "K6-e", colormat(gf16_cube_graph()), "construction",
        "the GF(16) graph with x ~ y when x - y is a nonzero cube, in color 0",
        "McR (Congr. Numer. 81, 1991) p.89, abstract; Ra1 (JCMCC 8, 1990) p.138 (its graph G4 is this graph)", here, True)
    row("K3", "K7-e", colormat(ra1_construction1(5)), "construction", "Ra1 Construction 1, G5 (20 vertices)",
        "Ra1 p.138, Construction 1 and Theorem 1", here, True)
    row("K3", "K8-e", colormat(ra1_construction1(6)), "construction", "Ra1 Construction 1, G6 (24 vertices)",
        "Ra1 p.139, Corollary 1 (G_(k-2))", here, True)
    row("K3", "K9-e", colormat(circulant(30, [1, 3, 9, 14])), "construction",
        "circulant on Z30 with distances 1, 3, 9, 14 in color 0", "Ra1 p.139, Construction 2", here, True)
    row("K3", "K10-e", colormat(mpr_figure1(src)), "printed_graph",
        "the (10,36,162)-graph of MPR Figure 1 in color 0",
        "MPR, author copy users.cecs.anu.edu.au/~bdm/papers/rk3j10.pdf, pp.6-7, Theorem 2 and Figure 1",
        "built here from the printed figure; not stored (registration rule 4)", False)
    row("K3", "K11-e", colormat(circulant(41, [1, 4, 10, 16, 18])), "construction",
        "circulant on Z41 with distances 1, 4, 10, 16, 18 in color 0",
        "MPR, author copy users.cecs.anu.edu.au/~bdm/papers/rk3j10.pdf, p.7, proof of Theorem 3 (the graph of Wang, Wang and Yan, WWY2)", here, True)
    row("K3", "K12-e", colormat(vo(src, "K3J12n48.g6")), "author_file", "VO file K3J12n48.g6 in color 0",
        "github.com/Steven-VO/circulant-Ramsey f972741", "Van Overberghe (GPL-3.0)", True)
    row("K3", "K13-e", colormat(circulant(54, [2, 3, 9, 16, 20, 24])), "construction",
        "circulant on Z54 with distances 2, 3, 9, 16, 20, 24 in color 0", "GoeR2 p.5, proof of Theorem 2(c)", here, True)
    row("K3", "K14-e", colormat(vo(src, "K3J14n60.g6")), "author_file", "VO file K3J14n60.g6 in color 0",
        "github.com/Steven-VO/circulant-Ramsey f972741", "Van Overberghe (GPL-3.0)", True)
    ae = os.path.join(ROOT, "third_party", "google-research", "improved_bounds", "R(3, 15) >= 74.txt")
    row("K3", "K16-e", colormat(matrix_txt(ae)), "classical_witness",
        "the R(3,15) >= 74 witness of Nagda, Raghavan and Thakurta (73 vertices); K15 is a subgraph of K16 - e (3.1.b)",
        "survey 3.1.b; third_party/google-research (CC BY 4.0)", "Nagda, Raghavan and Thakurta (CC BY 4.0)", True)

    # K4-e against K_m - e
    row("K4-e", "K4-e", colormat(paley9()), "construction", "the Paley graph of order 9 in color 0, its complement "
        "(isomorphic to it) in color 1; every edge lies in exactly one triangle", "ChH1 (the survey's reference; not read here)", here, True)
    gs, h = fidytek(src, "fidytek_k4e_kme.zip", "dataset_k4ekme/k4ek5e_12.g6")
    row("K4-e", "K5-e", swap(colormat(gs[0])), "author_file", f"first graph of Fidytek's k4ek5e_12.g6 (sha256 {h}) in color 1",
        "Fidytek and Graff, dataset DOI 10.34808/w6ma-y715", "Fidytek and Graff (CC BY 4.0)", True)
    row("K5-e", "K4-e", colormat(gs[0]), "author_file", f"first graph of Fidytek's k4ek5e_12.g6 (sha256 {h}) in color 0",
        "Fidytek and Graff, dataset DOI 10.34808/w6ma-y715", "Fidytek and Graff (CC BY 4.0)", True)
    row("K4-e", "K6-e", colormat(gf16_cube_graph()), "construction",
        "the GF(16) cube graph in color 0 (triangle-free), its complement in color 1",
        "McR (Congr. Numer. 81, 1991) p.89, abstract, and p.91, Theorem 5", here, True)
    row("K6-e", "K4-e", swap(colormat(gf16_cube_graph())), "construction", "the GF(16) cube graph in color 1",
        "McR (Congr. Numer. 81, 1991) p.89, abstract, and p.91, Theorem 5", here, True)
    row("K4-e", "K7-e", colormat(schlafli_lines()), "construction",
        "the 10-regular graph on 27 vertices that McR call the Schlafli graph (built as the 27 lines of a cubic surface, "
        "meeting lines adjacent) in color 0, its complement in color 1", "McR (Congr. Numer. 81, 1991) p.91, Theorem 6",
        here, True)
    row("K7-e", "K4-e", swap(colormat(schlafli_lines())), "construction",
        "the 10-regular graph on 27 vertices that McR call the Schlafli graph in color 1, its complement in color 0",
        "McR (Congr. Numer. 81, 1991) p.91, Theorem 6", here, True)
    row("K7", "K4-e", swap(colormat(schlafli_lines())), "construction",
        "the 10-regular graph on 27 vertices that McR call the Schlafli graph in color 1, its complement in color 0 "
        "(no K7 - e, so no K7, 3.1.b)", "McR p.91, Theorem 6; survey 3.1.b", here, True)
    row("K4-e", "K8-e", colormat(vo(src, "J4J8n29.g6")), "author_file", "VO file J4J8n29.g6 in color 0",
        "github.com/Steven-VO/circulant-Ramsey f972741", "Van Overberghe (GPL-3.0)", True)
    row("K4-e", "K9-e", colormat(vo(src, "J4K8n35.g6")), "author_file",
        "VO file J4K8n35.g6 in color 0; its color 1 has no K8, so no K9 - e (3.1.b)",
        "github.com/Steven-VO/circulant-Ramsey f972741", "Van Overberghe (GPL-3.0)", True)
    row("K4-e", "K10-e", colormat(vo(src, "J4J10n42.g6")), "author_file", "VO file J4J10n42.g6 in color 0",
        "github.com/Steven-VO/circulant-Ramsey f972741", "Van Overberghe (GPL-3.0)", True)

    # K4 against K_m - e
    gs, h = fidytek(src, "fidytek_k4_kme.zip", "dataset_k4kme/k4k4e_10.g6")
    row("K4", "K4-e", swap(colormat(gs[0])), "author_file", f"first graph of Fidytek's k4k4e_10.g6 (sha256 {h}) in color 1",
        "Fidytek and Graff, dataset DOI 10.34808/nsea-xb70", "Fidytek and Graff (CC BY 4.0)", True)
    g18 = [decode_g6(s) for s in need(src, "rk4j5_18.txt").decode().split()]
    row("K4", "K5-e", colormat(g18[0]), "author_file", "first graph of the file rk4j5_18.txt in color 0",
        "supplementary page of James, Kahan and Rauer (JamKR) for their paper R(K6 - e, K4) = 30, "
        "geometrynyc.wixsite.com/ramsey", "James, Kahan and Rauer; not stored (registration rule 4)", False)
    row("K4", "K7-e", colormat(block_circulant(18, {(0, 0): {3, 7, 8, 9, 10, 11, 15}, (0, 1): {0, 2, 5, 9, 10, 11, 15},
                                                     (1, 0): {0, 3, 7, 8, 9, 13, 16},
                                                     (1, 1): {1, 3, 4, 6, 12, 14, 15, 17}})),
        "construction", "Exoo's block circulant, 2 blocks of 18, color 1 of his notation in color 0",
        "Exoo, New Lower Bounds for Table III (2000) p.2", here, True)
    row("K4", "K8-e", colormat(vo(src, "K4J8n51.g6")), "author_file", "VO file K4J8n51.g6 in color 0",
        "github.com/Steven-VO/circulant-Ramsey f972741", "Van Overberghe (GPL-3.0)", True)
    row("K4", "K9-e", colormat(vo(src, "K4J9n61.g6")), "author_file", "VO file K4J9n61.g6 in color 0",
        "github.com/Steven-VO/circulant-Ramsey f972741", "Van Overberghe (GPL-3.0)", True)

    # K5-e against K_m - e
    row("K5-e", "K5-e", colormat(ce_plus_21()), "construction", "Ra3's description of the CE+ graph on 21 vertices",
        "Ra3 (Ars Combin. 36, 1993) pp.225-226, section 2", here, True)
    no62 = vo(src, "J5J6n36.g6")
    row("K5-e", "K6-e", colormat(no62), "author_file", "VO file J5J6n36.g6 in color 0",
        "github.com/Steven-VO/circulant-Ramsey f972741", "Van Overberghe (GPL-3.0)", True)
    row("K6-e", "K5-e", swap(colormat(no62)), "author_file", "VO file J5J6n36.g6 in color 1",
        "github.com/Steven-VO/circulant-Ramsey f972741", "Van Overberghe (GPL-3.0)", True)
    vo62 = vo(src, "J5J7n64.g6")
    w57 = colormat(vo62)
    row("K5-e", "K7-e", w57, "author_file", "VO file J5J7n64.g6 in color 0",
        "github.com/Steven-VO/circulant-Ramsey f972741", "Van Overberghe (GPL-3.0)", True)
    row("K7-e", "K5-e", swap(w57), "author_file", "VO file J5J7n64.g6 in color 1",
        "github.com/Steven-VO/circulant-Ramsey f972741", "Van Overberghe (GPL-3.0)", True)
    row("K5", "K7-e", w57, "author_file", "VO file J5J7n64.g6 in color 0 (no K5 - e, so no K5, 3.1.b)",
        "github.com/Steven-VO/circulant-Ramsey f972741; survey 3.1.b", "Van Overberghe (GPL-3.0)", True)
    row("K7", "K5-e", swap(w57), "author_file", "VO file J5J7n64.g6 in color 1 (no K7 - e in color 0, so no K7, 3.1.b)",
        "github.com/Steven-VO/circulant-Ramsey f972741; survey 3.1.b", "Van Overberghe (GPL-3.0)", True)
    row("K5-e", "K8-e", add_vertex(w57, "1"), "built_from_witness",
        "VO file J5J7n64.g6 in color 0 plus one vertex joined in color 1 to all 64 (a K8 - e in color 1 would leave a "
        "K7 - e or a K7 in color 1 among the 64)", "Ea1 (the bound); construction built here", VOD, True)
    row("K5-e", "K9-e", colormat(vo(src, "J5J9n68.g6")), "author_file", "VO file J5J9n68.g6 in color 0",
        "github.com/Steven-VO/circulant-Ramsey f972741", "Van Overberghe (GPL-3.0)", True)
    row("K6-e", "K7-e", add_vertex(swap(swap(w57)), "0"), "built_from_witness",
        "VO file J5J7n64.g6 in color 0 plus one vertex joined in color 0 to all 64 (a K6 - e in color 0 through it would "
        "need a K5 - e or a K5 in color 0 among the 64)", "VO (the bound); construction built here", VOD, True)
    row("K7-e", "K6-e", swap(add_vertex(w57, "0")), "built_from_witness",
        "VO file J5J7n64.g6 in color 1 plus one vertex joined in color 1 to all 64",
        "VO (the bound); construction built here", VOD, True)

    # K5 against K_m - e
    anx = gzip.decompress(need(src, "ang2_2602.11459_eprint"))
    m = re.search(rb"\\begin\{verbatim\}\s*(\S+)\s*\\end\{verbatim\}", anx)
    row("K5", "K5-e", colormat(decode_g6(m.group(1).decode())), "printed_graph",
        "the graph6 string printed in Ang2 p.1 in color 0", "Ang2 (arXiv:2602.11459v1) p.1",
        "built here from the printed string; not stored (registration rule 4)", False)
    g55 = matrix_txt(os.path.join(src, "g55.42")) if need(src, "g55.42") else None
    row("K5", "K6-e", colormat(g55), "classical_witness",
        "Exoo's (5,5;42) coloring g55.42 (the repository's R(5,5) >= 43 witness, Exoo's Ramsey constructions page); "
        "K5 is a subgraph of K6 - e (3.1.b)", "survey 3.1.b; cs.indstate.edu/ge/RAMSEY/g55.42",
        "Exoo; not stored (registration rule 4)", False)
    row("K5", "K8-e", colormat(vo(src, "K5J8n80.g6")), "author_file", "VO file K5J8n80.g6 in color 0",
        "github.com/Steven-VO/circulant-Ramsey f972741", "Van Overberghe (GPL-3.0)", True)
    row("K5", "K9-e", colormat(vo(src, "K5J9n120.g6")), "author_file", "VO file K5J9n120.g6 in color 0",
        "github.com/Steven-VO/circulant-Ramsey f972741", "Van Overberghe (GPL-3.0)", True)

    # K6-e and K6
    row("K6-e", "K6-e", colormat(block_circulant(22, {
        (0, 0): {1, 3, 7, 8, 9, 10, 11, 12, 13, 14, 15, 19, 21}, (0, 1): {1, 4, 5, 6, 10, 11, 13, 18, 21},
        (1, 0): {1, 4, 9, 11, 12, 16, 17, 18, 21}, (1, 1): {1, 3, 7, 8, 9, 10, 11, 12, 13, 14, 15, 19, 21}})),
        "construction", "Exoo's block circulant, 2 blocks of 22, color 1 of his notation in color 0",
        "Exoo, New Lower Bounds for Table III (2000) p.4", here, True)
    row("K6-e", "K8-e", colormat(vo(src, "J6J8n82.g6")), "author_file", "VO file J6J8n82.g6 in color 0",
        "github.com/Steven-VO/circulant-Ramsey f972741", "Van Overberghe (GPL-3.0)", True)
    j5k6 = vo(src, "J5K6n42.g6")
    row("K6", "K5-e", swap(colormat(j5k6)), "author_file", "VO file J5K6n42.g6 in color 1",
        "github.com/Steven-VO/circulant-Ramsey f972741", "Van Overberghe (GPL-3.0)", True)

    r56 = matrix_txt(os.path.join(src, "r5.6.58")) if need(src, "r5.6.58") else None
    keep = list(range(57))
    w = [r[:57] for r in colormat(r56)[:57]]
    row("K6", "K6-e", w, "classical_witness",
        "the first 57 vertices of Exoo's (5,6;58) coloring r5.6.58 (the repository's R(5,6) >= 59 witness); its "
        "K5-free color is color 1, and K5 is a subgraph of K6 - e (3.1.b)",
        "survey 3.1.b; cs.indstate.edu/ge/RAMSEY/r5.6.58", "Exoo; not stored (registration rule 4)", False)

    # K7, K8, K9, K10 against K_m - e
    r57 = os.path.join(ROOT, "phase2", "witnesses", "R5_7_n79.g6.gz")
    row("K7", "K6-e", colormat(decode_g6(gzip.decompress(open(r57, "rb").read()).decode().split()[0])),
        "classical_witness", "the repository's R(5,7) >= 80 witness (Calkin, Erdos and Tovey's circulant on Z79) with "
        "its K5-free color as color 1; K5 is a subgraph of K6 - e (3.1.b)", "survey 3.1.b; phase2/witnesses",
        "built here (MIT, this repository)", True)
    for G, f, sw in (("K8", "J4K8n35.g6", True), ("K9", "J4K9n40.g6", False), ("K10", "J4K10n48.g6", True)):
        w = colormat(vo(src, f))
        row(G, "K4-e", swap(w) if sw else w, "author_file", f"VO file {f} in color {1 if sw else 0}",
            "github.com/Steven-VO/circulant-Ramsey f972741", "Van Overberghe (GPL-3.0)", True)
    # Two witnesses joined with every edge between them in the clique color (the survey marks these bounds Ea1, "easy
    # to obtain ... by using graphs establishing lower bounds with smaller parameters"). Color 0 is the clique color.
    k4_in_color1 = ["0111", "1011", "1101", "1110"]
    row("K8", "K5-e", join_two(swap(w57), k4_in_color1, "0"), "built_from_witness",
        "VO file J5J7n64.g6 in color 1 (64 vertices) and a K4 in color 1, every edge between them in color 0 (cliques of "
        "color 0 have at most 6 + 1 vertices; color 1 has no edge between the parts)",
        "Ea1 (the bound); construction built here", VOD, True)
    pet = colormat(petersen())
    row("K9", "K5-e", join_two(swap(w57), pet, "0"), "built_from_witness",
        "VO file J5J7n64.g6 in color 1 (64 vertices) and the Petersen graph in color 0 with its complement in color 1 "
        "(10 vertices), "
        "every edge between them in color 0 (cliques of color 0 have at most 6 + 2 vertices)",
        "Ea1 (the bound); construction built here", VOD, True)
    return out


def survey_kinds():
    """(G, H) -> the survey's kind for Tables IIIa and IIIb, from the transcription."""
    kinds = {}
    for r in csv.DictReader(open(os.path.join(HERE, "cells_DS1rev18_tables_III_XIII.csv"), encoding="utf-8")):
        if r["table"] in ("IIIa", "IIIb"):
            kinds[(r["G"], r["H"])] = r["kind"]
    return kinds


def find_clique(rows, color, size):
    """Some clique of `size` vertices in `color`, or None (networkx maximal cliques, first one large enough)."""
    import networkx as nx
    n = len(rows)
    G = nx.Graph()
    G.add_nodes_from(range(n))
    G.add_edges_from((i, j) for i in range(n) for j in range(i + 1, n) if rows[i][j] == color)
    for c in nx.find_cliques(G):
        if len(c) >= size:
            return sorted(c)[:size]
    return None


def find_kme(rows, color, k):
    """Some copy of K_k - e in `color` (k >= 3), as its k vertices, or None."""
    n = len(rows)
    nb = [{j for j in range(n) if j != i and rows[i][j] == color} for i in range(n)]
    for u in range(n):
        for v in range(u + 1, n):
            common = nb[u] & nb[v]
            if len(common) < k - 2:
                continue
            sub = ["".join(rows[a][b] for b in sorted(common)) for a in sorted(common)]
            c = find_clique(sub, color, k - 2) if k > 2 else []
            if c is not None:
                return sorted([u, v] + [sorted(common)[x] for x in c])
    return None


def extension_args(rows, G, H, kind):
    """One-vertex-larger controls. For an exact value, the new vertex is joined in one color to every vertex: the
    other color is unchanged, so the value forces a copy in the first. For a bound, the new vertex is joined in
    color c to a K_(m-1) of color c (forbidden K_m) or to a K_(k-1) - e of color c (forbidden K_k - e); with the
    new vertex either becomes the forbidden graph. A color with no such subgraph gets no extension control."""
    n = len(rows)
    args, notes = [], []
    for c, nm in ((0, G), (1, H)):
        other = 1 - c
        if kind == "exact":
            args.append(f"--extend={c}:0-{n - 1}:{other}")
            continue
        m = re.fullmatch(r"K(\d+)(-e)?", nm)
        k = int(m.group(1))
        verts = find_kme(rows, str(c), k - 1) if m.group(2) else find_clique(rows, str(c), k - 1)
        if verts:
            args.append(f"--extend={c}:{','.join(map(str, verts))}:{other}")
        else:
            notes.append(f"color {c}: no {'K%d - e' % (k - 1) if m.group(2) else 'K%d' % (k - 1)} to extend")
    return args, notes


def main():
    src, out = sys.argv[1], sys.argv[2]
    only = [a.split("=", 1)[1] for a in sys.argv[3:] if a.startswith("--only=")]
    part = [a for a in sys.argv[3:] if a.startswith("--part=")]
    pi, pk = map(int, part[0].split("=")[1].split("/")) if part else (0, 1)
    check = "--no-check" not in sys.argv
    os.makedirs(os.path.join(out, "witnesses"), exist_ok=True)
    kinds = survey_kinds()
    res = []
    for t, r in enumerate(build_rows(src)):
        if only and f"{r['G']},{r['H']}" not in only:
            continue
        if t % pk != pi:
            continue
        cid = f"III_{r['G']}_{r['H']}_n{r['n']}"
        path = os.path.join(out, "witnesses", cid + ".colormat")
        with open(path, "w") as f:
            f.write("\n".join(r["rows"]) + "\n")
        st = ""
        kind = kinds[(r["G"], r["H"])]
        ext, notes = extension_args(r["rows"], r["G"], r["H"], kind)
        r["ext_notes"] = "; ".join(notes)
        if check:
            p = subprocess.run([sys.executable, CHECK, path, f"{r['G']}/{r['H']}", os.path.join(out, "checks", cid)]
                               + ext, capture_output=True, text=True)
            st = "PASS" if p.returncode == 0 else "FAIL"
        print(cid, r["route"], st, flush=True)
        res.append([cid, r["G"], r["H"], r["n"], r["route"], r["construction"], r["source"], r["file_credit"],
                    r["stored"], hashlib.sha256(open(path, "rb").read()).hexdigest(), st, kind, r["ext_notes"]])
    with open(os.path.join(out, f"III_build{'_part%dof%d' % (pi, pk) if part else ''}.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "G", "H", "n", "route", "construction", "source", "file_credit", "stored", "sha256", "check", "survey_kind", "extension_notes"])
        w.writerows(res)


if __name__ == "__main__":
    main()
