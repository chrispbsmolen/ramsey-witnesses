"""Test of sat_sub.py, the second checker for Tables VI to X (registration, Amendment 4).

For every graph on 1 to 8 vertices (nauty geng) and every pattern of test_small.py (the survey families up to 8
vertices and every connected graph on 4 and 5 vertices), sat_sub.py's find answer is compared with test_small.py's
brute-force count over every injective map: found exactly when the count is positive, and every reported map is
re-checked here against the host's edges. Any disagreement is a failure (kill criterion 1).

Usage: python3 test_sat.py GENG OUTDIR [maxn] [--chunk=i/k]
"""
import os
import subprocess
import sys

import numpy as np

import patterns
from test_small import FAMILIES, brute_counts, connected_patterns, decode_g6, run_tool

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    geng, outdir = sys.argv[1], sys.argv[2]
    args = [a for a in sys.argv[3:] if not a.startswith("--chunk")]
    maxn = int(args[0]) if args else 8
    ci, ck = 0, 1
    for a in sys.argv[3:]:
        if a.startswith("--chunk"):
            ci, ck = map(int, a.split("=", 1)[1].split("/"))
    os.makedirs(outdir, exist_ok=True)
    pats = []
    for nm in FAMILIES:
        k, e = patterns.parse(nm)
        if k <= 8:
            pats.append((nm, k, e))
    pats += connected_patterns(geng)
    pfile = os.path.join(outdir, f"sat_patterns_chunk{ci}of{ck}.txt")
    with open(pfile, "w") as f:
        for nm, k, e in pats:
            f.write(f"{nm} {k} {len(e)} " + " ".join(f"{u} {v}" for u, v in e) + "\n")
    log = open(os.path.join(outdir, f"sat_chunk{ci}of{ck}.txt"), "w")
    total = found = bad = 0
    for n in range(1, maxn + 1):
        g6all = subprocess.run([geng, "-q", str(n)], capture_output=True, text=True, check=True).stdout.split()
        g6 = [s for i, s in enumerate(g6all) if i % ck == ci]
        if not g6:
            continue
        hfile = os.path.join(outdir, f"sat_hosts{n}_chunk{ci}of{ck}.g6")
        with open(hfile, "w") as f:
            f.write("\n".join(g6) + "\n")
        As = np.array([decode_g6(s) for s in g6], dtype=np.uint8)
        res = run_tool([sys.executable, os.path.join(HERE, "sat_sub.py"), "find", pfile, hfile])
        for nm, k, e in pats:
            bc = brute_counts(As, k, e) if k <= n else [0] * len(g6)
            for h in range(len(g6)):
                total += 1
                r = res[(h, nm)]
                ok = (r[0] == "found") == (int(bc[h]) > 0)
                found += r[0] == "found"
                if r[0] == "found":
                    mp = list(map(int, r[1:]))
                    ok &= len(mp) == k and len(set(mp)) == k and all(As[h][mp[u], mp[v]] for u, v in e)
                if not ok:
                    bad += 1
                    log.write(f"DISAGREE n={n} host={h} {g6[h]} {nm} brute={int(bc[h])} sat={r[0]}\n")
        log.write(f"n={n}: {len(g6)} hosts done\n")
        log.flush()
    line = f"TOTAL host-pattern pairs {total}, with a copy {found}, disagreements {bad}: " + ("PASS" if bad == 0 else "FAIL")
    log.write(line + "\n")
    print(line)
    sys.exit(0 if bad == 0 else 1)


if __name__ == "__main__":
    main()
