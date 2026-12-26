"""Write the coloring file of Zenodo record 10.5281/zenodo.25664594 (its name is in the intake row, table/intake.csv) as a
color matrix (n lines of n digits).

usage: python3 convert.py FILE OUT.colormat

The file has 57 rows of 57 digits and nothing else; digit j of row i is the color 1, 2 or 3 of edge ij and 0 stands
on the diagonal. The script checks that form (and that the matrix is symmetric) and writes color c as the digit c - 1,
with 0 on the diagonal, so that the colors are 0, 1 and 2 in the order of the cell's graphs.
"""
import sys

rows = [ln for ln in open(sys.argv[1], encoding="ascii").read().split("\n") if ln != ""]
n = len(rows)
if n != 57 or any(len(r) != 57 for r in rows):
    raise SystemExit("STOP: not 57 rows of 57 characters")
for i in range(n):
    for j in range(n):
        if i == j:
            if rows[i][j] != "0":
                raise SystemExit("STOP: diagonal entry is not 0")
        elif rows[i][j] not in "123" or rows[i][j] != rows[j][i]:
            raise SystemExit(f"STOP: entry {i},{j}")
with open(sys.argv[2], "w") as f:
    for i in range(n):
        f.write("".join("0" if i == j else str(int(rows[i][j]) - 1) for j in range(n)) + "\n")
print("converted", n)
