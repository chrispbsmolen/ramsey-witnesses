"""Write the file K42_5col.txt of Zenodo record 10.5281/zenodo.25005673 as a color matrix (n lines of n digits).

usage: python3 convert.py K42_5col.txt OUT.colormat

The file has two lines beginning with '#', the line "42 5", then 42 rows of 42 entries separated by single spaces;
entry (i, j) is the color 0 to 4 of edge ij and '-' stands on the diagonal. The script checks that form (and that the
matrix is symmetric) and writes each row with its entries joined and 0 on the diagonal.
"""
import sys

lines = open(sys.argv[1], encoding="ascii").read().split("\n")
if not (lines[0].startswith("#") and lines[1].startswith("#") and lines[2] == "42 5"):
    raise SystemExit("STOP: header not as described")
rows = [ln.split(" ") for ln in lines[3:] if ln != ""]
n = len(rows)
if n != 42 or any(len(r) != 42 for r in rows):
    raise SystemExit("STOP: not 42 rows of 42 entries")
for i in range(n):
    for j in range(n):
        if i == j:
            if rows[i][j] != "-":
                raise SystemExit("STOP: diagonal entry is not '-'")
        elif rows[i][j] not in "01234" or len(rows[i][j]) != 1 or rows[i][j] != rows[j][i]:
            raise SystemExit(f"STOP: entry {i},{j}")
with open(sys.argv[2], "w") as f:
    for i in range(n):
        f.write("".join("0" if i == j else rows[i][j] for j in range(n)) + "\n")
print("converted", n)
