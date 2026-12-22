"""Write the coloring file of Zenodo record 10.5281/zenodo.25529141 (its name is in the intake row, table/intake.csv) as a
color matrix (n lines of n digits).

usage: python3 convert.py FILE OUT.colormat

The file has 55 rows of 55 characters and nothing else; character j of row i is the color 0, 1 or 2 of edge ij and '-'
stands on the diagonal. The script checks that form (and that the matrix is symmetric) and writes each row with 0 on
the diagonal.
"""
import sys

rows = [ln for ln in open(sys.argv[1], encoding="ascii").read().split("\n") if ln != ""]
n = len(rows)
if n != 55 or any(len(r) != 55 for r in rows):
    raise SystemExit("STOP: not 55 rows of 55 characters")
for i in range(n):
    for j in range(n):
        if i == j:
            if rows[i][j] != "-":
                raise SystemExit("STOP: diagonal entry is not '-'")
        elif rows[i][j] not in "012" or rows[i][j] != rows[j][i]:
            raise SystemExit(f"STOP: entry {i},{j}")
with open(sys.argv[2], "w") as f:
    for i in range(n):
        f.write("".join("0" if i == j else rows[i][j] for j in range(n)) + "\n")
print("converted", n)
