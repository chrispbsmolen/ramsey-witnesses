"""Write the graph6 line of GitHub issue #10 of this repository (file R_K5-e_K9_n80.g6)
as a color matrix (n lines of n digits).

usage: python3 convert.py FILE OUT.colormat

FILE holds one graph6 line, read here by this script's own decoder (no library). The graph has 80 vertices. Its edges
are written in color 0 and its non-edges in color 1, so that the colors are 0 and 1 in the order of the cell's
graphs (K5-e/K9): the graph has no K5-e and its complement no K9, as the issue states.
"""
import sys

lines = [ln for ln in open(sys.argv[1], encoding="ascii").read().split("\n") if ln != ""]
if len(lines) != 1:
    raise SystemExit("STOP: not one graph6 line")
s = lines[0]
if s.startswith(">>graph6<<"):
    raise SystemExit("STOP: header not expected")
data = [ord(ch) - 63 for ch in s]
if any(not 0 <= x <= 63 for x in data):
    raise SystemExit("STOP: character outside graph6 range")
if data[0] == 63:
    if data[1] == 63:
        raise SystemExit("STOP: graph too large for this reader")
    n = (data[1] << 12) | (data[2] << 6) | data[3]
    body = data[4:]
else:
    n = data[0]
    body = data[1:]
if n != 80:
    raise SystemExit(f"STOP: {n} vertices, not 80")
bits = []
for x in body:
    bits.extend((x >> (5 - i)) & 1 for i in range(6))
need = n * (n - 1) // 2
if len(bits) < need or any(bits[need:]) or len(body) != (need + 5) // 6:
    raise SystemExit("STOP: wrong length or padding")
adj = [[0] * n for _ in range(n)]
k = 0
for j in range(1, n):
    for i in range(j):
        adj[i][j] = adj[j][i] = bits[k]
        k += 1
with open(sys.argv[2], "w") as f:
    for i in range(n):
        f.write("".join("0" if i == j else str(0 if adj[i][j] else 1) for j in range(n)) + "\n")
print("converted", n, "edges", sum(map(sum, adj)) // 2)
