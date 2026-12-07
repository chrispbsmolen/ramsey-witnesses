"""Build the Table Va witnesses (paths and cycles) of phase 3 and check each one.

usage: python3 phase3/build_V.py phase3/cells_V.csv OUTDIR

For each Table Va row of phase3/cells_V.csv (survey DS1 rev. 18, Table Va: R(G, H) for G, H paths or cycles), build
the coloring of K_N, N = survey value - 1, in the form the paper for that case prints, and check it with
intake/subgraph/check_subgraph_colormat.py (color 0 must have no G, color 1 no H).

Construction forms, as the cited papers print them:
  TWO_CLIQUES  K_a and K_b (disjoint) in color X, every edge between them in color Y, so color Y is
               K_{a,b}: color X has components on a and b vertices, color Y is bipartite and its longest
               path or cycle alternates through the smaller side. b = 0 is K_a in color X alone.
  C5           C5 in one color and its complement (also C5) in the other.

Which form each row gets is decided by paper_form() below, from the case analysis of the paper cited for that kind of
pair: Gerencser and Gyarfas for two paths, FLPS Theorems 1 to 4 for a path and a cycle, Faudree and Schelp (FS1)
Corollaries 1, 3 and 4 and Chartrand and Schuster (ChaS) Theorem 2 for two cycles (registration: use the paper's
construction where one exists).
"""
import csv
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = os.path.join(ROOT, "intake", "subgraph", "check_subgraph_colormat.py")
sys.path.insert(0, os.path.join(ROOT, "intake", "subgraph"))


def two_cliques(a, b, x, y):
    """K_a and K_b, disjoint, in color x; every edge between them in color y (so color y is K_{a,b}).
    This is the form the papers print: FLPS (Discrete Math. 10 (1974)) p.273 "The graph K_{r-1} u K_{r-1}
    contains no P_r and its complement contains no C_s", p.274 "K_{r-1} u K_{(s/2)-1}", p.275
    "K_{s-1} u K_{s-1} and K_{r-1} u K_{[s/2]-1}"; FS1 (Discrete Math. 8 (1974)) p.328 "K_{2m-1} u K_{r-1}"."""
    n = a + b
    M = [[y] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if (i < a) == (j < a):
                M[i][j] = x
    return M


def c5():
    return [[0 if (j - i) % 5 in (1, 4) else 1 for j in range(5)] for i in range(5)]


def paper_form(G, H):
    """paper_forms(G, H)[0] is the form built. Where both patterns have the same order, the papers' case with the
    second pattern first is used (the cliques then carry color 1)."""
    if int(G[1:]) == int(H[1:]) and (G, H) not in (("C3", "C3"), ("C4", "C4")):
        return [(a, b, 1 - X, ref, note) for a, b, X, ref, note in paper_forms(H, G)]
    return paper_forms(G, H)


def paper_forms(G, H):
    """The printed construction for R(G, H), G and H paths or cycles: (a, b, X, ref, note) with K_a u K_b in color X
    (0 avoids G, 1 avoids H), or ("C5", ...). The cases are taken here with the longer pattern first (Chartrand and
    Schuster write c(4, n) with C4 first; the coloring is the same); the other order is the same coloring with the
    colors swapped. Where both patterns have the same order, both orders apply and the
    one listed first is used. In FLPS Theorem 4 both graphs are printed; where they have the same order (a tie in the
    maximum) the complement's graph K_(s-1) u K_(s-1) is listed first."""
    tg, g, th, h = G[0], int(G[1:]), H[0], int(H[1:])

    def flip(f):
        return [(a, b, 1 - X, ref, note) for a, b, X, ref, note in f]
    if (tg, th) == ("P", "P"):
        if g < h:
            return flip(paper_forms(H, G))
        return [(g - 1, h // 2 - 1, 0, "GeGy", "")]
    if (tg, th) == ("P", "C"):
        if g < h:
            return flip(paper_forms(H, G))
        if h % 2:
            return [(g - 1, g - 1, 0, "FLPS1", "FLPS treat (r, s) = (3, 3) by their Proposition 2 and print no graph for it; "
                     "this is the coloring of their general sentence" if (g, h) == (3, 3) else "")]
        return [(g - 1, h // 2 - 1, 0, "FLPS2", "")]
    if (tg, th) == ("C", "P"):
        if g < h:
            return flip(paper_forms(H, G))
        if g % 2 == 0:
            return [(g - 1, h // 2 - 1, 0, "FLPS3", "")]
        A, B = g - 1 + h // 2 - 1, 2 * (h - 1)
        out = []
        if B >= A:
            out.append((h - 1, h - 1, 1, "FLPS4", ""))
        if A >= B:
            out.append((g - 1, h // 2 - 1, 0, "FLPS4", ""))
        return out
    if g < h:
        return flip(paper_forms(H, G))
    L, S = g, h
    if (L, S) in ((3, 3), (4, 4)):
        return [("C5", None, None, "C5", "")]
    if S % 2:
        return [(L - 1, L - 1, 0, "FS1c1", "")]
    if S == 4:
        if L == 5:
            return [(3, 3, 1, "FS1c4b", "the sentence is printed for r >= 3 and is used here at r = 2 (2r = 4); "
                     "ChaS Theorem 2 gives c(4, 5) = 7 but treats it separately, without printing a graph")]
        note = "" if L >= 7 else ("ChaS print this form for n >= 6 (c(4, n + 1) >= n + 2); it is used here at n = 5, "
                                  "where they say c(4, 6) = 7 was verified first")
        return [(L - 1, 1, 0, "ChaS", note)]
    if L % 2 == 0:
        return [(L - 1, S // 2 - 1, 0, "FS1c3", "")]
    r = S // 2
    if L >= 3 * r:
        return [(L - 1, r - 1, 0, "FS1c4a", "")]
    return [(S - 1, S - 1, 1, "FS1c4b", "")]


def form_matrix(f):
    a, b, X, ref, note = f
    if a == "C5":
        return "C5", c5()
    return f"TWO_CLIQUES K{a} u K{b} in color {X}", two_cliques(a, b, X, 1 - X)


def extension(kind, G, H):
    """One-vertex-larger controls (registration), each a case where theory says a copy must appear:
    (1) join a new vertex in color x to the whole clique K_a of color x: color x then has K_(a+1), which contains the
    pattern of color x when that pattern has a+1 vertices (for the C5 coloring, join it in color 0 to vertices 0, 1, 2,
    which makes a triangle and a C4 in color 0); (2) and (3) see below."""
    import patterns as P
    n = None
    if kind == "C5":
        out, n = ["--extend=0:0-2:1"], 5
    else:
        m = re.match(r"TWO_CLIQUES K(\d+) u K(\d+) in color (\d)", kind)
        a, b, x = int(m.group(1)), int(m.group(2)), int(m.group(3))
        k = P.parse([G, H][x])[0]
        out, n = ([f"--extend={x}:0-{a - 1}:{1 - x}"] if a + 1 == k else []), a + b
    # Every Table Va cell is an exact value R(G, H) = n + 1. A new vertex joined to all n vertices in one color leaves the
    # other color unchanged, so by the value itself the first color must then contain its pattern.
    out += [f"--extend=0:0-{n - 1}:1", f"--extend=1:0-{n - 1}:0"]
    return out


def main():
    inv, out = sys.argv[1], sys.argv[2]
    os.makedirs(os.path.join(out, "witnesses"), exist_ok=True)
    rows = [r for r in csv.DictReader(open(inv)) if r["table"] == "Va"]
    part = [a for a in sys.argv[3:] if a.startswith("--part=")]
    tag = ""
    if part:
        pi, pk = map(int, part[0].split("=")[1].split("/"))
        rows = [r for i, r in enumerate(rows) if i % pk == pi]
        tag = f"_part{pi}of{pk}"
    results = []
    for r in rows:
        G, H, lower, wn = r["G"], r["H"], int(r["survey_value"]), int(r["witness_n"])
        pf = paper_form(G, H)[0]
        kind, M = form_matrix(pf)
        cid = f"Va_{G}_{H}_n{wn}"
        n = len(M)
        if n != wn or n != lower - 1:
            results.append((cid, G, H, lower, wn, kind, f"NOT BUILT: built {n} vertices, need {lower - 1}", pf[3], pf[4]))
            continue
        path = os.path.join(out, "witnesses", cid + ".colormat")
        with open(path, "w") as f:
            for i in range(n):
                f.write("".join("0" if i == j else str(M[i][j]) for j in range(n)) + "\n")
        ext = extension(kind, G, H)
        p = subprocess.run([sys.executable, CHECK, path, f"{G}/{H}", os.path.join(out, "checks", cid)] + ext,
                           capture_output=True, text=True)
        status = "PASS" if p.returncode == 0 else "FAIL"
        results.append((cid, G, H, lower, wn, kind, status, pf[3], pf[4]))
        print(cid, kind, status, flush=True)
    with open(os.path.join(out, f"Va_build{tag}.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "G", "H", "survey_lower", "n", "construction", "check", "paper", "paper_note"])
        w.writerows(results)
    bad = [x for x in results if x[6] != "PASS"]
    print(f"Va: {len(results)} rows, {len(results) - len(bad)} PASS, {len(bad)} not PASS")
    for x in bad:
        print("  ", x)


if __name__ == "__main__":
    main()
