import sys, numpy as np
F2 = np.load('out/F2.npy'); col = int(sys.argv[1]); plant = int(sys.argv[2]) if len(sys.argv) > 2 else 0
nb = np.nonzero(F2[0] == col)[0]; S = (F2[np.ix_(nb, nb)] == col)
np.fill_diagonal(S, False)
if plant:
    P = np.random.RandomState(col).choice(len(nb), plant, replace=False)
    for x in P:
        for y in P:
            if x != y: S[x, y] = True
M = S.astype(np.uint8) + 48
sys.stdout.write('%d\n' % len(nb))
for i in range(len(nb)): sys.stdout.write(M[i].tobytes().decode() + '\n')
