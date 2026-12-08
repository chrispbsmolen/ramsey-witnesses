"""SAT search for a 2-coloring of K_N with no G in color 0 and no H in color 1 (Tables VI to X; searches approved by
Christopher Smolen, 8 Dec 2026).

Usage: python3 phase3/search_VI_X/sat_search.py G H N [--lazy-wheels] [--blocks=B]

One variable per edge, true for color 0. For each color and its pattern: a complete graph K_k (W4 = K4, and
B1 = W3 = F1 = K3) gets one clause per k-set; a cycle C_m or a wheel W_k (k >= 5) one clause per copy in K_N (the
copy's edges may not all have that color); a book B_b (b >= 2) a cardinality constraint for each edge uv: if uv has
the color, at most b - 1 other vertices w have uw and vw of that color (sequential counter of python-sat, with aux
variables a_uvw = uw and vw of the color). Solved by CaDiCaL 1.5.3 through python-sat.

--lazy-wheels: a wheel's clauses are added only for copies found in a model (each model is searched with
intake/subgraph/sat_sub.py), and the solver is run again until a model has no copy.
--blocks=B: only block-circulant colorings (B blocks of N/B vertices, vertex u in block u div (N/B), the color of uv
set by the two blocks and by v - u mod N/B).

A model is printed as a color matrix (N lines of N digits) after the line FOUND; UNSAT prints NONE (no such coloring,
or none of the block-circulant form asked for). A time limit, where wanted, is set from outside (CaDiCaL in python-sat
cannot be interrupted). A matrix printed here is a candidate only: the witness is checked by
intake/subgraph/check_subgraph_colormat.py.
"""
import itertools
import os
import re
import sys

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Cadical153

SUB = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "intake", "subgraph")


def main():
    lazy = "--lazy-wheels" in sys.argv
    blocks = [int(a.split("=")[1]) for a in sys.argv if a.startswith("--blocks=")]
    argv = [a for a in sys.argv if a != "--lazy-wheels" and not a.startswith("--blocks=")]
    G, H, N = argv[1], argv[2], int(argv[3])
    lazy_pats = []
    pool = IDPool()
    x = {}
    if blocks:   # block-circulant colorings: B blocks of N/B vertices, the color of uv depends on the two blocks and
        b = blocks[0]   # on v - u mod N/B
        if N % b:
            raise SystemExit("sat_search: N is not a multiple of the number of blocks")
        m = N // b
        for u, v in itertools.combinations(range(N), 2):
            bu, bv, d = u // m, v // m, (v % m - u % m) % m
            if bu == bv:
                key = ("y", bu, bu, min(d, m - d))
            else:
                key = ("y", bu, bv, d)
            x[(u, v)] = x[(v, u)] = pool.id(key)
    else:
        for u, v in itertools.combinations(range(N), 2):
            x[(u, v)] = x[(v, u)] = pool.id(("x", u, v))

    def lit(u, v, c):  # the literal "uv has color c"
        return x[(u, v)] if c == 0 else -x[(u, v)]

    clauses = []

    def forbid(edges, c):
        clauses.append([-lit(u, v, c) for u, v in edges])

    def cycles(m, verts):
        """Each cycle of length m on the vertex list verts once: first vertex smallest, second < last."""
        for S in itertools.combinations(verts, m):
            a = S[0]
            for rest in itertools.permutations(S[1:]):
                if rest[0] < rest[-1]:
                    seq = (a,) + rest
                    yield [(seq[i], seq[(i + 1) % m]) for i in range(m)]

    def add_pattern(nm, c):
        m = re.fullmatch(r"([A-Z])(\d+)", nm)
        kind, k = m.group(1), int(m.group(2))
        complete = (kind == "K" or (kind == "W" and k in (3, 4)) or (kind in ("B", "F") and k == 1)
                    or (kind == "C" and k == 3))
        if complete:
            size = k if kind in ("K", "W", "C") else 3
            for S in itertools.combinations(range(N), size):
                forbid(list(itertools.combinations(S, 2)), c)
        elif kind == "C":
            for cyc in cycles(k, range(N)):
                forbid(cyc, c)
        elif kind == "W" and lazy:
            lazy_pats.append((nm, c))
        elif kind == "W":
            for h in range(N):
                others = [v for v in range(N) if v != h]
                for cyc in cycles(k - 1, others):
                    forbid(cyc + [(h, v) for v in {a for e in cyc for a in e}], c)
        elif kind == "B":
            for u, v in itertools.combinations(range(N), 2):
                aux = []
                for w in range(N):
                    if w in (u, v):
                        continue
                    a = pool.id(("a", c, u, v, w))
                    clauses.append([-a, lit(u, w, c)])
                    clauses.append([-a, lit(v, w, c)])
                    clauses.append([a, -lit(u, w, c), -lit(v, w, c)])
                    aux.append(a)
                # if uv has color c then at most k - 1 of aux: add M = N - 1 - k copies of the "uv has color c"
                # literal and bound the sum by k - 1 + M
                M = N - 1 - k
                cp = []
                for i in range(M):
                    e = pool.id(("e", c, u, v, i))
                    clauses.append([-e, lit(u, v, c)])
                    clauses.append([e, -lit(u, v, c)])
                    cp.append(e)
                enc = CardEnc.atmost(lits=aux + cp, bound=k - 1 + M, vpool=pool, encoding=EncType.seqcounter)
                clauses.extend(enc.clauses)
        else:
            raise SystemExit("sat_search: pattern not handled: " + nm)

    add_pattern(G, 0)
    add_pattern(H, 1)
    print(f"clauses {len(clauses)} variables {pool.top}", flush=True)
    sys.path.insert(0, SUB)
    import patterns
    import sat_sub
    rounds = 0
    with Cadical153(bootstrap_with=clauses) as s:
        while True:
            res = s.solve()
            if not res:
                break
            model = set(l for l in s.get_model() if l > 0)
            added = 0
            for nm, c in lazy_pats:
                col = 0 if c == 0 else 1
                adj = [{v for v in range(N) if v != u and ((x[(u, v)] in model) == (col == 0))} for u in range(N)]
                k, edges = patterns.parse(nm)
                mp = sat_sub.find(adj, k, edges)
                if mp is not None:
                    s.add_clause([-lit(mp[a], mp[b], c) for a, b in edges])
                    added += 1
            rounds += 1
            if not added:
                break
        print(f"lazy rounds {rounds}", flush=True)
        if not res:
            print("NONE", G, H, N)
            return
    print("FOUND", G, H, N)
    for u in range(N):
        print("".join("0" if u == v else ("0" if x[(u, v)] in model else "1") for v in range(N)))


if __name__ == "__main__":
    main()
