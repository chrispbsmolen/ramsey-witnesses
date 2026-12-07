"""Merge the per-chunk summaries of test_small.py and decide PASS or FAIL.

usage: python3 merge_chunks.py OUTDIR K N EXPECTED_HOSTS

PASS needs all of these:
  - every chunk 0..K-1 has a summary that ends in PASS;
  - each summary has a line for order N;
  - the host counts of the chunks add up to EXPECTED_HOSTS (12346 for N = 8);
  - every chunk reports 0 disagreements.
"""
import os
import re
import sys

outdir, k, n, expected = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
hosts = 0
ok = True
for i in range(k):
    p = os.path.join(outdir, f"summary_chunk{i}of{k}.txt")
    if not os.path.exists(p):
        print(f"chunk {i}: summary missing")
        ok = False
        continue
    lines = open(p).read().splitlines()
    m = [re.match(rf"n={n} chunk {i}/{k}: (\d+) of (\d+) hosts x (\d+) patterns, disagreements (\d+)", ln) for ln in lines]
    m = [x for x in m if x]
    if len(m) != 1:
        print(f"chunk {i}: no single line for n={n}")
        ok = False
        continue
    h, total, pats, bad = map(int, m[0].groups())
    hosts += h
    if total != expected or bad != 0 or not lines[-1].endswith("PASS"):
        ok = False
    print(f"chunk {i}: {h} hosts, {pats} patterns, disagreements {bad}, last line: {lines[-1]}")
if hosts != expected:
    ok = False
print(f"hosts covered {hosts} of {expected}")
print("MERGED:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
