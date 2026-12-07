"""Read a printed 0/1 adjacency matrix from a page image (used for Radziszowski and Tse, JCMCC 42 (2002), Figures 1
and 2, whose PDF text layer is unreadable).

usage: python3 read_matrix_image.py PAGE.png N X0 Y0 X1 Y1  > matrix.txt
The box X0..X1, Y0..Y1 must contain the matrix digits only (no row numbers). Rows are found as runs of dark pixels,
glyphs in each row as runs of dark columns; there must be exactly N rows and N glyphs per row, or the script stops.
A glyph is read as 1 when its middle pixel column is mostly dark (the stroke of a 1) and as 0 otherwise (an oval).

Pages as used here: pdftoppm -r 220 of the author copy https://www.cs.rit.edu/~spr/PUBL/paper42.pdf
(SHA-256 205baf022e6994c6c56433dafc5dc661bf8491aa24296cc59ca979c4b5047043):
  page 9 (Figure 1, (C4,K7;21,45)-graph):  21 620 270 1300 1110
  page 10 (Figure 2, (C4,K8;25,60)-graph): 25 560 270 1350 1275
Each result was checked to be symmetric with a zero diagonal and to have the number of edges in the caption.
"""
import sys, numpy as np
from PIL import Image
def read(path, n, x0, y0, x1, y1):
    a = np.array(Image.open(path).convert('L').crop((x0, y0, x1, y1))) < 128
    # rows: runs of dark pixels in the row projection
    rp = a.sum(1) > 0
    runs = []; s = None
    for i, v in enumerate(rp):
        if v and s is None: s = i
        if not v and s is not None: runs.append((s, i)); s = None
    if s is not None: runs.append((s, len(rp)))
    if len(runs) != n: raise SystemExit(f"found {len(runs)} rows, expected {n}")
    M = []
    for (r0, r1) in runs:
        band = a[r0:r1]
        cp = band.sum(0) > 0
        g = []; s = None
        for j, v in enumerate(cp):
            if v and s is None: s = j
            if not v and s is not None: g.append((s, j)); s = None
        if s is not None: g.append((s, len(cp)))
        if len(g) != n: raise SystemExit(f"row {len(M)+1}: {len(g)} glyphs, expected {n}")
        row = []
        for (c0, c1) in g:
            glyph = band[:, c0:c1]
            # '0' is an oval: its middle column is dark only at top and bottom; '1' has a dark vertical stroke
            mid = glyph[:, glyph.shape[1] // 2]
            row.append(1 if mid.mean() > 0.6 else 0)
        M.append(row)
    return M
if __name__ == "__main__":
    path, n, x0, y0, x1, y1 = sys.argv[1], int(sys.argv[2]), *map(int, sys.argv[3:7])
    M = read(path, n, x0, y0, x1, y1)
    for r in M: print("".join(map(str, r)))
