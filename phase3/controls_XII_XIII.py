"""The --extend arguments of the one-vertex-larger controls for a Table XII or XIII witness.

usage: python3 phase3/controls_XII_XIII.py FILE C3/C4/... -> prints one --extend=c:u,w:d per color

For color c with cycle C_m, find (by depth-first search) a path on m - 1 vertices in color c and give its two ends u,
w. A new vertex joined in color c to u and w closes a cycle of length m in color c, so both checkers must find one
(the phase-3 registration, Verification protocol). d = (c + 1) mod k. Stops if a color has no such path."""
import sys


def rows(path):
    return [[int(ch) for ch in ln.strip()] for ln in open(path) if ln.strip()]


def path_ends(C, c, length):
    n = len(C)
    adj = [[j for j in range(n) if j != i and C[i][j] == c] for i in range(n)]
    for s in range(n):
        path, on = [s], {s}

        def dfs(u):
            if len(path) == length:
                return True
            for w in adj[u]:
                if w not in on:
                    on.add(w)
                    path.append(w)
                    if dfs(w):
                        return True
                    path.pop()
                    on.discard(w)
            return False
        if dfs(s):
            return path[0], path[-1]
    return None


def main():
    C = rows(sys.argv[1])
    pats = sys.argv[2].split("/")
    k = len(pats)
    out = []
    for c, nm in enumerate(pats):
        m = int(nm[1:])
        ends = path_ends(C, c, m - 1)
        if ends is None:
            raise SystemExit(f"STOP: color {c} has no path on {m - 1} vertices")
        out.append(f"--extend={c}:{ends[0]},{ends[1]}:{(c + 1) % k}")
    print(" ".join(out))


if __name__ == "__main__":
    main()
