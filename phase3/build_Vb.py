"""Build the Table Vb witnesses (cycles versus complete graphs) of phase 3 and check each one.

usage: python3 phase3/build_Vb.py phase3/cells_V.csv OUTDIR [--part=i/k]

Construction, Chvatal and Harary [ChH2], Pacific J. Math. 41 (1972) 335-345, p.338, Lemma 4:
r(F1, F2) >= (c - 1)(chi - 1) + 1, with c the number of points in a largest component of F1 and
chi the chromatic number of F2, shown by G = (chi - 1) K_(c-1): "Since G has no component with at
least c points, it cannot possibly contain F1. On the other hand, the complement Ḡ is
(chi - 1)-chromatic and hence cannot contain the chi-chromatic graph F2." (survey item 5.18.a.)
For R(C_m, K_n): n - 1 disjoint copies of K_(m-1) in color 0 (no C_m), complete (n-1)-partite in
color 1 (no K_n). Each witness has value - 1 vertices, the first value - 1 vertices of the lemma's graph
(for R(C8, K9), printed as 56: seven K7 and one K6).

C3 rows are the classical numbers R(3, n); they are not rebuilt here. Each is linked to the
classical cell of the repository (table/cells.csv), whose witness is already checked.
The five C4 rows built from authors' graphs are made by phase3/scripts/ (phase3/README.md, "Rerunning"), and the
three CITED C4 rows are not built; this script lists them without building them.
"""
import csv
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = os.path.join(ROOT, "intake", "subgraph", "check_subgraph_colormat.py")


def chh2(t, s, n):
    """t disjoint K_s in color 0, every other edge color 1; keep the first n vertices."""
    N = t * s
    assert n <= N
    return [[0 if (i // s) == (j // s) else 1 for j in range(n)] for i in range(n)]


def main():
    inv, out = sys.argv[1], sys.argv[2]
    rows = [r for r in csv.DictReader(open(inv)) if r["table"] == "Vb"]
    part = [a for a in sys.argv[3:] if a.startswith("--part=")]
    tag = ""
    if part:
        pi, pk = map(int, part[0].split("=")[1].split("/"))
        rows = [r for i, r in enumerate(rows) if i % pk == pi]
        tag = f"_part{pi}of{pk}"
    os.makedirs(os.path.join(out, "witnesses"), exist_ok=True)
    res = []
    for r in rows:
        G, H, route = r["G"], r["H"], r["route"]
        lower = int(r["survey_value"])
        wn = int(r["witness_n"])
        cid = f"Vb_{G}_{H}_n{wn}"
        if route == "classical_cell":
            k = H[1:]
            res.append((cid, G, H, lower, wn, "same as classical cell", f"LINK cells.csv \"3,{k}\""))
            continue
        if route == "ChH2":
            mlen, nk = int(G[1:]), int(H[1:])
            t, s = nk - 1, mlen - 1
            if wn is None or wn != lower - 1:
                res.append((cid, G, H, lower, wn, "", "NOT BUILT: witness size"))
                continue
            M = chh2(t, s, wn)
            how = f"ChH2 Lemma 4: {t} K{s} in color 0" + ("" if wn == t * s else f", first {wn} of {t * s} vertices")
            path = os.path.join(out, "witnesses", cid + ".colormat")
            with open(path, "w") as f:
                for i in range(wn):
                    f.write("".join("0" if i == j else str(M[i][j]) for j in range(wn)) + "\n")
            # one-vertex-larger control: the new vertex joined in color 0 to the first K_s makes a K_(s+1) = K_m,
            # which contains C_m
            # second control: the new vertex joined in color 1 to every vertex; color 1 is complete (n-1)-partite, so one
            # vertex from each part and the new vertex form a K_n
            p = subprocess.run([sys.executable, CHECK, path, f"{G}/{H}", os.path.join(out, "checks", cid),
                                f"--extend=0:0-{s - 1}:1", f"--extend=1:0-{wn - 1}:0"], capture_output=True, text=True)
            st = "PASS" if p.returncode == 0 else "FAIL"
            print(cid, how, st, flush=True)
            res.append((cid, G, H, lower, wn, how, st))
        else:
            res.append((cid, G, H, lower, wn, "", f"NOT BUILT HERE: {route} ({r['survey_ref']})"))
    with open(os.path.join(out, f"Vb_build{tag}.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "G", "H", "survey_lower", "n", "construction", "result"])
        w.writerows(res)
    from collections import Counter
    print(Counter(x[-1].split(":")[0].split(" ")[0] for x in res))


if __name__ == "__main__":
    main()
