# R(3,35) > 252: the certificate of Coniglio, Furini, Ljubic, San Segundo, Thuerauf and Traversi

Checked under `registration/REGISTRATION_intake.md`, Amendment 2: one exact checker, `clique.c`, on every color.

## The file

`R_3_35_graphSize_252.clq`, at https://raw.githubusercontent.com/fabiofurini/ramsey-number-lower-bounds/0b53ca478bec9f9aa6c64e33c8b9b0088bafd9e8/lower-bounds/certificates/R_3_35_graphSize_252.clq

SHA-256 265c8af65ded1a2e6053a60a5915e0ffc4ee3ece3d7578769a63a1c8d7c6b03b. It is linked, not stored. Its license is the GPL-3.0 file of that repository at the same commit.

The file is a DIMACS graph G on 252 vertices. G has no clique of 35 and no independent set of 3 exactly when its
complement H, a triangle-free graph, has no independent set of 35. Then R(3,35) > 252, that is R(3,35) is at least
253. The survey's lower bound is 248.

## What was checked

1. `check_r3_circulant_whole.py` (in this folder, run 20 December 2026) read the file with its own DIMACS reader and
   checked that:
   - the rotation i to i+1 (mod 252) is an automorphism of G, tested on every pair of vertices.
   - H is exactly the circulant of Table 7 of arXiv:2608.18769 for R(3,35), built from
     `../r3_33_38_mac_run/lists_33_38.json`.
   - H has no triangle: `clique.c` on the whole graph, NONE.
   - the graph the Mac run read is byte for byte H as built here from the file (`../r3_33_38_mac_run/graphs_SHA256SUMS`).
2. H has no independent set of 35. `clique.c --sym --complement` on the whole graph H looks only for independent sets
   through vertex 0, which is exact because H is vertex transitive. It answered NONE 34 on one core of a Mac (the six
   graphs ran at once), on 2026-12-20 (UTC), in 1.5 hours of elapsed time. The answer
   is in `../r3_33_38_mac_run/out/`, the scripts as run beside it. `clique.c` there had SHA-256
   137a100275a4a0618412707af2ebee2b1f4fc3b0c24e49bc709b83be09369101, the same file as in this repository, compiled
   with -O3.
3. Controls, with `clique.c`: it finds an edge and a planted triangle in H, an independent set of 35 planted through
   vertex 0 in H with `--sym`, a planted independent set of 33 in the piece of the split through vertex 0 used for
   R(3,39) to R(3,43), and an independent set of 32 in a piece where one is known to exist (from an independent
   set of 34 that `local_search_is.c` found in H and the script checked, moved onto vertex 0 by a rotation).

`gen0.c` and `verify_ramsey.py` were not run (Amendment 2).

Canonical form: pynauty 2.8.8.1 certificate of G, SHA-256 754040f53960e2746befa5debaa49808d2b54b3c52a7b8bff00aaaca9cfe4c9e.
