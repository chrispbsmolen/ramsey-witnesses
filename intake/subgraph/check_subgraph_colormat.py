"""Check a phase 3 witness: color c of the coloring contains no copy of pattern c.

usage: python3 intake/subgraph/check_subgraph_colormat.py FILE PATTERN0/PATTERN1/... OUTDIR [--extend=C:A-B:D]
       [--tables-VI-X | --tables-XII-XIII]

FILE: n lines of n digits (gzip allowed), digit = color of edge ij, colors numbered from 0 in the
order of the patterns; the diagonal is ignored (same format as intake/check_colormat.py).
Patterns are survey names (intake/subgraph/patterns.py), separated by '/', e.g.  C4/K1,6  or  K4-e/K4-e/K4-e.

For every color two independent exact checkers run on the whole color graph (no symmetry reduction):
  pattern not complete: (a) subg.c, backtracking in C, its own reader of the color matrix;
                        (b) subg_vf2.py, networkx VF2, its own reader.
  pattern Kk:           the repository's clique checkers clique.c and gen0.c, as for the classical
                        cells (registration/REGISTRATION_phase3.md, Amendment 2: in a color whose
                        forbidden graph is complete, these two replace subg.c and VF2).
  pattern Kk - e, k >= 4: the same two programs through common neighborhoods (run_kme_pair).
  pattern Ks,t (stars K1,t included; C4 = K2,2, by either name, keeps subg.c and VF2): kst.c in C and kst_count.py in Python, each
                        with its own reader: some s vertices with at least t common neighbors
                        (registration, Amendment 3).
  with --tables-VI-X (registration, Amendment 4): a book B_n, n >= 2, recognized by its edges (B2 = K4 - e
                        included): book.c in C and book_count.py in Python, each with its own reader: an
                        edge with at least n common neighbors. Any other pattern that is not complete:
                        subg.c and sat_sub.py (a SAT encoding solved by CaDiCaL) in place of VF2.
  with --tables-XII-XIII (registration, Amendment 5), cycles by subg.c and sat_sub.py in place of VF2; an odd cycle
                        C_m (m >= 5) in a color that both bipartite.c and bipartite.py find bipartite has no copy,
                        and those two tests are the two checkers for that color.
Both must report "none". Controls: in every color whose pattern has at most n vertices, a copy of
the pattern planted on random vertices must be found by both (a pattern with more than n vertices
cannot be planted, and cannot occur, in a coloring of K_n). Every result is appended to OUTDIR/checks.jsonl.

--extend=C:A-B:D  (or C:V1,V2,...:D, a list of vertices) the one-vertex-larger control of the registration: a new vertex n is joined in color C to
vertices A..B (inclusive) and in color D to every other vertex. The caller chooses A..B so that theory says
color C must then contain pattern C (for example, joining the new vertex in color C to a whole K_(m-1) of
color C makes a K_m, which contains every graph on m vertices). Both checkers must find a copy in color C.
"""
import gzip
import hashlib
import json
import os
import random
import re
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import patterns  # noqa: E402


def record(log, **kw):
    kw["logged_at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    log.write(json.dumps(kw, sort_keys=True) + "\n")
    log.flush()
    print(json.dumps(kw, sort_keys=True), flush=True)


def load(path):
    b = open(path, "rb").read()
    return gzip.decompress(b) if path.endswith(".gz") else b


def rows_of(data):
    rows = []
    for line in data.decode("ascii").splitlines():
        r = "".join(ch for ch in line if not ch.isspace())
        if r:
            rows.append(list(r))
    return rows


ROOT = os.path.dirname(os.path.dirname(HERE))
CLIQUE_SRC = {"clique": os.path.join(ROOT, "clique.c"),
              "gen0": os.path.join(ROOT, "phase2", "scripts_as_run", "build_round2", "checker", "gen0.c")}


def build_clique_tools(bindir):
    os.makedirs(bindir, exist_ok=True)
    for name, src in CLIQUE_SRC.items():
        subprocess.run(["cc", "-O2", "-o", os.path.join(bindir, name), src], check=True)


def run_clique_pair(bindir, rows, color, k):
    n = len(rows)
    body = "%d\n" % n + "".join(
        "".join("1" if i != j and int(rows[i][j]) == color else "0" for j in range(n)) + "\n" for i in range(n))
    out = {}
    for tool in ("clique", "gen0"):
        t0 = time.time()
        r = subprocess.run([os.path.join(bindir, tool), str(k)], input=body, capture_output=True, text=True)
        ans = r.stdout.strip()
        word = "none" if ans.startswith("NONE") else ("found" if ans.startswith("FOUND") else "error:" + ans[:60])
        out[tool] = (word, [ans], round(time.time() - t0, 3))
    return out


def run_kme_pair(bindir, rows, color, k):
    """K_k - e (k >= 3) by the two clique checkers. A graph contains K_k - e exactly when two vertices u, v
    have a K_(k-2) in their common neighborhood (u and v may be adjacent or not; K_k contains K_k - e). Each
    checker is asked, for every pair u < v with at least k - 2 common neighbors, whether that common
    neighborhood has a clique of k - 2 vertices."""
    n = len(rows)
    nb = [{j for j in range(n) if j != i and int(rows[i][j]) == color} for i in range(n)]
    out = {}
    for tool in ("clique", "gen0"):
        t0 = time.time()
        word, detail, asked = "none", [], 0
        for u in range(n):
            for v in range(u + 1, n):
                common = sorted(nb[u] & nb[v])
                if len(common) < k - 2:
                    continue
                asked += 1
                body = "%d\n" % len(common) + "".join(
                    "".join("1" if a != b and int(rows[a][b]) == color else "0" for b in common) + "\n" for a in common)
                r = subprocess.run([os.path.join(bindir, tool), str(k - 2)], input=body, capture_output=True, text=True)
                ans = r.stdout.strip()
                if ans.startswith("FOUND"):
                    word, detail = "found", [f"pair {u} {v}, common neighborhood {common}", ans]
                    break
                if not ans.startswith("NONE"):
                    word, detail = "error:" + ans[:60], []
                    break
            if word != "none":
                break
        out[tool] = (word, detail or [f"{asked} common neighborhoods asked, none has K{k - 2}"], round(time.time() - t0, 3))
    return out


def checker_ids():
    """SHA-256 of every checker source and of the subg binary used, and the Python and networkx versions, so each
    record says exactly which tested programs produced it."""
    def h(path):
        return hashlib.sha256(open(path, "rb").read()).hexdigest() if os.path.exists(path) else None
    import networkx
    ids = {name: h(os.path.join(HERE, name)) for name in ("check_subgraph_colormat.py", "subg.c", "subg_vf2.py", "patterns.py",
                                                      "kst.c", "kst_count.py", "book.c", "book_count.py", "sat_sub.py",
                                                      "bipartite.c", "bipartite.py")}
    ids["subg binary"] = h(os.path.join(HERE, "subg"))
    ids["kst binary"] = h(os.path.join(HERE, "kst"))
    ids["book binary"] = h(os.path.join(HERE, "book"))
    ids["bipartite binary"] = h(os.path.join(HERE, "bipartite"))
    try:
        import pysat
        ids["python-sat"] = pysat.__version__
    except ImportError:
        ids["python-sat"] = "not installed"
    for name, src in CLIQUE_SRC.items():
        ids[name + ".c"] = h(src)
    ids["python"] = sys.version.split()[0]
    ids["networkx"] = networkx.__version__
    return ids


def is_complete(nm):
    """True when the pattern is a complete graph, whatever its name (C3 is K3)."""
    k, edges = patterns.parse(nm)
    return len(edges) == k * (k - 1) // 2


def is_complete_minus_edge(nm):
    """True when the pattern is K_k minus one edge with k >= 4, whatever its name. K3 - e is the path P3,
    which stays with subg.c and VF2, as in Table Va."""
    k, edges = patterns.parse(nm)
    return k >= 4 and len(edges) == k * (k - 1) // 2 - 1


def complete_bipartite_sides(nm):
    """(s, t) with s <= t when the pattern is named Ks,t (stars K1,t included) and is not complete; else None.
    C4 = K2,2 stays with subg.c and VF2 (Amendment 3), whether it is named C4 or K2,2."""
    m = re.fullmatch(r"K(\d+),(\d+)", nm.replace(" ", ""))
    if not m or is_complete(nm):
        return None
    a, b = int(m.group(1)), int(m.group(2))
    if (a, b) == (2, 2):
        return None
    return min(a, b), max(a, b)


def run_kst_pair(rows, color, s, t):
    """K_s,t by two independent counts of common neighborhoods (registration, Amendment 3): kst.c in C and
    kst_count.py in Python, each with its own reader of the color matrix. A graph contains K_s,t exactly when some
    s vertices have at least t common neighbors."""
    tmp = tempfile.mkdtemp()
    mfile = os.path.join(tmp, "m.txt")
    with open(mfile, "w") as f:
        f.write("\n".join("".join(r) for r in rows) + "\n")
    out = {}
    for tool, cmd in (("kst.c", [os.path.join(HERE, "kst"), mfile, str(color), str(s), str(t)]),
                      ("kst_count.py", [sys.executable, os.path.join(HERE, "kst_count.py"), mfile, str(color), str(s), str(t)])):
        t0 = time.time()
        r = subprocess.run(cmd, capture_output=True, text=True)
        ans = r.stdout.strip()
        if r.returncode != 0:
            raise SystemExit(tool + " failed: " + r.stderr)
        word = "none" if ans == "NONE" else ("found" if ans.startswith("FOUND") else "error:" + ans[:60])
        out[tool] = (word, [ans], round(time.time() - t0, 3))
    return out


def book_pages(nm):
    """n when the pattern is a book B_n = K2 + nK1 with n >= 2, recognized by its edges (B2 = K4 - e included); else
    None. B1 = K3 is complete and stays with clique.c and gen0."""
    k, edges = patterns.parse(nm)
    n = k - 2
    if n < 2 or len(edges) != 2 * n + 1:
        return None
    es = {frozenset(e) for e in edges}
    for u in range(k):
        for v in range(u + 1, k):
            if frozenset((u, v)) in es and all(frozenset((u, w)) in es and frozenset((v, w)) in es
                                                 for w in range(k) if w not in (u, v)):
                return n
    return None


def run_book_pair(rows, color, n):
    """B_n by two independent counts (registration, Amendment 4): book.c in C and book_count.py in Python, each with its
    own reader of the color matrix. A graph contains B_n exactly when one of its edges has n common neighbors."""
    tmp = tempfile.mkdtemp()
    mfile = os.path.join(tmp, "m.txt")
    with open(mfile, "w") as f:
        f.write("\n".join("".join(r) for r in rows) + "\n")
    out = {}
    for tool, cmd in (("book.c", [os.path.join(HERE, "book"), mfile, str(color), str(n)]),
                      ("book_count.py", [sys.executable, os.path.join(HERE, "book_count.py"), mfile, str(color), str(n)])):
        t0 = time.time()
        r = subprocess.run(cmd, capture_output=True, text=True)
        ans = r.stdout.strip()
        if r.returncode != 0:
            raise SystemExit(tool + " failed: " + r.stderr)
        word = "none" if ans == "NONE" else ("found" if ans.startswith("FOUND") else "error:" + ans[:60])
        out[tool] = (word, [ans], round(time.time() - t0, 3))
    return out


def uses_clique_tools(nm):
    return is_complete(nm) or is_complete_minus_edge(nm)


def run_pattern(bindir, rows, color, nm, pfile, path):
    """The two checkers for one color: clique.c and gen0 for K_k or K_k - e (registration, Amendment 2 and
    the clique-check rule), subg.c and VF2 otherwise."""
    k = patterns.parse(nm)[0]
    if is_complete(nm):
        return run_clique_pair(bindir, rows, color, k)
    b = book_pages(nm) if SECOND == "sat_sub.py" else None
    if b:
        return run_book_pair(rows, color, b)
    if is_complete_minus_edge(nm):
        return run_kme_pair(bindir, rows, color, k)
    st = complete_bipartite_sides(nm)
    if st:
        return run_kst_pair(rows, color, *st)
    if TABLES_XII_XIII and odd_cycle_length(nm):
        res = run_bipartite_pair(path, color)
        if res is not None:
            return res
    return run_both(pfile, path, color)


# --tables-XII-XIII (registration, Amendment 5) checks cycles by subg.c and sat_sub.py in place of VF2, as Amendment 4;
# for an odd cycle C_m (m >= 5) in a color that is bipartite, two bipartiteness tests replace subg.c and sat_sub.py,
# since an odd cycle cannot occur in a bipartite graph. C3 is complete and stays with clique.c and gen0.
TABLES_XII_XIII = False


def odd_cycle_length(nm):
    m = re.fullmatch(r"C(\d+)", nm.replace(" ", ""))
    if not m:
        return None
    k = int(m.group(1))
    return k if k >= 5 and k % 2 == 1 else None


def run_bipartite_pair(path, color):
    """bipartite.c (breadth-first) and bipartite.py (depth-first), each with its own reader of the color matrix.
    If both say BIPARTITE there is no odd cycle, and both answer none. If both say NOT_BIPARTITE, None is returned
    (the caller runs subg.c and sat_sub.py). Any disagreement stops the run (kill criterion 1)."""
    out = {}
    for tool, cmd in (("bipartite.c", [os.path.join(HERE, "bipartite"), path, str(color)]),
                      ("bipartite.py", [sys.executable, os.path.join(HERE, "bipartite.py"), path, str(color)])):
        t0 = time.time()
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit(tool + " failed: " + r.stderr)
        out[tool] = (r.stdout.strip(), round(time.time() - t0, 3))
    answers = {v[0] for v in out.values()}
    if answers == {"BIPARTITE"}:
        return {t: ("none", ["BIPARTITE"], v[1]) for t, v in out.items()}
    if answers == {"NOT_BIPARTITE"}:
        return None
    raise SystemExit(f"STOP: the bipartiteness tests disagree on color {color}: {out}")


# --tables-VI-X: the rules of Amendment 4 for Tables VI to X: sat_sub.py in place of VF2, and books (by their edges,
# B2 = K4 - e included) by book.c and book_count.py. Without it, nothing changes for the other tables.
SECOND = "subg_vf2.py"


def run_both(pfile, mfile, color):
    out = {}
    for tool, cmd in (
        ("subg.c", [os.path.join(HERE, "subg"), "colormat-find", pfile, mfile, str(color)]),
        (SECOND, [sys.executable, os.path.join(HERE, SECOND), "colormat-find", pfile, mfile, str(color)]),
    ):
        t0 = time.time()
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit(tool + " failed: " + r.stderr)
        res = r.stdout.split()
        out[tool] = (res[2], res[3:], round(time.time() - t0, 3))
    return out


def main():
    global SECOND
    global TABLES_XII_XIII
    if "--tables-VI-X" in sys.argv:
        SECOND = "sat_sub.py"
        sys.argv.remove("--tables-VI-X")
    if "--tables-XII-XIII" in sys.argv:
        SECOND = "sat_sub.py"
        TABLES_XII_XIII = True
        sys.argv.remove("--tables-XII-XIII")
    src, names, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
    pats = [x for x in names.split("/") if x]
    for nm in pats:
        patterns.parse(nm)  # raises on an unknown name
    os.makedirs(outdir, exist_ok=True)
    log = open(os.path.join(outdir, "checks.jsonl"), "a")
    data = load(src)
    rows = rows_of(data)
    n = len(rows)
    if any(len(r) != n for r in rows):
        raise SystemExit("not square")
    colors = set()
    for i in range(n):
        for j in range(n):
            if i != j:
                if rows[i][j] != rows[j][i]:
                    raise SystemExit("not symmetric")
                colors.add(int(rows[i][j]))
    if not colors <= set(range(len(pats))):
        raise SystemExit(f"colors used {sorted(colors)} but {len(pats)} patterns given")
    sha = hashlib.sha256(open(src, "rb").read()).hexdigest()
    record(log, check="input", file=os.path.basename(src), sha256=sha, n=n, patterns=pats, checkers=checker_ids())
    tmp = tempfile.mkdtemp()
    mfile = os.path.join(tmp, "m.txt")
    with open(mfile, "w") as f:
        f.write("\n".join("".join(r) for r in rows) + "\n")
    # subg.c and VF2 read the witness file itself with their own readers; only a gzip file,
    # which neither reads, is given to them as the decompressed copy written above
    wfile = mfile if src.endswith(".gz") else src
    all_ok = True
    rng = random.Random(sha)
    bindir = os.path.join(tmp, "bin")
    if any(uses_clique_tools(nm) for nm in pats) or any(a.startswith("--extend=") for a in sys.argv[4:]):
        build_clique_tools(bindir)
    for c, nm in enumerate(pats):
        pfile = os.path.join(tmp, f"p{c}.txt")
        patterns.write_patterns([nm], pfile)
        res = run_pattern(bindir, rows, c, nm, pfile, wfile)
        ok = all(v[0] == "none" for v in res.values())
        all_ok &= ok
        record(log, check="no_copy", color=c, pattern=nm, result="PASS" if ok else "FAIL",
               **{t: {"answer": v[0], "map": v[1], "seconds": v[2]} for t, v in res.items()})
        # control: plant a copy of the pattern in color c
        k, edges = patterns.parse(nm)
        if k <= n:
            verts = rng.sample(range(n), k)
            planted = [r[:] for r in rows]
            for u, v in edges:
                a, b = verts[u], verts[v]
                planted[a][b] = planted[b][a] = str(c)
            cfile = os.path.join(tmp, f"planted{c}.txt")
            with open(cfile, "w") as f:
                f.write("\n".join("".join(r) for r in planted) + "\n")
            res2 = run_pattern(bindir, planted, c, nm, pfile, cfile)
            ok2 = all(v[0] == "found" for v in res2.values())
            all_ok &= ok2
            record(log, check="control_planted", color=c, pattern=nm, vertices=verts,
                   result="PASS" if ok2 else "FAIL", **{t: v[0] for t, v in res2.items()})
    for arg in sys.argv[4:]:
        if not arg.startswith("--extend="):
            continue
        cc, rng_, dd = arg.split("=", 1)[1].split(":")
        cc, dd = int(cc), int(dd)
        if "," in rng_ or "-" not in rng_:   # an explicit vertex list (one vertex alone is a list of one)
            joined = {int(x) for x in rng_.split(",")}
            a, b = None, None
        else:             # a range a-b
            a, b = map(int, rng_.split("-"))
            joined = set(range(a, b + 1))
        ext = [r[:] + [str(cc) if i in joined else str(dd)] for i, r in enumerate(rows)]
        ext.append([str(cc) if j in joined else str(dd) for j in range(n)] + ["0"])
        efile = os.path.join(tmp, f"extended{cc}.txt")
        with open(efile, "w") as f:
            f.write("\n".join("".join(r) for r in ext) + "\n")
        nm = pats[cc]
        pfile = os.path.join(tmp, f"p{cc}.txt")
        patterns.write_patterns([nm], pfile)
        res3 = run_pattern(bindir, ext, cc, nm, pfile, efile)
        ok3 = all(v[0] == "found" for v in res3.values())
        all_ok &= ok3
        record(log, check="control_extension", color=cc, pattern=nm, joined_in_color=cc,
               to_vertices=[a, b] if a is not None else sorted(joined),
               other_color=dd, n_extended=n + 1, result="PASS" if ok3 else "FAIL", **{t: v[0] for t, v in res3.items()})
    record(log, check="summary", file=os.path.basename(src), sha256=sha, result="PASS" if all_ok else "FAIL")
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
