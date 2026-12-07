"""Registration test for the subgraph checkers (phase 3, kill criterion 1).

Hosts:    every graph on 1..8 vertices up to isomorphism (nauty geng; 1, 2, 4, 11, 34, 156, 1044, 12346).
Patterns: the survey families up to 8 vertices, plus every connected graph on 4 and 5 vertices.
For every (host, pattern) pair three numbers must agree:
  - subg.c count        (backtracking, C, its own graph6 reader)
  - subg_vf2.py count   (networkx VF2, networkx's graph6 reader)
  - brute force here    (every injective map tried; graph6 decoded by a third reader below)
and both find modes must agree with count > 0, with every reported map re-checked here.

Usage: python3 test_small.py GENG OUTDIR [maxn] [minn] [--chunk i/k]
  --chunk i/k: test only hosts whose index is i mod k (to spread n = 8 over several cores;
  every host is covered by exactly one chunk, and merge_chunks.py checks that).
"""
import itertools
import os
import subprocess
import sys
import time

import numpy as np

import patterns

HERE = os.path.dirname(os.path.abspath(__file__))

FAMILIES = (
    [f"K{k}" for k in range(2, 9)]
    + [f"K{k}-e" for k in range(4, 9)]
    + ["K5-2P2", "K6-2P2", "K6-3P2", "K7-2P2", "K7-3P2", "K8-4P2"]
    + [f"K{a},{b}" for a in range(1, 5) for b in range(a, 8) if a + b <= 8]
    + [f"C{k}" for k in range(3, 9)]
    + [f"P{k}" for k in range(3, 9)]
    + [f"W{k}" for k in range(4, 9)]
    + [f"B{k}" for k in range(1, 7)]
    + [f"F{k}" for k in range(1, 4)]
    + ["Q3", "2K2", "3K2", "4K2", "2P3", "2K3", "K3,3"]
)


def decode_g6(s):
    """graph6 decoder written for this test (third independent reader)."""
    b = [c - 63 for c in s.encode()]
    if b[0] == 63:
        n = (b[1] << 12) | (b[2] << 6) | b[3]
        b = b[4:]
    else:
        n = b[0]
        b = b[1:]
    bits = []
    for x in b:
        for t in range(5, -1, -1):
            bits.append((x >> t) & 1)
    A = np.zeros((n, n), dtype=np.uint8)
    p = 0
    for j in range(1, n):
        for i in range(j):
            if bits[p]:
                A[i, j] = A[j, i] = 1
            p += 1
    return A


def connected_patterns(geng):
    out = []
    for k in (4, 5):
        g6s = subprocess.run([geng, "-c", "-q", str(k)], capture_output=True, text=True, check=True).stdout.split()
        for idx, s in enumerate(g6s):
            A = decode_g6(s)
            e = [(i, j) for i in range(k) for j in range(i + 1, k) if A[i, j]]
            out.append((f"conn{k}_{idx}", k, e))
    return out


def brute_counts(As, k, edges):
    """Number of injective maps of a k-vertex pattern into each host (all hosts same order n)."""
    n = As.shape[1]
    H = As.shape[0]
    if k > n:
        return np.zeros(H, dtype=np.int64)
    if not edges:
        total = 1
        for t in range(k):
            total *= n - t
        return np.full(H, total, dtype=np.int64)
    maps = np.array(list(itertools.permutations(range(n), k)), dtype=np.int64)
    eu = np.array([u for u, v in edges])
    ev = np.array([v for u, v in edges])
    flat = As.reshape(H, n * n)
    res = np.zeros(H, dtype=np.int64)
    step = max(1, 4_000_000 // max(1, H))
    for s in range(0, len(maps), step):
        mp = maps[s:s + step]
        idx = mp[:, eu] * n + mp[:, ev]          # (maps, edges) cell indices
        ok = np.ones((H, len(mp)), dtype=bool)
        for e in range(len(edges)):
            ok &= flat[:, idx[:, e]].astype(bool)
        res += ok.sum(axis=1)
    return res


def run_tool(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("tool failed: " + " ".join(cmd) + "\n" + r.stderr)
    out = {}
    for line in r.stdout.splitlines():
        t = line.split()
        out[(int(t[0]), t[1])] = t[2:]
    return out


def main():
    geng, outdir = sys.argv[1], sys.argv[2]
    args = [a for a in sys.argv[3:] if not a.startswith("--chunk")]
    maxn = int(args[0]) if len(args) > 0 else 8
    minn = int(args[1]) if len(args) > 1 else 1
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
    pfile = os.path.join(outdir, f"patterns_chunk{ci}of{ck}.txt")
    with open(pfile, "w") as f:
        for nm, k, e in pats:
            f.write(f"{nm} {k} {len(e)} " + " ".join(f"{u} {v}" for u, v in e) + "\n")
    subg = os.environ.get("SUBG_BIN", os.path.join(HERE, "subg"))  # override only for the negative control
    vf2 = os.path.join(HERE, "subg_vf2.py")
    log = open(os.path.join(outdir, f"summary_chunk{ci}of{ck}.txt"), "w")
    total_pairs = disagreements = 0
    for n in range(minn, maxn + 1):
        t0 = time.time()
        hfile = os.path.join(outdir, f"hosts{n}_chunk{ci}of{ck}.g6")
        g6all = subprocess.run([geng, "-q", str(n)], capture_output=True, text=True, check=True).stdout.split()
        g6 = [s for i, s in enumerate(g6all) if i % ck == ci]
        with open(hfile, "w") as f:
            f.write("\n".join(g6) + "\n")
        As = np.array([decode_g6(s) for s in g6], dtype=np.uint8)
        c_count = run_tool([subg, "count", pfile, hfile])
        c_find = run_tool([subg, "find", pfile, hfile])
        v_count = run_tool([sys.executable, vf2, "count", pfile, hfile])
        v_find = run_tool([sys.executable, vf2, "find", pfile, hfile])
        bad = 0
        for nm, k, e in pats:
            bc = brute_counts(As, k, e)
            for h in range(len(g6)):
                total_pairs += 1
                a = int(c_count[(h, nm)][0])
                b = int(v_count[(h, nm)][0])
                c = int(bc[h])
                fc = c_find[(h, nm)]
                fv = v_find[(h, nm)]
                ok = a == b == c
                ok &= (fc[0] == "found") == (c > 0) and (fv[0] == "found") == (c > 0)
                for f_ in (fc, fv):
                    if f_[0] == "found":
                        mp = list(map(int, f_[1:]))
                        ok &= len(mp) == k and len(set(mp)) == k
                        ok &= all(As[h][mp[u], mp[v]] for u, v in e)
                if not ok:
                    bad += 1
                    log.write(f"DISAGREE n={n} host={h} {g6[h]} pattern={nm} c={a} vf2={b} brute={c} findc={fc[0]} findv={fv[0]}\n")
        disagreements += bad
        msg = f"n={n} chunk {ci}/{ck}: {len(g6)} of {len(g6all)} hosts x {len(pats)} patterns, disagreements {bad}, {time.time() - t0:.0f}s"
        print(msg, flush=True)
        log.write(msg + "\n")
        log.flush()
    final = f"TOTAL pairs {total_pairs}, disagreements {disagreements}: " + ("PASS" if disagreements == 0 else "FAIL")
    print(final)
    log.write(final + "\n")
    log.close()
    sys.exit(0 if disagreements == 0 else 1)


if __name__ == "__main__":
    main()
