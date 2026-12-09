"""SAT search for a 3-coloring of K_n with no C_{m_c} in color c (9 Dec 2026).
The encoding has a variable x(e,c) for each edge e and color c; each edge gets exactly one color; for each color c
and each cycle of length m_c in K_n, not all of its edges have color c. Solver CaDiCaL 1.5.3 via python-sat. Deterministic."""
import itertools, sys
from pysat.solvers import Cadical153

def cycles(n, m):
    # each simple m-cycle once, smallest vertex first, second vertex < last vertex
    for vs in itertools.combinations(range(n), m):
        s = vs[0]
        for perm in itertools.permutations(vs[1:]):
            if perm[0] < perm[-1]:
                cyc = (s,) + perm
                yield [tuple(sorted((cyc[i], cyc[(i + 1) % m]))) for i in range(m)]

def search(n, ms):
    k = len(ms)
    E = list(itertools.combinations(range(n), 2))
    var = {}
    for e in E:
        for c in range(k):
            var[e, c] = len(var) + 1
    cl = []
    for e in E:
        cl.append([var[e, c] for c in range(k)])
        for a, b in itertools.combinations(range(k), 2):
            cl.append([-var[e, a], -var[e, b]])
    for c, m in enumerate(ms):
        for cyc in cycles(n, m):
            cl.append([-var[e, c] for e in cyc])
    with Cadical153(bootstrap_with=cl) as s:
        if not s.solve():
            return None
        model = set(v for v in s.get_model() if v > 0)
    C = [[0] * n for _ in range(n)]
    for e in E:
        c = next(c for c in range(k) if var[e, c] in model)
        C[e[0]][e[1]] = C[e[1]][e[0]] = c
    return C

if __name__ == "__main__":
    n = int(sys.argv[1]); ms = [int(x) for x in sys.argv[2].split(",")]; out = sys.argv[3]
    C = search(n, ms)
    if C is None:
        print("UNSAT", n, ms); sys.exit(1)
    with open(out, "w") as f:
        for i in range(n):
            f.write("".join("0" if i == j else str(C[i][j]) for j in range(n)) + "\n")
    print("found", n, ms, out)
