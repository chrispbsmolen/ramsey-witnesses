# R(3,40) > 304: the certificate of Coniglio, Furini, Ljubic, San Segundo, Thuerauf and Traversi

Checked under `registration/REGISTRATION_intake.md`, Amendment 2: one exact checker, `clique.c`, on every color.
Amendment 2 was written on 19 December 2026, after the Mac run (step 2 below).
`check_r3_circulant.py` was written with it and run the same day.

## The file

`R_3_40_graphSize_304.clq`, at https://raw.githubusercontent.com/fabiofurini/ramsey-number-lower-bounds/0b53ca478bec9f9aa6c64e33c8b9b0088bafd9e8/lower-bounds/certificates/R_3_40_graphSize_304.clq

SHA-256 64f89a704eadca132caa42e4c486cc408dafb21a31a262de5ac765ae27551343. It is linked, not stored. Its license is the GPL-3.0 file of that repository at the same commit.

The file is a DIMACS graph G on 304 vertices. G has no clique of 40 and no independent set of 3 exactly when its
complement H, a triangle-free graph, has no independent set of 40. Then R(3,40) > 304, that is R(3,40) is at least
305. The survey's lower bound is 298.

## What was checked

1. `check_r3_circulant.py` (in this folder, run 19 December 2026) read the file with its own DIMACS reader and checked that:
   - the rotation i to i+1 (mod 304) is an automorphism of G, tested on every pair of vertices.
   - H is exactly the circulant of Table 7 of arXiv:2608.18769 for R(3,40), built from
     `../r3_39_44_mac_run/lists_39_44.json`, the file the Mac run was built from.
   - H has no triangle: `clique.c` on the whole graph, NONE.
   - the 219 pieces of the split, made by this script from the file's own graph, are byte for byte the pieces
     the Mac ran (`../r3_39_44_mac_run/pieces_SHA256SUMS`).
2. H has no independent set of 40. H is vertex transitive, so if one existed, one would contain vertex 0. Let v be its
   next smallest vertex. The other 38 vertices are non-neighbors of 0 and of v, all above v. Piece v asks whether
   those vertices hold an independent set of 38 (`make_split.py` writes the pieces). `clique.c` answered every one
   of the 219 pieces NONE 37, on 12 cores of a Mac, on 2026-12-16 (UTC), 51.3 hours in all.
   These are the elapsed seconds of the pieces added up, as `piece.sh` timed them, not measured CPU time.
   The answers are in `../r3_39_44_mac_run/out/`, the scripts as run beside them. `clique.c` there had SHA-256
   137a100275a4a0618412707af2ebee2b1f4fc3b0c24e49bc709b83be09369101, the same file as in this repository, compiled
   with -O3.
3. Controls, with `clique.c`: it finds an edge and a planted triangle in H, a planted independent set of 38 in a
   piece, and an independent set of 37 in a piece where one is known to exist (from an independent set of 39
   that `local_search_is.c` found in H and the script checked, moved onto vertex 0 by a rotation).

`gen0.c` and `verify_ramsey.py` were not run (Amendment 2).

Canonical form: pynauty 2.8.8.1 certificate of G, SHA-256 29dfaa9f2665b0706e1c5ca3c3d705cf15288eb2e363ae67151e951d07eb776a.
