# R(3,39) > 293: the certificate of Coniglio, Furini, Ljubic, San Segundo, Thuerauf and Traversi

Checked under `registration/REGISTRATION_intake.md`, Amendment 2: one exact checker, `clique.c`, on every color.
Amendment 2 was written on 19 December 2026, after the Mac run (step 2 below).
`check_r3_circulant.py` was written with it and run the same day.

## The file

`R_3_39_graphSize_293.clq`, at https://raw.githubusercontent.com/fabiofurini/ramsey-number-lower-bounds/0b53ca478bec9f9aa6c64e33c8b9b0088bafd9e8/lower-bounds/certificates/R_3_39_graphSize_293.clq

SHA-256 57f83e875ade7615bd815033ffd1123a30652abd49d8c3ab0b8831ae981ff02d. It is linked, not stored. Its license is the GPL-3.0 file of that repository at the same commit.

The file is a DIMACS graph G on 293 vertices. G has no clique of 39 and no independent set of 3 exactly when its
complement H, a triangle-free graph, has no independent set of 39. Then R(3,39) > 293, that is R(3,39) is at least
294. The survey's lower bound is 290.

## What was checked

1. `check_r3_circulant.py` (in this folder, run 19 December 2026) read the file with its own DIMACS reader and checked that:
   - the rotation i to i+1 (mod 293) is an automorphism of G, tested on every pair of vertices.
   - H is exactly the circulant of Table 7 of arXiv:2608.18769 for R(3,39), built from
     `../r3_39_44_mac_run/lists_39_44.json`, the file the Mac run was built from.
   - H has no triangle: `clique.c` on the whole graph, NONE.
   - the 209 pieces of the split, made by this script from the file's own graph, are byte for byte the pieces
     the Mac ran (`../r3_39_44_mac_run/pieces_SHA256SUMS`).
2. H has no independent set of 39. H is vertex transitive, so if one existed, one would contain vertex 0. Let v be its
   next smallest vertex. The other 37 vertices are non-neighbors of 0 and of v, all above v. Piece v asks whether
   those vertices hold an independent set of 37 (`make_split.py` writes the pieces). `clique.c` answered every one
   of the 209 pieces NONE 36, on 12 cores of a Mac, from 2026-12-15 to 2026-12-16 (UTC), 86.7 hours in all.
   These are the elapsed seconds of the pieces added up, as `piece.sh` timed them, not measured CPU time.
   The answers are in `../r3_39_44_mac_run/out/`, the scripts as run beside them. `clique.c` there had SHA-256
   137a100275a4a0618412707af2ebee2b1f4fc3b0c24e49bc709b83be09369101, the same file as in this repository, compiled
   with -O3.
3. Controls, with `clique.c`: it finds an edge and a planted triangle in H, a planted independent set of 37 in a
   piece, and an independent set of 36 in a piece where one is known to exist (from an independent set of 38
   that `local_search_is.c` found in H and the script checked, moved onto vertex 0 by a rotation).

`gen0.c` and `verify_ramsey.py` were not run (Amendment 2).

Canonical form: pynauty 2.8.8.1 certificate of G, SHA-256 c4220692394c4fcdcb8638d9d09f8818648f11e92979d59d474526552437a0f5.
