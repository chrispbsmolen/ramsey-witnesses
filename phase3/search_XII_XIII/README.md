# Searches for Tables XII and XIII

On 9 December 2026 three cells of Table XII were taken to have neither a construction nor a file that could be read
here, namely R(C3,C3,C4) = 17 [ExRe], R(C3,C4,C4) = 12 [Schu] and R(C4,C6,C6) = 11 [Tse3]. A search
for these three was run on 9 December 2026 (registration, How each witness is obtained, rule 3). On 10 December ExRe
(Discrete Mathematics 71, 1988) was found in Elsevier's open archive. The proof of its Theorem 1 (p.122) gives a
coloring of K16, and the (C3,C3,C4) witness is now built from it (`phase3/build_XII_XIII.py`). The file the search found
for that cell stays here as the search's result and is not a witness. No open copy of Schu (a 1992 thesis) was found.
Tse3 (JCMCC 62, 2007, CC BY 4.0) lists counts of colorings found by computer and says that "The graphs themselves are
available from the author" (p.189), so the searches stand for (C3,C4,C4) and (C4,C6,C6).

`search_sat.py` encodes "a 3-coloring of K_n with no C_m in color c" as a SAT problem (one variable per edge and color,
each edge exactly one color, and for each color and each cycle of its length in K_n a clause that not all its edges have
that color) and solves it with CaDiCaL 1.5.3 through python-sat 1.9.dev26. It is deterministic. Each search finished in
under half a second in the cloud on 9 December 2026, and a second run gave the same files.

| cell | n | file | SHA-256 |
|---|---:|---|---|
| (C3,C3,C4) | 16 (not a witness) | `found/s_334_n16.colormat` | 0ea195456e9a9f931abe3d4dd45e2c66971b36423ea008dc348b4aa0c7d31baa |
| (C3,C4,C4) | 11 | `found/s_344_n11.colormat` | 36a0371af34c9ac3f37ce9d1e1fffa0098de24e4204f6f0c026e24ba9d35cd9d |
| (C4,C6,C6) | 10 | `found/s_466_n10.colormat` | 8b4a2da9ce9a0c7e7ffa645e4d2e860d5cc437e061233c2fac179319121d7674 |

Usage: `python3 search_sat.py N M0,M1,M2 OUT` (for example `python3 search_sat.py 16 3,3,4 s_334_n16.colormat`). The
two colorings used as witnesses are checked like every other witness (`phase3/build_XII_XIII.py`,
`phase3/coverage_XII_XIII.csv`). The bounds stay credited to the survey's references.
