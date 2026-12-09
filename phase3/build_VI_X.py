"""Build the witnesses for Tables VI, VII, VIII, IXa, IXb and X (wheels and books against cycles, wheels against wheels,
books against books, fans against fans).

Usage: python3 phase3/build_VI_X.py SRC OUT [--only=ID;ID] [--part=i/k] [--no-check]

SRC holds the sources that phase3/fetch_VI_X.sh fetches: three arXiv papers and two repositories (Van Overberghe's
circulant-Ramsey and McKinley's ramsey-books-wheels). Each file is checked against its SHA-256 pinned below before
use. OUT receives witnesses/<id>.colormat, checks/<id>/ and VI_X_build.csv (VI_X_build_part<i>of<k>.csv with
--part=i/k). Color 0 avoids G (the row of the table),
color 1 avoids H (the column). Wheels: W_n = K1 + C_(n-1) has n vertices. Books: B_n = K2 + nK1 has n + 2 vertices.
Fans: F_n = K1 + nK2 has 2n + 1 vertices. Unless --no-check is given, every witness is checked by
intake/subgraph/check_subgraph_colormat.py with --tables-VI-X (registration, Amendment 4).

Each route names its source, and its page where the source has one. "built here" means the coloring was made here, from a published construction
where the route names one. A route whose graph comes from a file names the file and its license; such witnesses are
stored with the license notice in third_party/. "found here by computer search" means the coloring was found by the programs in
phase3/search_VI_X/ (phase3/search_VI_X/run_searches.sh): the colorings found by sat_search.py are stored in
phase3/search_VI_X/found/, and the circulant ones are written below as their distance sets. Either way the bound stays
credited to the survey's reference.
"""
import ast
import csv
import hashlib
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SUB = os.path.join(ROOT, "intake", "subgraph")
sys.path.insert(0, HERE)
sys.path.insert(0, SUB)
import graphs_VI_X as gr  # noqa: E402
import patterns  # noqa: E402

CHECK = os.path.join(SUB, "check_subgraph_colormat.py")
SEARCH = os.path.join(HERE, "search_VI_X")

SOURCES = {  # fetched by phase3/fetch_VI_X.sh from arxiv.org
    "we2.pdf": "fc96ecbcff54fc0217542d6019ee85b82d7c19bfdf32ae2aad9e72d63de00409",     # Wesley arXiv:2410.03625v2, CC BY 4.0
    "linp.pdf": "46bba88533af5ec9ad8bfa6c739ae7d8c3884f076388c59342471c3a39613a2e",    # Lin and Peng arXiv:1909.13533v3
    "zhaow.pdf": "ac186a0476f5635e2d9ccc0342749466ea7a174c92427481eab7bc812b6e9388",   # Zhao and Wei arXiv:2211.02338v2
}
VO_FILES = {  # Van Overberghe, github.com/Steven-VO/circulant-Ramsey at f972741 (GPL-3.0), under RamseyGraphs/
    "Wheels/W7W4n20.g6": "cac2374a19b14c95f805b18c82e54f561ef26937ffd1696f9e891f4bd766fe7c",
    "Wheels/W8W5n16.g6": "60455ea447ef0666216b8d73a3c97183f5298d962414f79d6d2f8ce3b66d2f06",
    "Wheels/W5W9n17.g6": "b53b38b62b4d7d914ce24aba0e6201bf796644ded82ef68e4153b85c5a79023e",
    "Wheels/W5W10n20.g6": "fe9bba576da644e3f914647717e986497b9ad1df208a79357d923ba91be77f72",
    "Wheels/W7W7n18.g6": "735da20577cdad91372317d7e180266e6029ced2e2f5364f56acc35b216fbdf6",
    "Wheels/W7W9n18.g6": "f045b7b944ca989134d2ad249590a530eeedf1d7d6c0d0c8809d6260a12250e8",
    "Wheels/W7W10n20.g6": "fe9bba576da644e3f914647717e986497b9ad1df208a79357d923ba91be77f72",
    "Wheels/W9W9n20.g6": "86f9ab9ffda2cf6f376048d37d5e922d8b60f753fad00d0f30a148590343868f",
    "Wheels/W5W7/W5W7n14.g6": "69941fa0dd1196e5373aa42ffa174dc2ded7bad4a9c41383fa08ecb8fa4801cf",
    "Books/B2B8n20.g6": "f3224af32ef7c64bff7a3e470c3f6d2113c2f7a28130ee2b8fac8b8f10fcf556",
    "Books/B2B9n21.g6": "37a5e63363e25c293742c3e5009c824605d38e58d32c79ae42d08c3c0785d652",
    "Books/B2B10n24.g6": "10ad8714bcc29fd4c9f0dd7897d95901e79f55624913a3dc4880de3187a65b2d",
    "Books/B3B6n18.g6": "6398afcde86907d5795fa14c4c9a76c06a01cd451d16b73fb6de059d6f30d610",
    "Books/BnBn.txt": "0aeaf208839f2964054b1db66ec0311060e1d18a809f74d9d7945f5e6ed64523",
    "Books/Bn-1Bn.txt": "43c0a485cf7e784af74348c8f39f2eaf7dd8af53000df05e175b39329f21795f",
}
MCK_FILES = {  # McKinley, github.com/gwen-mckinley/ramsey-books-wheels at a480971 (CC BY 4.0)
    "tabu/constructions/R_B3_B7_construction_19vertices.txt":
        "5cd996cbc2895e28780853b5fc679fa1148cc7507e59d87787397dc0c1b86d1e",
}
VO_URL = "github.com/Steven-VO/circulant-Ramsey at f972741 (GPL-3.0)"
MCK_URL = "github.com/gwen-mckinley/ramsey-books-wheels at a480971 (CC BY 4.0)"
WE2 = "Wesley, arXiv:2410.03625v2 (CC BY 4.0)"
LINP = "Lin and Peng, arXiv:1909.13533v3"
ZHAOW = "Zhao and Wei, arXiv:2211.02338v2"
HERE_C = "built here"
PAGE = {"VI": 30, "VII": 31, "VIII": 35, "IXa": 36, "IXb": 36, "X": 41}   # survey pages of the tables
SEARCH_C = "found here by computer search (phase3/search_VI_X)"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def need(path, pinned):
    data = open(path, "rb").read()
    if sha(data) != pinned:
        raise SystemExit(f"STOP: {path} has SHA-256 {sha(data)}, expected {pinned}")
    return data


def pdf_text(src, name):
    import pypdfium2
    need(os.path.join(src, name), SOURCES[name])
    doc = pypdfium2.PdfDocument(os.path.join(src, name))
    return "".join(doc[i].get_textpage().get_text_range() for i in range(len(doc)))


def decode_g6(s):
    data = [ord(c) - 63 for c in s.strip()]
    if data[0] == 63:
        n = (data[1] << 12) | (data[2] << 6) | data[3]
        data = data[4:]
    else:
        n = data[0]
        data = data[1:]
    bits = []
    for d in data:
        bits.extend((d >> (5 - i)) & 1 for i in range(6))
    A = gr.empty(n)
    t = 0
    for j in range(1, n):
        for i in range(j):
            if bits[t]:
                gr.add(A, i, j)
            t += 1
    return A


def vo_file(src, name):
    return need(os.path.join(src, "circulant-Ramsey", "RamseyGraphs", name), VO_FILES[name]).decode()


def vo_g6(src, name):
    """The first graph of a graph6 file of Van Overberghe's repository."""
    return decode_g6(vo_file(src, name).split()[0])


def vo_entry(src, name, r, s):
    """The graph after the line "R(Br,Bs) > N" in Books/BnBn.txt or Books/Bn-1Bn.txt (graph6 on the next line)."""
    lines = vo_file(src, name).splitlines()
    hits = [k for k, ln in enumerate(lines) if ln.startswith(f"R(B{r},B{s}) > ")]
    if len(hits) != 1:
        raise SystemExit(f"STOP: {name} has {len(hits)} entries for R(B{r},B{s})")
    return decode_g6(lines[hits[0] + 1])


def mck_matrix(src, name):
    text = need(os.path.join(src, "ramsey-books-wheels", name), MCK_FILES[name]).decode()
    rows = ast.literal_eval(text[:text.index("]]") + 2])   # the matrix; the lines after it record the search
    n = len(rows)
    if any(len(r) != n for r in rows) or any(rows[i][j] != rows[j][i] for i in range(n) for j in range(n)):
        raise SystemExit(f"STOP: {name} is not a symmetric square matrix")
    return [[int(x) for x in r] for r in rows]


def wesley_appendix(src):
    """Wesley Appendix A: the table of 2-block circulants (p.16) as {(r, s): (m, D11, D12)} and the adjacency
    matrices (pp.17-18) as {(r, s): matrix}."""
    t = pdf_text(src, "we2.pdf")
    a = t.index("bound D11 D12")
    b = t.index("For our other bounds")
    bc = {}
    for m in re.finditer(r"R\(B(\d+), B(\d+)\) ≥ (\d+)\s*\{([^}]*)\}\s*\{([^}]*)\}", t[a:b]):
        r, s, bound = int(m.group(1)), int(m.group(2)), int(m.group(3))
        d11 = [int(x) for x in m.group(4).replace("\n", " ").split(",")]
        d12 = [int(x) for x in m.group(5).replace("\n", " ").split(",")]
        bc[(r, s)] = ((bound - 1) // 2, d11, d12)
    mats = {}
    for m in re.finditer(r"• R\(B(\d+), B(\d+)\) ≥ (\d+):?\s*((?:\[[0-9, ]+\]\s*)+)", t[b:]):
        rows = [[int(x) for x in r.split(",")] for r in re.findall(r"\[([0-9, ]+)\]", m.group(4))]
        mats[(int(m.group(1)), int(m.group(2)))] = rows
    return bc, mats


# ---------- colorings ----------

def colormat(A, c):
    """The graph A in color c, its complement in the other color."""
    n = len(A)
    return ["".join("0" if i == j else (str(c) if A[i][j] else str(1 - c)) for j in range(n)) for i in range(n)]


def adj_of(rows, color):
    n = len(rows)
    return [{j for j in range(n) if j != i and rows[i][j] == str(color)} for i in range(n)]


def pattern(nm):
    k, edges = patterns.parse(nm)
    return k, edges


def book_n(nm):
    m = re.fullmatch(r"B(\d+)", nm)
    return int(m.group(1)) if m and int(m.group(1)) >= 2 else None


def contains(adj, nm):
    """Whether the graph adj contains the pattern nm (books by counting common neighbors, else by SAT)."""
    b = book_n(nm)
    if b:
        return any(len(adj[u] & adj[v]) >= b for u in range(len(adj)) for v in adj[u] if v > u)
    import sat_sub
    k, edges = pattern(nm)
    return sat_sub.find(adj, k, edges) is not None


def orient(A, G, H):
    """The color (0 or 1) to give A so that A has no G and its complement no H. Used for graphs from files, whose
    color names differ from repository to repository; stops unless exactly one color works."""
    ok = []
    for c in (0, 1):
        rows = colormat(A, c)
        if not contains(adj_of(rows, 0), G) and not contains(adj_of(rows, 1), H):
            ok.append(c)
    if len(ok) != 1 and G != H:
        raise SystemExit(f"STOP: orientation of a file graph for {G}/{H}: colors that work {ok}")
    if not ok:
        raise SystemExit(f"STOP: file graph for {G}/{H} has a copy in both orientations")
    return ok[0]


# ---------- survey kinds ----------

def survey_kind(table, G, H):
    """(kind, value or lower bound) for the cell, from the transcription."""
    for r in csv.DictReader(open(os.path.join(HERE, "cells_DS1rev18_tables_III_XIII.csv"), encoding="utf-8")):
        if (r["table"], r["G"], r["H"]) == (table, G, H):
            return r["kind"], r["value"] or r["lower"]
    raise SystemExit(f"STOP: no survey cell for {table} {G}/{H}")


def extension_args(rows, G, H, kind):
    """One-vertex-larger controls. For an exact value, the new vertex is joined in one color to
    every vertex: the other color is unchanged, so the value forces a copy in the first. For a lower bound, the new
    vertex is joined in color c to the images of the neighbors of one vertex x of the pattern under a copy of the
    pattern minus x in color c (books: a spine with one page fewer); color c then contains the pattern. Only a color
    with no copy of the pattern minus any vertex gets no extension control (the notes say so)."""
    n = len(rows)
    args, notes = [], []
    for c, nm in ((0, G), (1, H)):
        other = 1 - c
        if kind == "exact":
            args.append(f"--extend={c}:0-{n - 1}:{other}")
            continue
        adj = adj_of(rows, c)
        verts = None
        b = book_n(nm)
        if b:
            for u in range(n):
                for v in sorted(adj[u]):
                    if v > u and len(adj[u] & adj[v]) >= b - 1:
                        verts = [u, v]
                        break
                if verts:
                    break
        else:
            import sat_sub
            k, edges = pattern(nm)
            deg = [sum(1 for e in edges if x in e) for x in range(k)]
            for x in sorted(range(k), key=lambda y: deg[y]):
                keep = [y for y in range(k) if y != x]
                ren = {y: i for i, y in enumerate(keep)}
                sub = [(ren[a], ren[b2]) for a, b2 in edges if x not in (a, b2)]
                mp = sat_sub.find(adj, k - 1, sub)
                if mp is not None:
                    verts = sorted(mp[ren[y]] for a, b2 in edges for y in (a, b2) if x in (a, b2) and y != x)
                    break
        if verts:
            args.append(f"--extend={c}:{','.join(map(str, verts))}:{other}")
        else:
            notes.append(f"color {c}: no copy of {nm} minus a vertex to extend")
    return args, notes


def cid_of(table, G, H, n):
    return f"{table}_{G}_{H}_n{n}"


# ---------- routes ----------

def build_rows(src):
    out = []

    def row(table, G, H, rows, construction, source, credit=HERE_C, stored=True):
        # the survey's references for the cell are in survey_ref (make_VI_X.py); the source names the table page, the
        # items and the papers used, without bracketed references
        source = re.sub(r" ?\[[^\]]*\]", "", source)
        out.append(dict(table=table, G=G, H=H, n=len(rows), rows=rows, construction=construction, source=source,
                        file_credit=credit, stored=stored))

    def cliques(table, G, H, m, a, c, source):
        cn = G if c == 0 else H
        on = H if c == 0 else G
        row(table, G, H, colormat(gr.disjoint_cliques(m, a), c),
            f"{m}K{a} in the {cn} color (color {c}); its complement, the complete {m}-partite graph with parts of "
            f"size {a}, in the {on} color", source)

    def named(table, G, H, A, c, construction, source, credit=HERE_C, stored=True):
        row(table, G, H, colormat(A, c), construction, source, credit, stored)

    def from_file(table, G, H, A, where, credit, stored):
        c = orient(A, G, H)
        row(table, G, H, colormat(A, c), f"{where}; the graph is color {c}, its complement color {1 - c}",
            where, credit, stored)

    def found(table, G, H, n, how):
        cid = cid_of(table, G, H, n)
        rows = [ln.strip() for ln in open(os.path.join(SEARCH, "found", cid + ".colormat")) if ln.strip()]
        row(table, G, H, rows, how + f"; stored as phase3/search_VI_X/found/{cid}.colormat (log "
            f"phase3/search_VI_X/logs/{cid}.txt)", S + f" Table {table} p.{PAGE[table]}; witness found here", SEARCH_C)

    def circ(table, G, H, n, D):
        row(table, G, H, colormat(gr.circulant(n, D), 0),
            f"circulant coloring on Z_{n}, where color 0 joins i, j when j - i = +-d, d in {{{', '.join(map(str, D))}}}; "
            "found here by exhaustive search over circulant colorings (phase3/search_VI_X/circ_search.py, log "
            f"phase3/search_VI_X/logs/circ_search_{cid_of(table, G, H, n)}.txt)", S + f" Table {table} p.{PAGE[table]}; witness found here", SEARCH_C)

    S = "survey DS1 rev. 18"
    for name in ("linp.pdf", "zhaow.pdf"):   # cited below; checked so the record names the version read
        need(os.path.join(src, name), SOURCES[name])
    bip = "the complete bipartite graph has no odd cycle"

    # ----- Table VI: wheels W_n against cycles C_m -----
    named("VI", "W4", "C3", gr.circulant(8, (1, 4)), 1,
          "the Wagner graph C8(1,4) (triangle-free, independence number 3) in the C3 color (color 1); its complement "
          "(no K4 = W4) in the W4 color", S + " Table VI p.30 [GG]; R(W4,C3) = R(K4,K3)")
    for G, m, a in (("W4", 4, 3), ("W4", 5, 4), ("W4", 6, 5), ("W4", 7, 6), ("W4", 8, 7),
                    ("W6", 4, 3), ("W6", 5, 4), ("W6", 6, 5), ("W6", 7, 6), ("W6", 8, 7),
                    ("W8", 6, 5), ("W8", 7, 6), ("W8", 8, 7), ("W10", 6, 5), ("W10", 7, 6)):
        cliques("VI", G, f"C{m}", 3, a, 1, S + " Table VI p.30; item 5.18.a p.53 [ChH2], R(G,H) >= (chi(G)-1)(c(H)-1)+1 "
                "(an even wheel has chromatic number 4)")
    named("VI", "W5", "C3", gr.blowup(gr.cycle(5), 2), 1,
          "C5[2K1] (C5 with each vertex replaced by two nonadjacent twins; triangle-free) in the C3 color (color 1); "
          "its complement in the W5 color", S + " Table VI p.30 [Clan]; construction built here, not taken from the cited paper, which was not read here")
    for G, m, a in (("W5", 5, 4), ("W5", 6, 5), ("W5", 7, 6), ("W5", 8, 7), ("W7", 6, 5)):
        cliques("VI", G, f"C{m}", 2, a, 1, S + " Table VI p.30; item 5.18.a p.53 [ChH2] (an odd wheel has chromatic "
                "number 3)")
    for G, m, a in (("W6", 3, 5), ("W7", 3, 6), ("W7", 5, 6), ("W7", 7, 6), ("W8", 3, 7), ("W8", 5, 7),
                    ("W9", 3, 8), ("W9", 5, 8), ("W9", 7, 8), ("W10", 3, 9)):
        cliques("VI", G, f"C{m}", 2, a, 0, S + f" Table VI p.30; 2K{a} has no W{a + 1} or larger wheel, and {bip}")
    named("VI", "W7", "C4", gr.cycle(8), 1,
          "the cycle C8 (no C4) in the C4 color (color 1); its complement is 5-regular, so it has no vertex of degree "
          "6 and no W7", S + " Table VI p.30 [Tse1]; item 3.3.1(c) p.21, R(C4,W_(n+1)) = R(C4,K1,n) for n >= 6")
    named("VI", "W8", "C4", gr.petersen(), 1,
          "the Petersen graph (girth 5) in the C4 color (color 1); its complement is 6-regular, so it has no W8",
          S + " Table VI p.30 [Tse1]; item 3.3.1(c) p.21")
    named("VI", "W10", "C4", gr.polarity_minus_absolute(3), 1,
          "the polarity graph ER_3 of PG(2,3) minus one absolute point (no C4; 12 vertices, max degree 4) in the C4 "
          "color (color 1); its complement has min degree 7 and max degree 8, so no vertex of degree 9 and no W10",
          S + " Table VI p.30 [Tse1]; item 3.3.1(c) p.21; polarity graph [Par3] built here")

    # ----- Table VII: books B_n against cycles C_m -----
    for G, m, a in (("B2", 4, 3), ("B2", 5, 4), ("B2", 6, 5), ("B2", 7, 6), ("B2", 8, 7), ("B2", 9, 8),
                    ("B2", 10, 9), ("B2", 11, 10), ("B3", 6, 5), ("B3", 7, 6), ("B3", 8, 7), ("B3", 9, 8),
                    ("B3", 10, 9), ("B3", 11, 10), ("B4", 7, 6), ("B4", 8, 7), ("B4", 9, 8), ("B4", 10, 9),
                    ("B4", 11, 10), ("B5", 8, 7), ("B5", 9, 8), ("B5", 10, 9), ("B5", 11, 10), ("B6", 11, 10)):
        cliques("VII", G, f"C{m}", 2, a, 1, S + " Table VII p.31; 2K_(m-1) has no C_m and K_(m-1,m-1) has no B_n "
                "for n >= 2 [FRS9]")
    for G, m, a in (("B6", 6, 5), ("B7", 6, 5), ("B7", 7, 6), ("B8", 7, 6), ("B8", 8, 7), ("B9", 9, 8),
                    ("B10", 10, 9)):
        cliques("VII", G, f"C{m}", 3, a, 1, S + " Table VII p.31 [ShaXB]; 3K_(m-1) has no C_m and in K_(a,a,a) an "
                "edge has a common neighbors")
    for G, m in (("B2", 3), ("B3", 3), ("B4", 3), ("B5", 3), ("B6", 3), ("B7", 3), ("B8", 3), ("B9", 3), ("B10", 3),
                 ("B11", 3), ("B4", 5), ("B5", 5), ("B6", 5), ("B7", 5), ("B8", 5), ("B9", 5), ("B10", 5), ("B11", 5)):
        a = int(G[1:]) + 1
        cliques("VII", G, f"C{m}", 2, a, 0, S + f" Table VII p.31 [RoS1, FRS9]; 2K{a} has no B{a - 1}, and {bip}")
    for G, m, a in (("B5", 6, 5), ("B6", 7, 6), ("B7", 8, 7), ("B8", 9, 8), ("B9", 10, 9)):
        named("VII", G, f"C{m}", gr.cliques_sharing_vertex(3, a), 1,
              f"three K{a} with one common vertex ({1 + 3 * (a - 1)} vertices; longest cycle {a}) in the C{m} color "
              f"(color 1); its complement, an isolated vertex and K_({a - 1},{a - 1},{a - 1}), in the {G} color",
              S + f" Table VII p.31 [ShaXB, ShaXBP]; construction from {LINP} p.7")
    for G, m, a in (("B4", 6, 3), ("B5", 7, 4), ("B6", 8, 5), ("B6", 9, 5), ("B7", 9, 6)):
        named("VII", G, f"C{m}", gr.tripartite_plus_two(a), 0,
              f"K_({a},{a},{a}) with parts U1, U2, U3, a vertex s joined to U1 and a vertex t joined to U3 "
              f"({3 * a + 2} vertices) in the {G} color (color 0); its complement in the C{m} color",
              S + f" Table VII p.31 [ShaXB, ShaXBP]; construction from {LINP} p.8")

    # ----- Table VIII: wheels against wheels -----
    named("VIII", "W3", "W3", gr.cycle(5), 0, "C5 in color 0 and its complement C5 in color 1 (no triangle = W3)",
          S + " Table VIII p.35; R(3,3) = 6")
    named("VIII", "W3", "W4", gr.circulant(8, (1, 4)), 0,
          "the Wagner graph C8(1,4) (triangle-free) in the W3 color (color 0); its complement (no K4 = W4) in the W4 "
          "color", S + " Table VIII p.35 [GG]; R(K3,K4) = 9")
    named("VIII", "W3", "W5", gr.blowup(gr.cycle(5), 2), 0,
          "C5[2K1] (triangle-free) in the W3 color (color 0); its complement in the W5 color",
          S + " Table VIII p.35 [Clan]; construction built here, not taken from the cited paper, which was not read here")
    for H, a in (("W6", 5), ("W7", 6), ("W8", 7), ("W9", 8), ("W10", 9)):
        cliques("VIII", "W3", H, 2, a, 1, S + f" Table VIII p.35 [BuE3]; K_({a},{a}) has no triangle")
    named("VIII", "W4", "W4", gr.paley(17), 0, "the Paley graph P17 (no K4 = W4, self-complementary) in color 0, its "
          "complement in color 1", S + " Table VIII p.35 [GG]; R(4,4) = 18")
    for G, H, a, c in (("W4", "W8", 7, 1), ("W4", "W9", 8, 1), ("W6", "W7", 6, 1), ("W6", "W8", 7, 1),
                       ("W6", "W9", 8, 1), ("W7", "W8", 6, 0), ("W8", "W8", 7, 0), ("W8", "W9", 8, 1),
                       ("W10", "W10", 9, 0)):
        cliques("VIII", G, H, 3, a, c, S + " Table VIII p.35 [LidP] and item 5.2.b; an even wheel has chromatic "
                "number 4, so K_(a,a,a) has none")
    for G, H, name in (("W4", "W7", "Wheels/W7W4n20.g6"), ("W5", "W8", "Wheels/W8W5n16.g6"),
                       ("W5", "W9", "Wheels/W5W9n17.g6"), ("W5", "W10", "Wheels/W5W10n20.g6"),
                       ("W7", "W7", "Wheels/W7W7n18.g6"), ("W7", "W9", "Wheels/W7W9n18.g6"),
                       ("W7", "W10", "Wheels/W7W10n20.g6"), ("W9", "W9", "Wheels/W9W9n20.g6"),
                       ("W5", "W7", "Wheels/W5W7/W5W7n14.g6")):
        from_file("VIII", G, H, vo_g6(src, name), f"Van Overberghe's file RamseyGraphs/{name} (first graph), "
                  f"{VO_URL}", f"Van Overberghe, {VO_URL}", stored=True)

    # ----- Table IXa: books against books -----
    named("IXa", "B1", "B1", gr.cycle(5), 0, "C5 in color 0 and its complement C5 in color 1 (no triangle = B1)",
          S + " Table IXa p.36; R(3,3) = 6")
    for n in range(2, 12):
        cliques("IXa", "B1", f"B{n}", 2, n + 1, 1, S + f" Table IXa p.36 [RoS1]; K_({n + 1},{n + 1}) has no "
                "triangle")
    srg_rows = (("B2", "B2", gr.paley(3, 2), 0, "the Paley graph P9 = srg(9,4,1,2)", " Table IXa p.36; item 5.3.g"),
                ("B3", "B3", gr.paley(13), 0, "the Paley graph P13 = srg(13,6,2,3)", " Table IXa p.36; item 5.3.g"),
                ("B4", "B4", gr.paley(17), 0, "the Paley graph P17 = srg(17,8,3,4)", " Table IXa p.36; item 5.3.g"),
                ("B6", "B6", gr.paley(5, 2), 0, "the Paley graph P25 = srg(25,12,5,6)", " Table IXa p.36; item 5.3.g"),
                ("B7", "B7", gr.paley(29), 0, "the Paley graph P29 = srg(29,14,6,7)", " Table IXa p.36; item 5.3.g"),
                ("B9", "B9", gr.paley(37), 0, "the Paley graph P37 = srg(37,18,8,9)", " Table IXa p.36; item 5.3.g"),
                ("B10", "B10", gr.paley(41), 0, "the Paley graph P41 = srg(41,20,9,10)", " Table IXa p.36; item 5.3.g"),
                ("B2", "B5", gr.kneser(6, 2), 0, "the Kneser graph K(6,2) = complement of T(6) = srg(15,6,1,3)",
                 " Table IXa p.36 [RoS1]; item 5.3.l p.37"),
                ("B2", "B11", gr.complement(gr.quadric_graph(3, "-")), 1,
                 "the Schlafli graph srg(27,16,10,8) (complement of the collinearity graph of GQ(2,4), the elliptic "
                 "quadric of PG(5,2))", " Table IXa p.36 [FRS8]; item 5.3.l p.37"),
                ("B3", "B5", gr.rook(4), 0, "the rook graph K4 x K4 = srg(16,6,2,2)",
                 " Table IXa p.36 [RoS1]; item 5.3.l p.37"),
                ("B4", "B6", gr.kneser(7, 2), 0, "the Kneser graph K(7,2) = srg(21,10,3,6)",
                 " Table IXa p.36 [RoS1]; item 5.3.l p.37"),
                ("B7", "B10", gr.skew_lines_pg3_2(), 0,
                 "the lines of PG(3,2), adjacent when skew (complement of the Grassmann graph J_2(4,2)) = srg(35,16,6,8)",
                 " Table IXa p.36; items 5.3.l and 5.3.k p.37"),
                ("B7", "B11", gr.latin_square_graph_cyclic(6), 0,
                 "the Latin square graph L3(6) of the Cayley table of Z6 = srg(36,15,6,6) (the choice of this srg is "
                 "made here; item 5.3.l names only the parameters)", " Table IXa p.36; items 5.3.l and 5.3.k p.37"))
    for G, H, A, c, desc, ref in srg_rows:
        p = gr.srg_params(A)
        cn = G if c == 0 else H
        named("IXa", G, H, A, c, f"{desc} in the {cn} color (color {c}); its complement srg{p and gr.srg_params(gr.complement(A))}"
              f" in the other color", S + ref)
    bc, mats = wesley_appendix(src)
    for G, H in (("B5", "B7"), ("B6", "B8"), ("B7", "B9"), ("B8", "B8"), ("B8", "B10"), ("B9", "B10"),
                 ("B9", "B11"), ("B10", "B11")):
        r, s = int(G[1:]), int(H[1:])
        m, d11, d12 = bc[(r, s)]
        named("IXa", G, H, gr.wesley_block_circulant(m, d11, d12), 0,
              f"2-block circulant on 2 x Z_{m} with D11 = {{{', '.join(map(str, d11))}}}, D12 = "
              f"{{{', '.join(map(str, d12))}}}, D22 = Z_{m} minus 0 and D11, in color 0; its complement in color 1",
              S + f" Table IXa p.36; {WE2} Appendix A p.16")
    F9 = gr.gf(3, 2)
    Q = gr.squares(F9)
    N = set(F9[0]) - Q - {F9[3]}
    named("IXa", "B4", "B5", gr.two_block_cayley(F9, Q, Q, N), 0,
          "Wesley's 2-block Cayley graph Gamma_F9(Q, Q, N) (Q the nonzero squares, N the nonsquares of GF(9)) in the "
          "B4 color (color 0); its complement in the B5 color", S + f" Table IXa p.36 [We1]; {WE2} Theorem 2, proof p.8")
    for G, H in (("B2", "B8"), ("B2", "B9"), ("B2", "B10")):
        r, s = int(G[1:]), int(H[1:])
        from_file("IXa", G, H, mats[(r, s)], f"the adjacency matrix printed in {WE2} Appendix A pp.17-18 for "
                  f"R(B{r}, B{s})", WE2, stored=True)
    from_file("IXa", "B3", "B6", vo_g6(src, "Books/B3B6n18.g6"),
              f"Van Overberghe's file RamseyGraphs/Books/B3B6n18.g6, {VO_URL}", f"Van Overberghe, {VO_URL}", True)
    from_file("IXa", "B3", "B7", mck_matrix(src, "tabu/constructions/R_B3_B7_construction_19vertices.txt"),
              f"McKinley's file tabu/constructions/R_B3_B7_construction_19vertices.txt, {MCK_URL}",
              f"McKinley, {MCK_URL}", True)
    from_file("IXa", "B5", "B5", vo_entry(src, "Books/BnBn.txt", 5, 5),
              f"Van Overberghe's file RamseyGraphs/Books/BnBn.txt, entry R(B5,B5) > 20, {VO_URL}",
              f"Van Overberghe, {VO_URL}", True)
    for G, H in (("B5", "B6"), ("B6", "B7"), ("B7", "B8"), ("B8", "B9")):
        r, s = int(G[1:]), int(H[1:])
        A = vo_entry(src, "Books/Bn-1Bn.txt", r, s)
        from_file("IXa", G, H, A, f"Van Overberghe's file RamseyGraphs/Books/Bn-1Bn.txt, entry R(B{r},B{s}) > "
                  f"{len(A)}, {VO_URL}", f"Van Overberghe, {VO_URL}", True)

    # ----- Table IXb: srg (v,k,lambda,mu) gives R(B_(lambda+1), B_(v-2k+mu-1)) >= v+1 (item 5.3.l) -----
    for G, H, A, desc in (("B14", "B17", gr.symplectic_graph(3), "the symplectic graph Sp(6,2) = srg(63,30,13,15)"),
                          ("B22", "B37", gr.quadric_graph(4, "-"),
                           "the collinearity graph of the elliptic quadric O^-(8,2) = srg(119,54,21,27)"),
                          ("B29", "B38", gr.complement(gr.quadric_graph(4, "+")),
                           "the complement of the collinearity graph of the hyperbolic quadric O^+(8,2) = "
                           "srg(135,64,28,32)"),
                          ("B62", "B65", gr.symplectic_graph(4), "the symplectic graph Sp(8,2) = srg(255,126,61,63)")):
        named("IXb", G, H, A, 0, f"{desc} in the {G} color (color 0); its complement in the {H} color",
              S + " Table IXb p.36 [NiRo3]; item 5.3.l p.37")

    # ----- the entries with neither a construction nor a file (searches approved 8 Dec 2026) -----
    for G, H, n, D in (("W4", "W5", 16, (2, 3, 5, 6)), ("W5", "W5", 14, (1, 3, 4)), ("W5", "W6", 16, (3, 4, 5, 8)),
                       ("W6", "W6", 16, (2, 3, 5, 6))):
        circ("VIII", G, H, n, D)
    sat = "found here by the SAT search phase3/search_VI_X/sat_search.py"
    for table, G, H, n, opts in (("VI", "W5", "C4", 8, ""), ("VI", "W9", "C4", 11, "--lazy-wheels"),
                                 ("VI", "W9", "C6", 12, "--lazy-wheels"), ("VII", "B3", "C4", 8, ""),
                                 ("VII", "B3", "C5", 9, ""), ("VII", "B4", "C4", 10, ""), ("VII", "B5", "C4", 11, ""),
                                 ("VII", "B6", "C4", 12, ""), ("VII", "B7", "C4", 15, ""), ("VII", "B8", "C4", 16, ""),
                                 ("VII", "B9", "C4", 17, ""), ("VII", "B10", "C4", 18, ""),
                                 ("VII", "B11", "C4", 19, ""), ("VII", "B8", "C6", 16, ""), ("VII", "B9", "C6", 17, ""),
                                 ("VII", "B10", "C6", 18, ""), ("VIII", "W4", "W6", 18, "--lazy-wheels --blocks=9"),
                                 ("IXa", "B2", "B3", 10, ""), ("IXa", "B2", "B4", 12, ""), ("IXa", "B2", "B6", 16, ""),
                                 ("IXa", "B2", "B7", 17, ""), ("IXa", "B3", "B4", 14, ""),
                                 ("IXa", "B4", "B9", 26, "--blocks=2"), ("IXa", "B5", "B9", 27, "--blocks=3")):
        found(table, G, H, n, sat + (f" with {opts}" if opts else ""))

    # ----- Table X: fans against fans -----
    named("X", "F1", "F1", gr.cycle(5), 0, "C5 in color 0 and its complement C5 in color 1 (no triangle = F1)",
          S + " Table X p.41; R(3,3) = 6")
    for G, H, a, src_ref in (("F1", "F2", 4, "[LiR2]"), ("F1", "F3", 6, "[LiR2]"), ("F1", "F4", 8, "[LiR2]"),
                             ("F2", "F2", 4, "[Bu4]"), ("F2", "F3", 6, "[LinLi1]"), ("F2", "F4", 8, "[LinLi1]")):
        cliques("X", G, H, 2, a, 1, S + f" Table X p.41 {src_ref}; K_({a},{a}) has no triangle, so no F1 or F2, and "
                f"2K{a} has no F_n with 2n + 1 > {a}")
    named("X", "F3", "F3", gr.zhao_wei_f(3), 0,
          "Zhao and Wei's construction with n = 3 (13 vertices). From C5 (red) and its complement (blue) on K5, vertex "
          "0 kept, vertices 1 and 4 replaced by red K3, vertices 2 and 3 by blue K3, edges between parts colored as "
          "in K5; red is color 0", S + f" Table X p.41 [ZhaoW]; {ZHAOW} p.6 Prop. 3.3")
    return out


def main():
    src, out = sys.argv[1], sys.argv[2]
    only = [x for a in sys.argv[3:] if a.startswith("--only=") for x in a.split("=", 1)[1].split(";")]
    part = [a for a in sys.argv[3:] if a.startswith("--part=")]
    pi, pk = map(int, part[0].split("=")[1].split("/")) if part else (0, 1)
    check = "--no-check" not in sys.argv
    os.makedirs(os.path.join(out, "witnesses"), exist_ok=True)
    res = []
    for t, r in enumerate(build_rows(src)):
        cid = cid_of(r["table"], r["G"], r["H"], r["n"])
        if only and cid not in only:
            continue
        if t % pk != pi:
            continue
        kind, value = survey_kind(r["table"], r["G"], r["H"])
        if int(value) != r["n"] + 1:
            raise SystemExit(f"STOP: {cid}: survey value or lower bound {value} is not n + 1")
        path = os.path.join(out, "witnesses", cid + ".colormat")
        with open(path, "w") as f:
            f.write("\n".join(r["rows"]) + "\n")
        ext, notes = extension_args(r["rows"], r["G"], r["H"], kind)
        st = ""
        if check:
            p = subprocess.run([sys.executable, CHECK, path, f"{r['G']}/{r['H']}", os.path.join(out, "checks", cid),
                                "--tables-VI-X"] + ext, capture_output=True, text=True)
            st = "PASS" if p.returncode == 0 else "FAIL"
        print(cid, st, flush=True)
        res.append([cid, r["table"], r["G"], r["H"], r["n"], r["construction"], r["source"], r["file_credit"],
                    r["stored"], hashlib.sha256(open(path, "rb").read()).hexdigest(), st, kind, "; ".join(notes)])
    with open(os.path.join(out, f"VI_X_build{'_part%dof%d' % (pi, pk) if part else ''}.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "table", "G", "H", "n", "construction", "source", "file_credit", "stored", "sha256",
                    "check", "survey_kind", "extension_notes"])
        w.writerows(res)


if __name__ == "__main__":
    main()
