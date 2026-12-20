"""Writes the circulant graphs of Table 7 (Coniglio, Furini, Ljubic, San Segundo, Thuerauf, Traversi 2026), n = 39..44,
as clique.c input: n, then n rows of 0/1. Distance lists as printed, read from the PDF's text layer by program."""
import json, sys, os
L = json.load(open(sys.argv[1])); out = sys.argv[2]
for n, (t, D) in L.items():
    S = {d % t for d in D} | {(-d) % t for d in D}
    with open(os.path.join(out, 'R3_%s_t%d.txt' % (n, t)), 'w') as f:
        f.write('%d\n' % t)
        for i in range(t):
            f.write(''.join('1' if (j - i) % t in S else '0' for j in range(t)) + '\n')
