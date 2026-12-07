"""Known Ramsey values from the survey, re-derived exhaustively by both checkers.

For R(G, H) = r: every graph X on r vertices has G in X or H in the complement of X, and some
graph on r - 1 vertices has neither. Both checkers must show this over all graphs (nauty geng).

Values (DS1 revision 18): R(C4,C4) = 6, R(K3,C4) = 7, R(K3,K4-e) = 7, R(C5,C5) = 9 (Table IIIa,
Table Va), R(K3,K3) = 6.

Usage: python3 test_known.py GENG OUTDIR
"""
import os
import subprocess
import sys

import networkx as nx

import patterns

HERE = os.path.dirname(os.path.abspath(__file__))
CASES = [("K3", "K3", 6), ("C4", "C4", 6), ("K3", "C4", 7), ("K3", "K4-e", 7), ("C5", "C5", 9)]


def tool_find(tool, pfile, hfile):
    if tool == "c":
        cmd = [os.path.join(HERE, "subg"), "find", pfile, hfile]
    else:
        cmd = [sys.executable, os.path.join(HERE, "subg_vf2.py"), "find", pfile, hfile]
    r = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return [line.split()[2] == "found" for line in r.stdout.splitlines()]


def main():
    geng, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    ok_all = True
    for G, H, r in CASES:
        for order, want_all in ((r, True), (r - 1, False)):
            g6 = subprocess.run([geng, "-q", str(order)], capture_output=True, check=True).stdout.split()
            hfile = os.path.join(outdir, f"h{order}.g6")
            cfile = os.path.join(outdir, f"c{order}.g6")
            with open(hfile, "wb") as f:
                f.write(b"\n".join(g6) + b"\n")
            with open(cfile, "wb") as f:
                for s in g6:
                    X = nx.from_graph6_bytes(s)
                    f.write(nx.to_graph6_bytes(nx.complement(X), header=False))
            pg, ph = os.path.join(outdir, "pg.txt"), os.path.join(outdir, "ph.txt")
            patterns.write_patterns([G], pg)
            patterns.write_patterns([H], ph)
            res = {}
            for tool in ("c", "vf2"):
                a = tool_find(tool, pg, hfile)
                b = tool_find(tool, ph, cfile)
                arrow = [x or y for x, y in zip(a, b)]
                res[tool] = all(arrow) if want_all else not all(arrow)
            ok = res["c"] and res["vf2"]
            ok_all &= ok
            what = "every graph arrows" if want_all else "some graph avoids both"
            print(f"R({G},{H})={r}: order {order} ({len(g6)} graphs), {what}: c={res['c']} vf2={res['vf2']}",
                  "PASS" if ok else "FAIL", flush=True)
    print("KNOWN VALUES:", "PASS" if ok_all else "FAIL")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
