"""Build an (8,8,8)-coloring from Rowley's cyclic (3,7,7;673) template (his email of 28 Nov 2026,
file tft(7,7,3;673;202).adh), by the route of Rowley arXiv:2203.13476v3 Sec. 7 as corrected in that email:
XXER EJC 11 (2004) #R35 Cor. 5 quadrupling applied twice, (3,7,7;673) -> (8,5,7;2692) -> (8,9,8;10768),
then the neighborhood of vertex 0 in the K9-free color. quad() is copied unchanged from
phase2/scripts_as_run/build_round2/scripts/build_quad.py in this repository (used for row R(8,8,9)).
usage: python3 -I build888.py ADH OUTDIR"""
import sys, os, gzip, hashlib, json, time
import numpy as np

def quad(G, a, b):
    n = len(G)
    new = b
    F = np.zeros((4 * n, 4 * n), dtype=np.uint8)
    I = np.eye(n, dtype=bool)
    cross = G.copy(); cross[I] = new
    pair = np.full((n, n), new, dtype=np.uint8); pair[I] = a
    blk = lambda i: slice(i * n, (i + 1) * n)
    for i in range(4): F[blk(i), blk(i)] = G
    for i1 in (0, 1):
        for i2 in (2, 3):
            F[blk(i1), blk(i2)] = cross; F[blk(i2), blk(i1)] = cross.T
    for i1, i2 in ((0, 1), (2, 3)):
        F[blk(i1), blk(i2)] = pair; F[blk(i2), blk(i1)] = pair.T
    np.fill_diagonal(F, 0)
    return F

src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
v = [int(x) for x in open(src, 'rb').read().split()]
N0, c = v[0], v[1:]
assert len(c) == N0 and c[0] == 0 and all(c[i] == c[N0 - i] for i in range(1, N0))
idx = np.abs(np.arange(N0)[:, None] - np.arange(N0)[None, :])
G = np.array(c, dtype=np.uint8)[idx]
t, X, Y = 3, 1, 2
F1 = quad(G, X, t)
F2 = quad(F1, Y, t)
deg2 = {col: int((F2[0] == col).sum()) for col in (1, 2, 3)}
reg2 = {col: bool(((F2 == col).sum(axis=1) == deg2[col]).all()) for col in (1, 2, 3)}
nb = np.nonzero(F2[0] == t)[0]
H = F2[np.ix_(nb, nb)]
def write(C, path):
    with gzip.GzipFile(path, 'wb', mtime=0) as f:
        for i in range(len(C)): f.write((C[i] + 48).tobytes() + b'\n')
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()
s2 = write(F2, os.path.join(out, 'R8_9_8_n10768_from_rowley673_202.colormat.gz'))
sH = write(H, os.path.join(out, 'R8_8_8_n%d.colormat.gz' % len(H)))
np.save(os.path.join(out, 'H.npy'), H); np.save(os.path.join(out, 'F2.npy'), F2)
rec = dict(input=os.path.basename(src), input_sha256=hashlib.sha256(open(src, 'rb').read()).hexdigest(),
           step1_n=len(F1), step2_n=len(F2), F2_degrees_v0=deg2, F2_regular=reg2,
           nbhd_color=t, nbhd_size=len(H), rowley_formula_9x202_7x673_4=9 * 202 + 7 * 673 + 4,
           H_degrees_v0={col: int((H[0] == col).sum()) for col in (1, 2, 3)},
           sha256_F2=s2, sha256_H=sH, logged_at=time.strftime('%Y-%m-%dT%H:%M:%S%z'))
open(os.path.join(out, 'build.jsonl'), 'a').write(json.dumps(rec, sort_keys=True) + '\n')
print(json.dumps(rec, sort_keys=True))
