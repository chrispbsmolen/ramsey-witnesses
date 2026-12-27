# R(3,44) > 347: the certificate of Coniglio, Furini, Ljubić, San Segundo, Thürauf and Traversi

Checked under `registration/REGISTRATION_intake.md`, Amendment 2: one exact checker, `clique.c`, on every color,
as for R(3,39) to R(3,43) (`intake/checks/2026-12-19_coniglio-al_R3_43_n339/CHECKS.md`).
`check_r3_circulant.py` (in this folder, the same file as `intake/check_r3_circulant.py`) was run on 27 December 2026
(UTC).

## The file

`R_3_44_graphSize_347.clq`, at https://raw.githubusercontent.com/fabiofurini/ramsey-number-lower-bounds/0b53ca478bec9f9aa6c64e33c8b9b0088bafd9e8/lower-bounds/certificates/R_3_44_graphSize_347.clq

SHA-256 33c102723e15bfe03e8c91c6986d1c6c3b02392143f4ae2ef15e02ad58ceabed, as recorded for phase-1 row
p1:furini/R_3_44_graphSize_347.clq. It is linked, not stored. Its license is the GPL-3.0 file of that repository at the
same commit.

The file is a DIMACS graph G on 347 vertices. G has no clique of 44 and no independent set of 3 exactly when its
complement H, a triangle-free graph, has no independent set of 44. Then R(3,44) > 347, that is R(3,44) is at least
348. The survey's lower bound is 339.

## What was checked

1. `check_r3_circulant.py` read the file with its own DIMACS reader and checked that:
   - the rotation i to i+1 (mod 347) is an automorphism of G, tested on every pair of vertices.
   - H is exactly the circulant of Table 7 of arXiv:2608.18769 for R(3,44), built from
     `../r3_39_44_mac_run/lists_39_44.json`, the file the Mac run was built from.
   - H has no triangle: `clique.c` on the whole graph, NONE.
   - the 256 pieces of the split, made by this script from the file's own graph, are byte for byte the pieces
     the Mac ran (`../r3_39_44_mac_run/pieces_SHA256SUMS`).
2. H has no independent set of 44. H is vertex transitive, so if one existed, one would contain vertex 0. Let v be its
   next smallest vertex. The other 42 vertices are non-neighbors of 0 and of v, all above v. Piece v asks whether
   those vertices hold an independent set of 42 (`make_split.py` writes the pieces). `clique.c` answered every one
   of the 256 pieces NONE 41, on 12 cores of a Mac, from the restart of the run on 2026-12-20 to 2026-12-24 (US
   Central time, the Mac's clock, as for every date of the run below), 863.4 hours in all. These are the elapsed seconds of the pieces added up, as `piece.sh` timed them, not measured
   CPU time. The answers are in `../r3_39_44_mac_run/out/`, the scripts as run beside them. `clique.c` there had
   SHA-256 137a100275a4a0618412707af2ebee2b1f4fc3b0c24e49bc709b83be09369101, the same file as in this repository,
   compiled with -O3.
   By 20 December the first start, begun on 15 December, had stopped making progress, and the run was started again
   that day; finished pieces were skipped (`../r3_39_44_mac_run/log.txt` has both starts). Twelve programs of the
   first start, on pieces R3_44_v001 to v016, were still listed on 23 December, at 0% CPU, and were ended by hand that
   day. `piece.sh` wrote a `.stopped` file for each (`../r3_39_44_mac_run/out/`), and none of them wrote an answer. The answers of those twelve pieces are from the second start.
3. Controls, with `clique.c`: it finds an edge and a planted triangle in H, a planted independent set of 42 in a
   piece, and an independent set of 41 in a piece where one is known to exist (from an independent set of 43
   that `local_search_is.c` found in H and the script checked, moved onto vertex 0 by a rotation).

`gen0.c` and `verify_ramsey.py` were not run (Amendment 2).

Canonical form: pynauty 2.8.8.1 certificate of G, SHA-256 4e63d45e4d9b5cd6aeaf1fabddf87a5a5bf0050aab57f9c1cb7942daf0a5b398.
